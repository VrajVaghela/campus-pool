from app.agent.split import split_bill, split_integer


def test_shared_pool_splits_evenly_and_items_stay_with_who_ordered_them():
    items = [
        {"member_id": "diya", "member_name": "Diya", "name": "Paneer Roll", "price": 120, "qty": 1},
        {"member_id": "aarav", "member_name": "Aarav", "name": "Chicken Dum Biryani", "price": 180, "qty": 1},
        {"member_id": "kabir", "member_name": "Kabir", "name": "Egg Roll", "price": 110, "qty": 1},
        {"member_id": "you", "member_name": "You", "name": "Veg Manchurian", "price": 140, "qty": 1},
    ]
    bill = split_bill(items, discount=50, host_id="you")
    assert bill["item_total"] == 550
    assert bill["fee_total"] == 66
    assert bill["discount"] == 50
    assert bill["net_shared"] == 16
    assert bill["grand_total"] == 566
    due = {person["member_id"]: person["due"] for person in bill["people"]}
    assert due == {"diya": 124, "aarav": 184, "kabir": 114, "you": 144}
    assert sum(due.values()) == bill["grand_total"]
    assert all(person["shared"] == 4 for person in bill["people"])
    settlement = bill["settlement"]
    assert settlement["host_pays_swiggy"] == 566
    assert settlement["host_net"] == 144
    assert sum(row["amount"] for row in settlement["collect"]) == 422


def test_split_remainder_display_order():
    people = [
        {"member_id": "diya", "member_name": "Diya", "name": "Chai", "price": 20, "qty": 1},
        {"member_id": "aarav", "member_name": "Aarav", "name": "Chai", "price": 20, "qty": 1},
        {"member_id": "kabir", "member_name": "Kabir", "name": "Chai", "price": 20, "qty": 1},
        {"member_id": "you", "member_name": "You", "name": "Chai", "price": 20, "qty": 1},
    ]

    def shares(discount: int) -> list[int]:
        bill = split_bill(people, discount=discount)
        return [person["shared"] for person in bill["people"]]

    assert shares(50) == [4, 4, 4, 4]
    assert shares(48) == [5, 5, 4, 4]
    assert shares(68) == [-1, -1, 0, 0]
    assert split_integer(16, 4) == [4, 4, 4, 4]
    assert split_integer(18, 4) == [5, 5, 4, 4]
    assert split_integer(-2, 4) == [-1, -1, 0, 0]
