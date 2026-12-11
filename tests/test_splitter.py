from tools.splitter import split_expenses


def test_simple_split():
    r = split_expenses(["A", "B", "C"], [{"paid_by": "A", "amount": 900}])
    assert r["share_per_person"] == 300
    assert {(s["from"], s["to"], s["amount"]) for s in r["settlements"]} == {("B", "A", 300), ("C", "A", 300)}


def test_balances_sum_to_zero():
    r = split_expenses(["A", "B", "C"], [{"paid_by": "A", "amount": 1000}, {"paid_by": "B", "amount": 333.33}])
    assert abs(sum(r["balances"].values())) < 0.05


def test_rejects_unknown_payer():
    assert "error" in split_expenses(["A", "B"], [{"paid_by": "Z", "amount": 10}])


def test_rejects_negative_amount():
    assert "error" in split_expenses(["A", "B"], [{"paid_by": "A", "amount": -5}])