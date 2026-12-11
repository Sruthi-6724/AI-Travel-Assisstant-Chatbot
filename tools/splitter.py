from config import MAX_PEOPLE


def split_expenses(members, expenses) -> dict:
    """Equal split. Returns each person's balance and who should pay whom."""
    if not isinstance(members, list) or not isinstance(expenses, list):
        return {"error": "members and expenses must be lists."}
    names = [str(m).strip() for m in members if str(m).strip()]
    if len(set(names)) != len(names):
        return {"error": "Member names must be unique."}
    if not 2 <= len(names) <= MAX_PEOPLE:
        return {"error": f"Need between 2 and {MAX_PEOPLE} members."}

    paid = {m: 0 for m in names}           # in paise
    for e in expenses:
        try:
            who, amount = str(e["paid_by"]).strip(), float(e["amount"])
        except (KeyError, TypeError, ValueError):
            return {"error": "Each expense needs paid_by and a numeric amount."}
        if who not in paid:
            return {"error": f"'{who}' is not in the members list."}
        if amount <= 0:
            return {"error": "Expense amounts must be positive."}
        paid[who] += round(amount * 100)

    total = sum(paid.values())
    share = total / len(names)
    balance = {m: paid[m] - share for m in names}   # positive means they are owed money

    debtors = sorted([[m, -b] for m, b in balance.items() if b < -0.5], key=lambda x: -x[1])
    creditors = sorted([[m, b] for m, b in balance.items() if b > 0.5], key=lambda x: -x[1])

    settlements, i, j = [], 0, 0
    while i < len(debtors) and j < len(creditors):   # largest debtor pays largest creditor
        pay = min(debtors[i][1], creditors[j][1])
        settlements.append({"from": debtors[i][0], "to": creditors[j][0],
                            "amount": round(pay / 100, 2)})
        debtors[i][1] -= pay
        creditors[j][1] -= pay
        if debtors[i][1] < 0.5:
            i += 1
        if creditors[j][1] < 0.5:
            j += 1

    return {
        "currency": "INR",
        "total_spent": round(total / 100, 2),
        "share_per_person": round(share / 100, 2),
        "balances": {m: round(b / 100, 2) for m, b in balance.items()},
        "settlements": settlements,
    }