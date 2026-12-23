import datetime as dt
import io
import json
import sys
import urllib.error
import urllib.parse
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from elenchos_ingest import diavgeia  # noqa: E402
from elenchos_ingest.config import PRESETS, parse_types, parse_years  # noqa: E402
from elenchos_ingest.extract import clean_afm, money_lines, parse_amount  # noqa: E402

D = Decimal

# ---------------------------------------------------------------- config

def test_parse_years():
    today = dt.date(2026, 12, 22)
    assert parse_years("2025", today) == [2025]
    assert parse_years("2023-2025, 2021", today) == [2021, 2023, 2024, 2025]
    with pytest.raises(ValueError):
        parse_years("2027", today)
    with pytest.raises(ValueError):
        parse_years("", today)


def test_parse_types_fixes_latin_lookalikes():
    assert parse_types("B.2.2, D.1, Β.2.2") == ["Β.2.2", "Δ.1"]


# ---------------------------------------------------------------- amounts and tax ids

@pytest.mark.parametrize("raw,expected", [
    (123.4, D("123.40")), ("123.40", D("123.40")), ("1.234,56", D("1234.56")),
    ("1,234.56", D("1234.56")), ("12,5", D("12.50")), ("€ 99", D("99.00")),
    (-5, None), ("abc", None), (None, None), (True, None), ("", None), (1e12, None),
])
def test_parse_amount(raw, expected):
    assert parse_amount(raw) == expected


def test_clean_afm():
    assert clean_afm("094014201") == "094014201"
    assert clean_afm("94014201") == "094014201"      # dropped leading zero
    assert clean_afm("EL 094 014 201") == "094014201"
    assert clean_afm("123") is None and clean_afm(None) is None


# ---------------------------------------------------------------- extraction

def test_payment_with_several_suppliers_gives_one_line_each():
    extra = {
        "documentType": "ΧΡΗΜΑΤΙΚΟ ΕΝΤΑΛΜΑ",
        "sponsor": [
            {"sponsorAFMName": {"afm": "094014201", "name": "ΑΛΦΑ ΑΕ"},
             "expenseAmount": {"amount": 1200.5, "currency": "EUR"}, "kae": "00-6261"},
            {"sponsorAFMName": {"afm": "998877665", "name": "ΒΗΤΑ ΟΕ"},
             "expenseAmount": {"amount": "300,00", "currency": "EUR"}},
        ],
    }
    assert money_lines(extra) == [
        {"afm": "094014201", "name": "ΑΛΦΑ ΑΕ", "amount": D("1200.50")},
        {"afm": "998877665", "name": "ΒΗΤΑ ΟΕ", "amount": D("300.00")},
    ]


def test_award_with_contractor_and_total():
    extra = {
        "person": [{"afm": "123456789", "name": "ΓΑΜΜΑ ΕΠΕ"}],
        "awardAmount": {"amount": 24800, "currency": "EUR"},
        "cpv": ["45000000-7"],
    }
    assert money_lines(extra) == [{"afm": "123456789", "name": "ΓΑΜΜΑ ΕΠΕ", "amount": D("24800.00")}]


def test_prefers_amount_with_vat():
    extra = {
        "contractor": {"afm": "123456789", "name": "X"},
        "amountWithoutVAT": {"amount": 100},
        "amountWithVAT": {"amount": 124},
    }
    assert money_lines(extra)[0]["amount"] == D("124.00")


def test_amount_without_payee_falls_back_to_unknown_payee():
    assert money_lines({"amountWithVAT": {"amount": 50}}) == [{"afm": None, "name": None, "amount": D("50.00")}]


def test_no_money_no_lines():
    assert money_lines({"documentType": "x"}) == []
    assert money_lines(None) == []


def test_invalid_afm_kept_as_unknown_but_amount_counted():
    lines = money_lines({"sponsor": [{"sponsorAFMName": {"afm": "12", "name": "Y"},
                                      "expenseAmount": {"amount": 10}}]})
    assert lines == [{"afm": None, "name": "Y", "amount": D("10.00")}]


# ---------------------------------------------------------------- organisations

ORGS = [
    {"uid": "6114", "label": "ΔΗΜΟΣ ΑΘΗΝΑΙΩΝ", "category": "MUNICIPALITY", "status": "active"},
    {"uid": "6200", "label": "ΔΗΜΟΣ ΗΡΑΚΛΕΙΟΥ", "category": "MUNICIPALITY"},
    {"uid": "6201", "label": "ΔΗΜΟΣ ΗΡΑΚΛΕΙΟΥ ΑΤΤΙΚΗΣ", "category": "MUNICIPALITY"},
    {"uid": "7000", "label": "ΔΗΜΟΣΙΑ ΕΠΙΧΕΙΡΗΣΗ ΗΛΕΚΤΡΙΣΜΟΥ", "category": "COMPANY"},
    {"uid": "7001", "label": "ΔΗΜΟΣ ΒΟΛΟΥ", "category": "MUNICIPALITY", "status": "inactive"},
    {"uid": "7002", "label": "Δήμος Βόλου", "category": "MUNICIPALITY"},
]


