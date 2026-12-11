import requests

from config import HTTP_TIMEOUT, USER_AGENT

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

FILTERS = {
    "food": ['["amenity"~"^(restaurant|cafe|fast_food)$"]'],
    "attractions": ['["tourism"~"^(attraction|museum|viewpoint)$"]', '["historic"]'],
    "stay": ['["tourism"~"^(hotel|guest_house|hostel)$"]'],
}


def find_nearby(city, category="attractions", radius_m=3000) -> dict:
    """Named places near a city centre, from OpenStreetMap. Never raises."""
    category = str(category).lower()
    if category not in FILTERS:
        return {"error": f"category must be one of: {', '.join(FILTERS)}."}
    try:
        radius = max(500, min(int(radius_m), 10000))
    except (TypeError, ValueError):
        return {"error": "radius_m must be a number."}

    try:
        geo = requests.get(GEO_URL, params={"name": city, "count": 1},
                           timeout=HTTP_TIMEOUT).json()
        found = geo.get("results")
        if not found:
            return {"error": f"Could not find a city named '{city}'."}
        lat, lon, name = found[0]["latitude"], found[0]["longitude"], found[0]["name"]

        parts = "".join(f'node{f}["name"](around:{radius},{lat},{lon});'
                        for f in FILTERS[category])
        query = f"[out:json][timeout:15];({parts});out 30;"
        resp = requests.post(OVERPASS_URL, data={"data": query},
                             headers={"User-Agent": USER_AGENT}, timeout=20)
        elements = resp.json().get("elements", [])
    except (requests.RequestException, ValueError):
        return {"error": "The map data service is busy right now. Try again in a moment."}

    places = []
    for el in elements[:12]:
        tags = el.get("tags", {})
        places.append({
            "name": tags.get("name"), "lat": el["lat"], "lon": el["lon"],
            "category": category,
            "detail": tags.get("cuisine") or tags.get("tourism") or tags.get("historic") or "",
        })
    if not places:
        return {"city": name, "category": category, "places": [],
                "note": "Nothing found. Try a larger radius."}
    return {"city": name, "category": category, "places": places,
            "note": "Community-maintained OpenStreetMap data. May be incomplete."}