from datetime import date, timedelta

from tools.booking import create_booking

START = date.today() + timedelta(days=30)


def test_valid_booking():
    r = create_booking("Sunset Bay Hotel", "Goa", "Rahul",
                       str(START), str(START + timedelta(days=3)), 2)
    assert r["status"] == "SIMULATED_CONFIRMED"
    assert r["nights"] == 3 and r["total_price"] == 3 * 2800


def test_unknown_hotel():
    r = create_booking("Fake Hotel", "Goa", "Rahul", str(START), str(START + timedelta(days=1)))
    assert "error" in r


def test_checkout_before_checkin():
    r = create_booking("Sunset Bay Hotel", "Goa", "Rahul",
                       str(START + timedelta(days=3)), str(START))
    assert "error" in r


def test_past_date():
    r = create_booking("Sunset Bay Hotel", "Goa", "Rahul", "2020-01-01", "2020-01-03")
    assert "error" in r