from tools.weather import get_weather
from tools.places import get_place_info
from tools.nearby import find_nearby
from tools.budget import calculate_budget
from tools.hotels import search_hotels
from tools.splitter import split_expenses
from tools.booking import create_booking

TOOLS = [
    {"type": "function", "function": {
        "name": "get_weather",
        "description": "Get the daily weather forecast (temperature, rain) for a city.",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "City or town name"},
            "days": {"type": "integer", "description": "Forecast days, 1 to 16"}},
            "required": ["city"]}}},

    {"type": "function", "function": {
        "name": "get_place_info",
        "description": "Get history and key facts about a place or landmark from Wikipedia.",
        "parameters": {"type": "object", "properties": {
            "place": {"type": "string", "description": "Place or landmark name"}},
            "required": ["place"]}}},

    {"type": "function", "function": {
        "name": "find_nearby",
        "description": "Find places near a city centre using OpenStreetMap: food (restaurants, cafes), attractions (sights, museums, viewpoints) or stay (hotels, hostels). A map is shown to the user automatically.",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "City or town name"},
            "category": {"type": "string", "enum": ["food", "attractions", "stay"]},
            "radius_m": {"type": "integer", "description": "Search radius in metres, 500 to 10000"}},
            "required": ["city", "category"]}}},

    {"type": "function", "function": {
        "name": "calculate_budget",
        "description": "Estimate the total trip cost in INR for a group. Always use this for any cost estimate; never calculate money yourself.",
        "parameters": {"type": "object", "properties": {
            "people": {"type": "integer", "description": "Number of travelers"},
            "days": {"type": "integer", "description": "Number of days"},
            "style": {"type": "string", "enum": ["budget", "standard", "luxury"],
                      "description": "Travel style. Use standard if the user does not say."},
            "city": {"type": "string", "description": "Destination city, if known"}},
            "required": ["people", "days"]}}},

    {"type": "function", "function": {
        "name": "search_hotels",
        "description": "Find hotels in a city, optionally under a price per night or above a minimum rating.",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "City name"},
            "max_price_per_night": {"type": "number", "description": "Maximum price per night in INR"},
            "min_rating": {"type": "number", "description": "Minimum rating from 1 to 5"}},
            "required": ["city"]}}},

    {"type": "function", "function": {
        "name": "split_expenses",
        "description": "Split shared trip expenses equally and say who owes whom. Pass ALL expenses so far, since this tool remembers nothing between calls. Never do the split math yourself.",
        "parameters": {"type": "object", "properties": {
            "members": {"type": "array", "items": {"type": "string"},
                        "description": "Names of everyone sharing the costs"},
            "expenses": {"type": "array", "description": "Every expense so far",
                         "items": {"type": "object", "properties": {
                             "paid_by": {"type": "string", "description": "Who paid, must be one of members"},
                             "amount": {"type": "number", "description": "Amount paid in INR"},
                             "description": {"type": "string", "description": "What it was for"}},
                             "required": ["paid_by", "amount"]}}},
            "required": ["members", "expenses"]}}},

    {"type": "function", "function": {
        "name": "create_booking",
        "description": "Create a SIMULATED hotel booking (no payment, not real). Only call after the user has confirmed the hotel, dates and name.",
        "parameters": {"type": "object", "properties": {
            "hotel_name": {"type": "string", "description": "Exact hotel name from search_hotels"},
            "city": {"type": "string", "description": "City of the hotel"},
            "guest_name": {"type": "string", "description": "Name for the booking"},
            "check_in": {"type": "string", "description": "Check-in date, YYYY-MM-DD"},
            "check_out": {"type": "string", "description": "Check-out date, YYYY-MM-DD"},
            "guests": {"type": "integer", "description": "Number of guests, default 1"}},
            "required": ["hotel_name", "city", "guest_name", "check_in", "check_out"]}}},
]

# Only functions listed here can ever be executed
FUNCS = {
    "get_weather": get_weather,
    "get_place_info": get_place_info,
    "find_nearby": find_nearby,
    "calculate_budget": calculate_budget,
    "search_hotels": search_hotels,
    "split_expenses": split_expenses,
    "create_booking": create_booking,
}