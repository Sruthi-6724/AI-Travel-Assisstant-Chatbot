from config import MAX_DAYS, MAX_PEOPLE
from tools._data import load_data


def calculate_budget(people, days, style="standard", city=None) -> dict:
    """Rough trip budget in INR. The LLM extracts the numbers; Python does the math."""
    try:
        people, days = int(people), int(days)
    except (TypeError, ValueError):
        return {"error": "people and days must be whole numbers."}
    if not 1 <= people <= MAX_PEOPLE:
        return {"error": f"people must be between 1 and {MAX_PEOPLE}."}
    if not 1 <= days <= MAX_DAYS:
        return {"error": f"days must be between 1 and {MAX_DAYS}."}

    data = load_data()
    rates = data["cost_rates"]
    style = str(style).lower()
    if style not in rates:
        return {"error": f"style must be one of: {', '.join(rates)}."}

    factor = data.get("city_factor", {}).get(str(city).lower(), 1.0) if city else 1.0
    breakdown = {item: round(rate * factor * people * days)
                 for item, rate in rates[style].items()}
    total = sum(breakdown.values())

    return {
        "people": people, "days": days, "style": style,
        "city": city, "currency": "INR",
        "breakdown": breakdown,
        "total": total,
        "per_person_total": round(total / people),
        "per_person_per_day": round(total / people / days),
        "note": "Rough estimate from average daily costs. Excludes flights and long-distance travel.",
    }