def test_is_municipality():
    assert diavgeia.is_municipality(ORGS[0])
    assert not diavgeia.is_municipality(ORGS[3])         # ΔΗΜΟΣΙΑ ... is not ΔΗΜΟΣ
    assert not diavgeia.is_municipality(ORGS[4])         # inactive


def test_pilot_matches_exact_names_only():
    sel, missing = diavgeia.select_targets(ORGS, "pilot", PRESETS)
    uids = {o["uid"] for o in sel}
    assert "6200" in uids and "6201" not in uids          # Heraklion Crete, not Heraklion Attica
    assert "7002" in uids and "7001" not in uids
    assert "Θεσσαλονίκης" in missing


def test_custom_list_falls_back_to_contains():
    sel, missing = diavgeia.select_targets(ORGS, "Αθηναίων, αττικησ, Καλαμάτας", PRESETS)
    assert {o["uid"] for o in sel} == {"6114", "6201"}
    assert missing == ["Καλαμάτας"]


def test_all():
    sel, _ = diavgeia.select_targets(ORGS, "all", PRESETS)
    assert {o["uid"] for o in sel} == {"6114", "6200", "6201", "7002"}


# ---------------------------------------------------------------- dates

def test_parse_issue_date():
    assert diavgeia.parse_issue_date(1735689600000) == dt.date(2025, 1, 1)
    assert diavgeia.parse_issue_date("1735689600000") == dt.date(2025, 1, 1)
    assert diavgeia.parse_issue_date("2025-03-04T10:00:00.000+0200") == dt.date(2025, 3, 4)
    assert diavgeia.parse_issue_date("2025-03-04") == dt.date(2025, 3, 4)
    assert diavgeia.parse_issue_date("04/03/2025") == dt.date(2025, 3, 4)
    assert diavgeia.parse_issue_date(None) is None and diavgeia.parse_issue_date("garbage") is None


def test_month_windows_clip():
    w = list(diavgeia.month_windows(2025, dt.date(2025, 11, 20), dt.date(2025, 12, 31)))
    assert w == [(dt.date(2025, 11, 20), dt.date(2025, 11, 30)), (dt.date(2025, 12, 1), dt.date(2025, 12, 31))]
    assert list(diavgeia.month_windows(2025, dt.date(2026, 1, 1), dt.date(2025, 12, 31))) == []


# ---------------------------------------------------------------- client paging and retries

class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_opener(pages):
    calls = []

    def opener(req, timeout=0):
        calls.append(req.full_url)
        item = pages.pop(0)
        if isinstance(item, Exception):
            raise item
        return FakeResp(json.dumps(item).encode())
    return opener, calls


def test_search_all_pages_until_total(monkeypatch):
    monkeypatch.setattr(diavgeia, "PAGE_SIZE", 2)
    opener, calls = fake_opener([
        {"info": {"total": 3}, "decisions": [{"ada": "A"}, {"ada": "B"}]},
        {"info": {"total": 3}, "decisions": [{"ada": "C"}]},
    ])
    c = diavgeia.Client("https://x/opendata", delay=0, opener=opener)
    got = [d["ada"] for d in c.search_all("6114", "Β.2.2", dt.date(2025, 1, 1), dt.date(2025, 1, 31))]
    assert got == ["A", "B", "C"]
    assert "from_issue_date=2025-01-01" in calls[0] and "page=1" in calls[1] and "org=6114" in calls[0]


def test_client_retries_on_502(monkeypatch):
    monkeypatch.setattr(diavgeia.time, "sleep", lambda s: None)
    err = urllib.error.HTTPError("u", 502, "bad gateway", {}, None)
    opener, calls = fake_opener([err, {"organizations": [{"uid": "1", "label": "ΔΗΜΟΣ Χ"}]}])
    c = diavgeia.Client("https://x/opendata", delay=0, opener=opener)
    assert c.organizations()[0]["uid"] == "1"
    assert len(calls) == 2


def test_client_gives_up_on_404():
    err = urllib.error.HTTPError("u", 404, "nf", {}, None)
    opener, _ = fake_opener([err])
    with pytest.raises(RuntimeError, match="HTTP 404"):
        diavgeia.Client("https://x", delay=0, opener=opener).organizations()


