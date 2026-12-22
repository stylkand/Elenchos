import pytest

from elenchos_ingest.config import parse_delay


@pytest.mark.parametrize("raw, expected", [("0.3", 0.3), ("2", 2.0), ("0", 0.0), ("0.01", 0.1), ("10", 10.0)])
def test_parse_delay_accepts_and_clamps(raw, expected):
    assert parse_delay(raw) == expected


@pytest.mark.parametrize("raw", ["-1", "11", "fast", ""])
def test_parse_delay_rejects_bad_values(raw):
    with pytest.raises(ValueError, match="REQUEST_DELAY"):
        parse_delay(raw)
