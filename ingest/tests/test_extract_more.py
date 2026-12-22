"""Extra cases for money-line extraction, based on layouts seen across decision types."""
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from elenchos_ingest.extract import money_lines  # noqa: E402

D = Decimal


def test_deeply_nested_supplier_list():
    extra = {"payment": {"details": {"sponsor": [
        {"sponsorAFMName": {"afm": "111111111", "name": "Α"}, "expenseAmount": {"amount": 10}},
        {"sponsorAFMName": {"afm": "222222222", "name": "Β"}, "expenseAmount": {"amount": 20}},
    ]}}}
    assert [l["afm"] for l in money_lines(extra)] == ["111111111", "222222222"]
    assert sum(l["amount"] for l in money_lines(extra)) == D("30.00")


def test_same_supplier_twice_gives_two_lines():
    item = {"sponsorAFMName": {"afm": "111111111", "name": "Α"}, "expenseAmount": {"amount": 5}}
    assert len(money_lines({"sponsor": [item, dict(item)]})) == 2


def test_zero_amount_is_kept_negative_is_not():
    zero = money_lines({"sponsor": [{"sponsorAFMName": {"afm": "111111111"}, "expenseAmount": {"amount": 0}}]})
    assert zero[0]["amount"] == D("0.00")
    assert money_lines({"sponsor": [{"sponsorAFMName": {"afm": "111111111"}, "expenseAmount": {"amount": -3}}]}) == []


def test_name_missing_is_none():
    lines = money_lines({"sponsor": [{"sponsorAFMName": {"afm": "111111111"}, "expenseAmount": {"amount": 1}}]})
    assert lines[0]["name"] is None


def test_amount_as_greek_formatted_string():
    lines = money_lines({"person": [{"afm": "123456789", "name": "Γ"}], "awardAmount": {"amount": "12.345,67"}})
    assert lines[0]["amount"] == D("12345.67")


def test_unrelated_numbers_are_ignored():
    extra = {"protocolNumber": 12345, "year": 2025, "relatedDecisions": [{"ada": "ΨΧΩ1"}]}
    assert money_lines(extra) == []
