"""Settings read from environment variables."""
from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass

# Presets: {area: [name, ...]}. A name is matched against the municipality's label without "ΔΗΜΟΣ",
# ignoring accents, case and hyphens. Alternatives for the same municipality are separated by "|"
# because Diavgeia sometimes uses the older genitive form (Ηλιουπόλεως vs Ηλιούπολης).
PRESETS: dict[str, dict[str | None, list[str]]] = {
    "pilot": {None: ["Αθηναίων", "Θεσσαλονίκης", "Πειραιώς", "Πατρέων", "Ηρακλείου", "Λαρισαίων", "Βόλου",
                     "Ιωαννιτών"]},
    "attica": {
        "Central Athens": ["Αθηναίων", "Βύρωνος|Βύρωνα", "Γαλατσίου", "Δάφνης - Υμηττού", "Ζωγράφου",
                           "Ηλιουπόλεως|Ηλιούπολης", "Καισαριανής",
                           "Νέας Φιλαδέλφειας - Νέας Χαλκηδόνας|Νέας Φιλαδελφείας - Νέας Χαλκηδόνας"],
        "North Athens": ["Αγίας Παρασκευής", "Αμαρουσίου", "Βριλησσίων", "Ηρακλείου Αττικής|Ηρακλείου",
                         "Κηφισιάς", "Λυκόβρυσης - Πεύκης", "Μεταμορφώσεως|Μεταμόρφωσης", "Νέας Ιωνίας",
                         "Παπάγου - Χολαργού", "Πεντέλης", "Φιλοθέης - Ψυχικού", "Χαλανδρίου"],
        "West Athens": ["Περιστερίου", "Αγίων Αναργύρων - Καματερού", "Αιγάλεω", "Ιλίου",
                        "Πετρουπόλεως|Πετρούπολης", "Αγίας Βαρβάρας", "Χαϊδαρίου"],
        "South Athens": ["Αγίου Δημητρίου", "Αλίμου", "Γλυφάδας", "Ελληνικού - Αργυρούπολης", "Καλλιθέας",
                         "Μοσχάτου - Ταύρου", "Νέας Σμύρνης", "Παλαιού Φαλήρου"],
        "Piraeus": ["Πειραιώς|Πειραιά", "Κερατσινίου - Δραπετσώνας", "Κορυδαλλού",
                    "Νίκαιας - Αγίου Ιωάννη Ρέντη|Νίκαιας - Αγ. Ιωάννη Ρέντη|Νικαίας - Αγίου Ιωάννου Ρέντη|Νίκαιας", "Περάματος"],
        "Islands": ["Σαλαμίνας", "Αγκιστρίου", "Αίγινας", "Κυθήρων", "Πόρου", "Σπετσών",
                    "Τροιζηνίας - Μεθάνων", "Ύδρας"],
        "East Attica": ["Αχαρνών", "Βάρης - Βούλας - Βουλιαγμένης", "Διονύσου", "Κρωπίας", "Λαυρεωτικής",
                        "Μαραθώνος|Μαραθώνα", "Μαρκοπούλου Μεσογαίας", "Παιανίας", "Παλλήνης",
                        "Ραφήνας - Πικερμίου", "Σαρωνικού", "Σπάτων - Αρτέμιδος", "Ωρωπού"],
        "West Attica": ["Ελευσίνας", "Ασπροπύργου", "Μάνδρας - Ειδυλλίας", "Μεγαρέων|Μεγάρων", "Φυλής"],
    },
}

KNOWN_TYPES = {
    "Β.2.2": "Payment finalisation (ΟΡΙΣΤΙΚΟΠΟΙΗΣΗ ΠΛΗΡΩΜΗΣ)",
    "Β.2.1": "Expense approval (ΕΓΚΡΙΣΗ ΔΑΠΑΝΗΣ)",
    "Β.1.3": "Commitment (ΑΝΑΛΗΨΗ ΥΠΟΧΡΕΩΣΗΣ)",
    "Δ.1": "Contract award (ΑΝΑΘΕΣΗ)",
}


def parse_years(value: str, today: dt.date | None = None) -> list[int]:
    today = today or dt.date.today()
    years = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = (int(x) for x in part.split("-", 1))
            years.extend(range(a, b + 1))
        else:
            years.append(int(part))
    years = sorted(set(years))
    if not years:
        raise ValueError("YEARS is empty; set it to e.g. 2025")
    bad = [y for y in years if y < 2010 or y > today.year]
    if bad:
        raise ValueError(f"YEARS out of range (2010..{today.year}): {bad}")
    return years


def parse_types(value: str) -> list[str]:
    types = [t.strip() for t in value.split(",") if t.strip()]
    if not types:
        raise ValueError("DECISION_TYPES is empty")
    # Accept Latin look-alikes typed by mistake (B.2.2 -> Β.2.2, D.1 -> Δ.1).
    fixed = [t.replace("B", "Β").replace("D", "Δ") for t in types]
    return list(dict.fromkeys(fixed))


def parse_delay(value: str) -> float:
    """Seconds between Diavgeia requests. Below 0.1 risks being throttled; above 10 makes a run take days."""
    try:
        delay = float(value)
    except ValueError:
        raise ValueError(f"REQUEST_DELAY must be a number of seconds, got {value!r}") from None
    if not 0 <= delay <= 10:
        raise ValueError(f"REQUEST_DELAY must be between 0 and 10 seconds, got {delay}")
    return max(delay, 0.1) if delay else 0.0


@dataclass(frozen=True)
class Settings:
    database_url: str
    municipalities: str
    years: list[int]
    types: list[str]
    diavgeia_url: str
    delay: float
    overpass_url: str
    retries: int = 5

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.environ.get("DATABASE_URL", ""),
            municipalities=os.environ.get("MUNICIPALITIES", "attica").strip() or "attica",
            years=parse_years(os.environ.get("YEARS", str(dt.date.today().year - 1))),
            types=parse_types(os.environ.get("DECISION_TYPES", "Β.2.2,Δ.1")),
            diavgeia_url=os.environ.get("DIAVGEIA_URL", "https://diavgeia.gov.gr/opendata").rstrip("/"),
            delay=parse_delay(os.environ.get("REQUEST_DELAY", "0.3")),
            overpass_url=os.environ.get("OVERPASS_URL", "https://overpass-api.de/api/interpreter"),
            retries=max(1, min(int(os.environ.get("REQUEST_RETRIES", "5")), 10)),
        )
