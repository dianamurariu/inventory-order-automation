import json
from pathlib import Path

import pytest

from src.store import Product

ERROR_MAP = {
    "ValueError": ValueError,
    "KeyError": KeyError,
}

def _load_order_cases(section: str):
    data_path= Path(__file__).resolve().parent.parent / "data" / "test_orders.json"
    with data_path.open("r", encoding="utf-8") as file:
        raw= json.load(file)
    return raw[section]


@pytest.mark.smoke
def test_create_and_confirm_order_updates_stock_and_total(store):
    order = store.create_and_confirm_order(
        order_id="ORD-SMOKE-1",
        items=[("PROD-001", 3)],
    )

    assert order.order_id == "ORD-SMOKE-1"
    assert order.status == "confirmed"
    assert order.total == 1050.0
    assert store.products["PROD-001"].stock == 12


@pytest.mark.regression
@pytest.mark.parametrize(
    "case",
    _load_order_cases("valid_orders"),
    ids=lambda c: c["test_id"],
)

def test_valid_orders_from_json(store, case):
    items = [(sku, qty) for sku, qty in case["items"]]
    order = store.create_and_confirm_order(order_id=case["order_id"], items=items)

    assert order.status == "confirmed"
    assert order.total == case["expected_total"]

    for sku, expected_stock in case["expected_remaining_stock"].items():
        assert store.products[sku].stock == expected_stock


@pytest.mark.negative
@pytest.mark.parametrize(
    "case",
    _load_order_cases("invalid_orders"),
    ids=lambda c: c["test_id"],
)

def test_invalid_orders_raise_expected_exception(store, case):
    expected_exc = ERROR_MAP[case["expected_error"]]
    items = [(sku, qty) for sku, qty in case["items"]]

    with pytest.raises(expected_exc):
        store.create_and_confirm_order(order_id=case["order_id"], items=items)


@pytest.mark.regression
def test_order_lifecycle_and_stock_restoration_on_cancel(store):
    order = store.create_and_confirm_order(
        order_id="ORD-CANCEL-1",
        items=[("PROD-003", 2)],
    )
    assert store.products["PROD-003"].stock == 8

    cancelled_order = store.cancel_order(order.order_id)
    assert cancelled_order.status == "cancelled"
    assert store.products["PROD-003"].stock == 10


@pytest.mark.regression
def test_delivered_order_cannot_be_cancelled(store):
    order = store.create_and_confirm_order(
        order_id="ORD-DELIVER-1",
        items=[("PROD-001", 1)],
    )
    store.deliver_order(order.order_id)
    assert order.status == "delivered"

    with pytest.raises(ValueError):
        store.cancel_order(order.order_id)


@pytest.mark.smoke
def test_products_needing_restock(store):
    restock_list = store.products_needing_restock()
    skus = [p.sku for p in restock_list]

    # PROD-002 has stock=4 and min_threshold=5 in test_orders.json
    assert "PROD-002" in skus
    assert "PROD-001" not in skus


@pytest.mark.negative
@pytest.mark.parametrize(
    "price,stock,min_threshold",
    [
        (-10.0, 5, 2),
        (50.0, -1, 2),
        (50.0, 5, -3),
    ],
)

def test_product_rejects_negative_values(price, stock, min_threshold):
    with pytest.raises(ValueError):
        Product(sku="SKU-NEG", name="Test Item", price= price, stock= stock, min_threshold= min_threshold)