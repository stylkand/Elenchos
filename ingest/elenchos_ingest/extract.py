"""Find who gets paid and how much inside a Diavgeia decision's extraFieldValues.

Each decision type has its own nested layout, and layouts have changed over the years, so instead of
hard-coding paths we look for the smallest block that holds both a party (a dict with an "afm" tax id)
and an amount (a dict with a numeric "amount"). A payment decision listing three suppliers yields three
lines; an award with one contractor and one total yields one line.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

MAX_AMOUNT = Decimal("10000000000")  # above this it's a data-entry error
_AFM_RE = re.compile(r"^\d{9}$")


def parse_amount(value) -> Decimal | None:
    """123.4, '123.40', '1.234,56', '1,234.56' -> Decimal. None if not a sane non-negative number."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        d = Decimal(str(value))
    else:
        s = str(value).strip().replace("€", "").replace(" ", "")
        if not s:
            return None
        if "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
        elif "," in s:
            s = s.replace(",", ".")
        try:
            d = Decimal(s)
        except InvalidOperation:
            return None
    if d < 0 or d > MAX_AMOUNT:
        return None
    return d.quantize(Decimal("0.01"))


def clean_afm(value) -> str | None:
    s = re.sub(r"\D", "", str(value or ""))
    if len(s) == 8:          # leading zero sometimes dropped
        s = "0" + s
    return s if _AFM_RE.match(s) else None


def _children(node):
    if isinstance(node, dict):
        return list(node.items())
    if isinstance(node, list):
        return [(None, x) for x in node]
    return []


def _walk(node, depth: int, key=None):
    """Yield (depth, key, dict) for dicts within `depth` levels. Lists don't count as a level."""
    if isinstance(node, dict):
        yield 0, key, node
        if depth > 0:
            for k, v in node.items():
                for d, kk, n in _walk(v, depth - 1, k):
                    yield d + 1, kk, n
    elif isinstance(node, list):
        for item in node:
            yield from _walk(item, depth, key)


def _party(node, depth=2):
    best = None
    for d, _, n in _walk(node, depth):
        if "afm" in n:
            cand = (d, clean_afm(n.get("afm")), (n.get("name") or n.get("afmName") or "").strip() or None)
            if best is None or cand[0] < best[0]:
                best = cand
    return best  # (depth, afm or None, name or None)


def _amount(node, depth=2):
    cands = []
    for d, key, n in _walk(node, depth):
        if "amount" in n:
            a = parse_amount(n.get("amount"))
            if a is None:
                continue
            k = (key or "").lower()
            pref = 0 if ("withvat" in k and "without" not in k) else (2 if "without" in k else 1)
            cands.append((d, pref, a))
    return min(cands)[2] if cands else None


def _qualifies(node) -> bool:
    return isinstance(node, dict) and _party(node) is not None and _amount(node) is not None


def money_lines(extra) -> list[dict]:
    """Return [{'afm', 'name', 'amount'}] found in extraFieldValues."""
    lines: list[dict] = []

    def visit(node):
        kids = [v for _, v in _children(node)]
        if isinstance(node, dict) and _qualifies(node):
            # Prefer smaller blocks (one per supplier) when any child also qualifies.
            if not any(_qualifies(k) or _contains_qualifying(k) for k in kids):
                _, afm, name = _party(node)
                lines.append({"afm": afm, "name": name, "amount": _amount(node)})
                return
        for k in kids:
            visit(k)

    visit(extra or {})
    if lines:
        return lines
    # No party+amount block: fall back to a decision-level amount with an unknown payee.
    amount = _amount(extra or {}, depth=3)
    if amount is not None:
        party = _party(extra or {}, depth=3)
        return [{"afm": party[1] if party else None, "name": party[2] if party else None, "amount": amount}]
    return []


def _contains_qualifying(node) -> bool:
    for _, v in _children(node):
        if _qualifies(v) or _contains_qualifying(v):
            return True
    return False
