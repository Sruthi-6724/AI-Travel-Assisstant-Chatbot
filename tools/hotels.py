from tools._data import load_data


def search_hotels(city, max_price_per_night=None, min_rating=None) -> dict:
    """Search the sample hotel list. Swap this file's data source for a real API later."""
    hotels = load_data()["hotels"]
    city_key = str(city).strip().lower()
    matches = [h for h in hotels if h["city"].lower() == city_key]

    if not matches:
        cities = sorted({h["city"] for h in hotels})
        return {"error": f"No hotel data for '{city}'. Available cities: {', '.join(cities)}."}

    try:
        if max_price_per_night is not None:
            matches = [h for h in matches if h["price_per_night"] <= float(max_price_per_night)]
        if min_rating is not None:
            matches = [h for h in matches if h["rating"] >= float(min_rating)]
    except (TypeError, ValueError):
        return {"error": "max_price_per_night and min_rating must be numbers."}

    if not matches:
        return {"city": city, "hotels": [],
                "note": "No hotels matched those filters. Try a higher price limit or lower rating."}

    matches.sort(key=lambda h: (-h["rating"], h["price_per_night"]))
    return {"city": matches[0]["city"], "currency": "INR", "hotels": matches,
            "note": "Sample data for demonstration, not live availability."}