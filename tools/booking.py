import uuid
from datetime import date, datetime

from config import MAX_DAYS, MAX_PEOPLE
from tools._data import load_data


def _parse(value):
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def create_booking(hotel_name, city, guest_name, check_in, check_out, guests=1) -> dict:
    """SIMULATED booking: validates everything, takes no payment, stores nothing."""
    try:
        d_in, d_out = _parse(check_in), _parse(check_out)
        guests = int(guests)
    except (TypeError, ValueError):
        return {"error": "Dates must look like 2027-01-10 and guests must be a whole number."}

    if d_in < date.today():
        return {"error": "Check-in date is in the past."}
    nights = (d_out - d_in).days
    if not 1 <= nights <= MAX_DAYS:
        return {"error": f"Stay must be between 1 and {MAX_DAYS} nights."}
    if not 1 <= guests <= MAX_PEOPLE:
        return {"error": f"Guests must be between 1 and {MAX_PEOPLE}."}
    if not str(guest_name).strip():
        return {"error": "Guest name is required."}

    hotel = next((h for h in load_data()["hotels"]
                  if h["name"].lower() == str(hotel_name).strip().lower()
                  and h["city"].lower() == str(city).strip().lower()), None)
    if hotel is None:
        return {"error": f"No hotel named '{hotel_name}' in {city}. Use search_hotels to find valid names."}

    return {
        "status": "SIMULATED_CONFIRMED",
        "booking_id": "YT-" + uuid.uuid4().hex[:8].upper(),
        "hotel": hotel["name"], "city": hotel["city"],
        "guest_name": str(guest_name).strip(), "guests": guests,
        "check_in": str(d_in), "check_out": str(d_out), "nights": nights,
        "price_per_night": hotel["price_per_night"],
        "total_price": nights * hotel["price_per_night"], "currency": "INR",
        "note": "Demo booking only. No payment taken and nothing is reserved.",
    }