ATTICA_ORGS = [
    {"uid": "1", "label": "ΔΗΜΟΣ ΗΡΑΚΛΕΙΟΥ", "category": "MUNICIPALITY"},            # Crete
    {"uid": "2", "label": "ΔΗΜΟΣ ΗΡΑΚΛΕΙΟΥ ΑΤΤΙΚΗΣ", "category": "MUNICIPALITY"},
    {"uid": "3", "label": "ΔΗΜΟΣ ΔΑΦΝΗΣ-ΥΜΗΤΤΟΥ", "category": "MUNICIPALITY"},          # no spaces round hyphen
    {"uid": "4", "label": "ΔΗΜΟΣ ΗΛΙΟΥΠΟΛΗΣ", "category": "MUNICIPALITY"},              # newer genitive
    {"uid": "5", "label": "ΔΗΜΟΣ ΒΑΡΗΣ – ΒΟΥΛΑΣ – ΒΟΥΛΙΑΓΜΕΝΗΣ", "category": "MUNICIPALITY"},  # en dashes
    {"uid": "6", "label": "ΔΗΜΟΣ ΘΕΣΣΑΛΟΝΙΚΗΣ", "category": "MUNICIPALITY"},
]


def test_attica_preset_has_66_municipalities_in_8_units():
    assert len(PRESETS["attica"]) == 8
    assert sum(len(v) for v in PRESETS["attica"].values()) == 66


def test_attica_matching_handles_hyphens_variants_and_heraklion():
    sel, missing = diavgeia.select_targets(ATTICA_ORGS, "attica", PRESETS)
    by_uid = {o["uid"]: o["area"] for o in sel}
    assert by_uid == {"2": "North Athens", "3": "Central Athens", "4": "Central Athens", "5": "East Attica"}
    assert "1" not in by_uid and "6" not in by_uid
    assert len(missing) == 62


def test_preset_name_is_case_insensitive():
    sel, _ = diavgeia.select_targets(ATTICA_ORGS, " Attica ", PRESETS)
    assert len(sel) == 4


# ---------------------------------------------------------------- boundaries (map, OpenStreetMap)

from elenchos_ingest import boundaries  # noqa: E402


def way(*pts, role="outer"):
    return {"type": "way", "role": role, "geometry": [{"lon": x, "lat": y} for x, y in pts]}


def test_join_rings_handles_order_and_reversed_segments():
    a = [[0, 0], [1, 0]]
    b = [[1, 1], [1, 0]]          # reversed
    c = [[0, 1], [0, 0]]
    d = [[1, 1], [0, 1]]
    rings = boundaries.join_rings([a, c, b, d])
    assert len(rings) == 1 and rings[0][0] == rings[0][-1] and len(rings[0]) == 5


def test_join_rings_drops_unclosable():
    assert boundaries.join_rings([[[0, 0], [1, 0]], [[5, 5], [6, 6]]]) == []


def test_parse_relations_builds_multipolygon_with_hole_and_name():
    payload = {"elements": [
        {"type": "relation", "tags": {"name": "Δήμος Αθηναίων", "admin_level": "7"}, "members": [
            way((23.70, 37.95), (23.80, 37.95), (23.80, 38.05)),
            way((23.80, 38.05), (23.70, 38.05), (23.70, 37.95)),
            way((23.74, 37.99), (23.76, 37.99), (23.76, 38.01), (23.74, 38.01), (23.74, 37.99), role="inner"),
            {"type": "node", "role": "admin_centre"},
        ]},
        {"type": "relation", "tags": {}, "members": []},          # no name: skipped
    ]}
    feats = boundaries.parse_relations(payload)
    assert len(feats) == 1 and feats[0]["properties"]["name"] == "Δήμος Αθηναίων"
    polys = feats[0]["geometry"]["coordinates"]
    assert len(polys) == 1 and len(polys[0]) == 2             # outer + hole


