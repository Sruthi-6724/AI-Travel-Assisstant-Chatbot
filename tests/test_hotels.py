from tools.hotels import search_hotels


def test_city_is_case_insensitive():
    assert len(search_hotels("hAmPi")["hotels"]) == 3


def test_price_filter():
    r = search_hotels("Hampi", max_price_per_night=2000)
    assert r["hotels"] and all(h["price_per_night"] <= 2000 for h in r["hotels"])


def test_no_match_returns_empty_list():
    assert search_hotels("Goa", max_price_per_night=100)["hotels"] == []


def test_unknown_city():
    assert "error" in search_hotels("Atlantis")