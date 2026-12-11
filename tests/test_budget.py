from tools.budget import calculate_budget


def test_total_matches_breakdown():
    r = calculate_budget(4, 3, "standard")
    assert r["total"] == sum(r["breakdown"].values())


def test_known_value():
    # standard = 3200 per person per day, 4 people, 3 days, no city factor
    assert calculate_budget(4, 3, "standard")["total"] == 38400


def test_city_factor_changes_total():
    assert calculate_budget(2, 2, "standard", "Goa")["total"] > calculate_budget(2, 2, "standard")["total"]


def test_rejects_bad_input():
    assert "error" in calculate_budget(0, 3)
    assert "error" in calculate_budget(4, 999)
    assert "error" in calculate_budget("abc", 3)
    assert "error" in calculate_budget(2, 2, "gold")