def test_match_osm_names_to_diavgeia_targets():
    feats = [{"properties": {"name": n}, "geometry": {}} for n in
             ["Δήμος Αθηναίων", "Δήμος Ηρακλείου", "Δήμος Δάφνης - Υμηττού", "Δήμος Ηλιούπολης",
              "Δήμος Νίκαιας - Αγίου Ιωάννη Ρέντη", "Δήμος Σαλαμίνας"]]
    orgs = [
        {"uid": "1", "label": "ΔΗΜΟΣ ΑΘΗΝΑΙΩΝ", "category": "MUNICIPALITY"},
        {"uid": "2", "label": "ΔΗΜΟΣ ΗΡΑΚΛΕΙΟΥ ΑΤΤΙΚΗΣ", "category": "MUNICIPALITY"},   # OSM: just Ηρακλείου
        {"uid": "3", "label": "ΔΗΜΟΣ ΔΑΦΝΗΣ-ΥΜΗΤΤΟΥ", "category": "MUNICIPALITY"},
        {"uid": "4", "label": "ΔΗΜΟΣ ΗΛΙΟΥΠΟΛΕΩΣ", "category": "MUNICIPALITY"},
        {"uid": "5", "label": "ΔΗΜΟΣ ΝΙΚΑΙΑΣ - ΑΓ. ΙΩΑΝΝΗ ΡΕΝΤΗ", "category": "MUNICIPALITY"},
        {"uid": "6", "label": "ΔΗΜΟΣ ΚΥΘΗΡΩΝ", "category": "MUNICIPALITY"},
    ]
    targets, _ = diavgeia.select_targets(orgs, "attica", PRESETS)
    matched, missing = boundaries.match(feats, targets)
    assert {u: f["properties"]["name"] for u, f in matched.items()} == {
        "1": "Δήμος Αθηναίων", "2": "Δήμος Ηρακλείου", "3": "Δήμος Δάφνης - Υμηττού",
        "4": "Δήμος Ηλιούπολης", "5": "Δήμος Νίκαιας - Αγίου Ιωάννη Ρέντη"}
    assert missing == ["ΔΗΜΟΣ ΚΥΘΗΡΩΝ"]


def test_simplify_keeps_shape_closed_and_smaller():
    ring = [[23.0 + i * 0.001, 38.0] for i in range(50)] + [[23.049, 38.01], [23.0, 38.01], [23.0, 38.0]]
    out = boundaries.simplify_geometry({"type": "MultiPolygon", "coordinates": [[ring]]})
    simple = out["coordinates"][0][0]
    assert len(simple) < 10 and simple[0] == simple[-1]


def test_fetch_attica_posts_query_and_retries(monkeypatch):
    monkeypatch.setattr(boundaries.time, "sleep", lambda s: None)
    sent = []

    def opener(req, timeout=0):
        sent.append(req.data.decode())
        if len(sent) == 1:
            raise urllib.error.HTTPError("u", 429, "busy", {}, None)
        return FakeResp(json.dumps({"elements": []}).encode())
    assert boundaries.fetch_attica("https://x/api/interpreter", opener=opener) == []
    query = urllib.parse.parse_qs(sent[1])["data"][0]
    assert len(sent) == 2
    assert '["admin_level"="7"]' in query and "(35.9,22.8,38.45,24.3)" in query and "out geom;" in query


def test_nikaia_abbreviated_spelling_matches():
    orgs = [{"uid": "9", "label": "ΔΗΜΟΣ ΝΙΚΑΙΑΣ - ΑΓ. ΙΩΑΝΝΗ ΡΕΝΤΗ", "category": "MUNICIPALITY"}]
    sel, _ = diavgeia.select_targets(orgs, "attica", PRESETS)
    assert [o["uid"] for o in sel] == ["9"] and sel[0]["area"] == "Piraeus"


def test_month_windows_cover_every_day_of_a_leap_year():
    w = list(diavgeia.month_windows(2024, dt.date(2024, 1, 1), dt.date(2024, 12, 31)))
    assert len(w) == 12
    assert w[1] == (dt.date(2024, 2, 1), dt.date(2024, 2, 29))
    assert sum((b - a).days + 1 for a, b in w) == 366
    # Windows are back to back: no gaps, no overlaps.
    assert all(w[i][1] + dt.timedelta(days=1) == w[i + 1][0] for i in range(11))


def test_month_windows_in_a_common_year_end_on_the_28th():
    w = dict(diavgeia.month_windows(2025, dt.date(2025, 2, 10), dt.date(2025, 3, 5)))
    assert w == {dt.date(2025, 2, 10): dt.date(2025, 2, 28), dt.date(2025, 3, 1): dt.date(2025, 3, 5)}


def test_attica_preset_names_are_unique_after_folding():
    # Two entries that fold to the same name would make one municipality be picked twice.
    seen = {}
    for area, names in PRESETS["attica"].items():
        for entry in names:
            key = diavgeia.fold(entry.split("|")[0])
            assert key not in seen, f"{entry} ({area}) duplicates {seen[key]}"
            seen[key] = f"{entry} ({area})"
            assert all(alt.strip() for alt in entry.split("|")), f"empty alternative in {entry!r}"
