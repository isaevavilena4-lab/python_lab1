import pytest

from shop import Shop, ShopError


def test_reserve_and_cancel():
    shop = Shop({"A": 5})

    shop.reserve("r1", "A", 2)
    assert shop.get_state() == {"available": {"A": 3}, "active_ids": ["r1"]}

    shop.cancel("r1")
    assert shop.get_state() == {"available": {"A": 5}, "active_ids": []}


def test_not_enough_stock():
    shop = Shop({"A": 1})

    with pytest.raises(ShopError) as error:
        shop.reserve("r1", "A", 2)

    assert error.value.code == "insufficient_stock"
    assert shop.get_state() == {"available": {"A": 1}, "active_ids": []}
