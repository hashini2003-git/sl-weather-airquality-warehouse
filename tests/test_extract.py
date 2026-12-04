import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

# tests folder eken src folder eka hoyaganna puluwan wenna
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import extract  # noqa: E402


def test_load_cities_returns_five_cities_with_coordinates():
    cities = extract.load_cities()
    assert len(cities) == 5
    for city in cities:
        assert "name" in city
        assert -90 <= city["latitude"] <= 90
        assert -180 <= city["longitude"] <= 180


def test_fetch_json_returns_data_on_success():
    fake = MagicMock()
    fake.json.return_value = {"hourly": {"time": ["2026-12-04T00:00"]}}
    fake.raise_for_status.return_value = None

    with patch("extract.requests.get", return_value=fake):
        result = extract.fetch_json("http://example.com", {})

    assert result["hourly"]["time"] == ["2026-12-04T00:00"]


def test_fetch_json_retries_then_succeeds():
    good = MagicMock()
    good.json.return_value = {"ok": True}
    good.raise_for_status.return_value = None

    # palaweni deka fail, thunweni eka hari
    side_effects = [requests.ConnectionError("down"), requests.ConnectionError("down"), good]

    with patch("extract.requests.get", side_effect=side_effects) as mock_get, \
         patch("extract.time.sleep"):
        result = extract.fetch_json("http://example.com", {}, retries=3)

    assert result == {"ok": True}
    assert mock_get.call_count == 3


def test_fetch_json_raises_after_all_retries_fail():
    with patch("extract.requests.get", side_effect=requests.ConnectionError("down")) as mock_get, \
         patch("extract.time.sleep"):
        with pytest.raises(requests.ConnectionError):
            extract.fetch_json("http://example.com", {}, retries=3)

    assert mock_get.call_count == 3