import pytest

from elenchos_ingest.config import parse_delay


@pytest.mark.parametrize("raw, expected", [("0.3", 0.3), ("2", 2.0), ("0", 0.0), ("0.01", 0.1), ("10", 10.0)])
def test_parse_delay_accepts_and_clamps(raw, expected):
    assert parse_delay(raw) == expected


@pytest.mark.parametrize("raw", ["-1", "11", "fast", ""])
def test_parse_delay_rejects_bad_values(raw):
    with pytest.raises(ValueError, match="REQUEST_DELAY"):
        parse_delay(raw)


def test_client_retries_then_gives_up():
    import urllib.error

    from elenchos_ingest.diavgeia import Client

    calls, waits = [], []

    def opener(req, timeout):
        calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, None)

    c = Client("http://x", delay=0, opener=opener, attempts=3, first_wait=1, sleep=waits.append)
    with pytest.raises(RuntimeError, match="HTTP 503"):
        c.get_json("organizations.json")
    assert len(calls) == 3
    assert waits == [1, 2]


def test_client_does_not_retry_client_errors():
    import urllib.error

    from elenchos_ingest.diavgeia import Client

    calls = []

    def opener(req, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(req.full_url, 404, "missing", {}, None)

    with pytest.raises(RuntimeError, match="HTTP 404"):
        Client("http://x", delay=0, opener=opener, sleep=lambda s: None).get_json("nope.json")
    assert calls == [1]
