from app.agent.coupons import choose_coupon
from app.swiggy.fixtures import COUPONS


def test_best_cod_coupon_wins_and_online_only_never_does():
    sections = COUPONS["rest_spice"]
    choice = choose_coupon(sections, item_subtotal=550)
    assert choice["id"] == "POOL50"
    assert choice["discount"] == 50
    considered = {row["id"]: row for row in choice["considered"]}
    assert considered["SAVE80"]["eligible"] is False
    assert considered["SAVE80"]["min_order"] == 799
    assert considered["MEGA120"]["eligible"] is False
    assert considered["MEGA120"]["online_only"] is True


def test_save80_threshold():
    low = choose_coupon(COUPONS["rest_spice"], item_subtotal=550)
    assert low["id"] == "POOL50"
    high = choose_coupon(COUPONS["rest_spice"], item_subtotal=900)
    assert high["id"] == "SAVE80"
    assert high["discount"] == 80


def test_mega120_never_wins():
    for subtotal in (550, 900, 2000):
        choice = choose_coupon(COUPONS["rest_spice"], item_subtotal=subtotal)
        assert choice["id"] != "MEGA120"


def test_coupon_code_is_not_cod():
    sections = [
        {
            "coupons": [
                {
                    "id": "CODE50",
                    "applicable": True,
                    "title": "FLAT ₹50 OFF",
                    "subtitle": "Use code CODE50 above ₹100",
                    "description": "Enter the code at checkout.",
                    "ribbon_text": "",
                    "terms_and_conditions": {"bullet_texts": []},
                }
            ]
        }
    ]
    choice = choose_coupon(sections, item_subtotal=550, require_cod=True)
    assert choice["id"] is None
    assert choice["discount"] == 0
