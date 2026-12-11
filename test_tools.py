from tools.weather import get_weather
from tools.places import get_place_info
from tools.nearby import find_nearby
from tools.budget import calculate_budget
from tools.hotels import search_hotels
from tools.splitter import split_expenses
from tools.booking import create_booking

print(get_weather("Hampi", 3), "\n")
print(get_place_info("Virupaksha Temple"), "\n")
print(find_nearby("Jaipur", "food"), "\n")
print(calculate_budget(4, 3, "standard", "Goa"), "\n")
print(search_hotels("Hampi", max_price_per_night=2000), "\n")
print(split_expenses(["Rahul", "Priya", "Sam"],
                     [{"paid_by": "Rahul", "amount": 6000}, {"paid_by": "Priya", "amount": 1500}]), "\n")
print(create_booking("Sunset Bay Hotel", "Goa", "Rahul", "2027-01-10", "2027-01-13", 3))