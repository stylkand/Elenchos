"""Minimal client for the Diavgeia OpenData API (no key needed)."""
from __future__ import annotations

import datetime as dt
import json
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "elenchos/0.1 (municipal finance monitor; open source)"
PAGE_SIZE = 500
REVOKED = {"REVOKED", "PENDING_REVOCATION"}


def fold(text: str | None) -> str:
    """Lower-case, strip accents, final sigma -> sigma. Matches the SQL fs_fold()."""
    t = unicodedata.normalize("NFD", (text or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return t.replace("ς", "σ").strip()


def norm(text: str | None) -> str:
    """fold() plus hyphens/dashes/dots treated as spaces and repeated spaces collapsed."""
    t = fold(text)
    for ch in "-‐‑–—.,":
        t = t.replace(ch, " ")
    return " ".join(t.split())


def short_name(label: str) -> str:
    """'ΔΗΜΟΣ ΔΑΦΝΗΣ-ΥΜΗΤΤΟΥ' -> 'δαφνησ υμηττου' (normalised, prefix removed)."""
    f = norm(label)
    return f[len("δημοσ "):].strip() if f.startswith("δημοσ ") else f


def is_municipality(org: dict) -> bool:
    if str(org.get("status", "")).lower() == "inactive":
        return False
    if "MUNICIPALITY" in str(org.get("category", "")).upper():
        return True
    return fold(org.get("label")).startswith("δημοσ ")


def select_targets(orgs: list[dict], spec: str, presets: dict) -> tuple[list[dict], list[str]]:
    """Pick municipalities by spec: a preset name ('attica', 'pilot'), 'all', or comma-separated names.

    Returns (selected orgs, each with an 'area' key, names that matched nothing). Each name's '|' alternatives
    are tried in order, exact match first, then contains-match; the first alternative that matches wins, so
    'Ηρακλείου Αττικής|Ηρακλείου' never pulls in Heraklion in Crete as well.
    """
    munis = [o for o in orgs if is_municipality(o)]
    key = spec.strip().lower()
    if key == "all":
        return [{**o, "area": None, "aliases": [short_name(o["label"])]}
                for o in sorted(munis, key=lambda o: o["label"])], []
    if key in presets:
        wanted = [(name, area) for area, names in presets[key].items() for name in names]
    else:
        wanted = [(x.strip(), None) for x in spec.split(",") if x.strip()]
    chosen: dict[str, dict] = {}
    missing = []
    for name, area in wanted:
        alts = [norm(a).removeprefix("δημοσ ").strip() for a in name.split("|")]
        hits: list[dict] = []
        for a in alts:  # alternatives in order of preference; stop at the first that matches exactly
            hits = [o for o in munis if short_name(o["label"]) == a]
            if hits:
                break
        if not hits:
            for a in alts:
                hits = [o for o in munis if len(a) >= 5 and a in short_name(o["label"])]
                if hits:
                    break
        if not hits:
            missing.append(name.split("|")[0])
        for o in hits:
            aliases = list(dict.fromkeys([short_name(o["label"]), *alts]))
            chosen.setdefault(o["uid"], {**o, "area": area, "aliases": aliases})
    return sorted(chosen.values(), key=lambda o: o["label"]), missing


def parse_issue_date(value) -> dt.date | None:
    """Diavgeia dates come as epoch milliseconds or ISO strings."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return dt.datetime.fromtimestamp(value / 1000, tz=dt.timezone.utc).date()
    s = str(value).strip()
    if s.isdigit():
        return parse_issue_date(int(s))
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f",
                "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(s.replace("Z", "+0000"), fmt).date()
        except ValueError:
            continue
    return None


def month_windows(year: int, start: dt.date, end: dt.date):
    """Yield (from, to) date pairs, one per calendar month, clipped to [start, end]."""
    for m in range(1, 13):
        a = dt.date(year, m, 1)
        b = (dt.date(year + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
        a, b = max(a, start), min(b, end)
        if a <= b:
            yield a, b


class Client:
    def __init__(self, base_url: str, delay: float = 0.3, opener=urllib.request.urlopen, attempts: int = 5,
                 first_wait: float = 5.0, sleep=None):
        self.base = base_url.rstrip("/")
        self.delay = delay
        self.attempts = attempts
        self.first_wait = first_wait
        # Looked up at call time so tests that patch time.sleep keep working.
        self._sleep = sleep or (lambda s: time.sleep(s))
        self._open = opener
        self.requests = 0

    def get_json(self, path: str, params: dict | None = None, attempts: int | None = None) -> dict:
        attempts = attempts or self.attempts
        url = f"{self.base}/{path.lstrip('/')}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        wait = self.first_wait
        for i in range(1, attempts + 1):
            if self.requests and self.delay:
                self._sleep(self.delay)
            self.requests += 1
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            try:
                with self._open(req, timeout=120) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or i == attempts:
                    raise RuntimeError(f"Diavgeia HTTP {e.code} for {url}") from None
            except (urllib.error.URLError, TimeoutError) as e:
                if i == attempts:
                    raise RuntimeError(f"Diavgeia unreachable ({e}) for {url}") from None
            print(f"    Diavgeia busy, retry {i}/{attempts - 1} in {wait:.0f}s", flush=True)
            self._sleep(wait)
            wait *= 2
        raise RuntimeError("unreachable")

    def organizations(self) -> list[dict]:
        data = self.get_json("organizations.json")
        return data.get("organizations", data if isinstance(data, list) else [])

    def search(self, org_uid: str, type_id: str, date_from: dt.date, date_to: dt.date, page: int = 0,
               size: int = PAGE_SIZE) -> tuple[list[dict], int | None]:
        data = self.get_json("search.json", {
            "org": org_uid, "type": type_id,
            "from_issue_date": date_from.isoformat(), "to_issue_date": date_to.isoformat(),
            "page": page, "size": size,
        })
        info = data.get("info") or {}
        total = info.get("total")
        return data.get("decisions") or [], int(total) if total is not None else None

    def search_all(self, org_uid: str, type_id: str, date_from: dt.date, date_to: dt.date,
                   max_pages: int = 200):
        """Yield every decision in the window, page by page."""
        seen = 0
        for page in range(max_pages):
            batch, total = self.search(org_uid, type_id, date_from, date_to, page)
            yield from batch
            seen += len(batch)
            if not batch or len(batch) < PAGE_SIZE or (total is not None and seen >= total):
                return
        print(f"    warning: stopped after {max_pages} pages for {org_uid} {type_id} {date_from}", flush=True)
