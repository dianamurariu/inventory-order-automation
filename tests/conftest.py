import json
from pathlib import Path
from typing import Any, Dict

import pytest

from src.store import OnlineStore, Product

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "test_orders.json"

@pytest.fixture(scope="session")
def test_data() -> Dict[str, Any]:
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)

@pytest.fixture
def store(test_data: Dict[str, Any]):
    online_store = OnlineStore(name="TechNova Online Store")

    for item in test_data["products"]:
        product = Product(
            sku = item["sku"],
            name = item["name"],
            price=item["price"],
            stock=item["stock"],
            min_threshold=item["min_threshold"]
        )
        online_store.add_product(product)

    yield online_store

    # Teardown / cleanup after each test
    online_store.orders.clear()
    online_store.products.clear()