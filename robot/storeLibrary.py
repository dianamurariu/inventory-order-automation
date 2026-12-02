import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

from robot.api.deco import keyword, library

# Ensure project root is on sys.path so 'from src...' works regardless of working/library directory
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.store import Product, OnlineStore

@library(scope="TEST")
class StoreLibrary:
    """Keyword library connecting Robot Framework with the OnlineStore domain model."""

    def __init__(self) -> None:
        # Resolve project root and test data JSON path
        self.base_dir = Path(__file__).resolve().parent.parent
        self.data_file = self.base_dir / "data" / "test_orders.json"
        self.store: OnlineStore | None = None
        self.last_order = None
        self.last_error: Exception | None = None

    @keyword("Initialize Store With Default Products")
    def initialize_store_with_default_products(self, store_name: str = "TechNova Online Store") -> None:
        # Build a fresh store instance populated with products from JSON
        data = self._load_json_data()
        self.store = OnlineStore(name=store_name)
        for item in data["products"]:
            product = Product(
                sku= item["sku"],
                name= item["name"],
                price= float(item["price"]),
                stock= int(item["stock"]),
                min_threshold= int(item.get("min_minthreshold", 5)),
            )
            self.store.add_product(product)
        self.last_order = None
        self.last_error = None

    @keyword("Get Order Case From Json")
    def get_order_case_from_json(self, section: str, test_id: str) -> Dict[str, Any]:
        # Retrieve a specific scenario by test_id from valid_orders or invalid_orders
        data = self._load_json_data()
        for case in data[section]:
            if case ["test_id"] == test_id:
                return case
        raise ValueError(f"Test case '{test_id}' not found  in section '{section}'.")

    @keyword("Create And Confirm Order")
    def create_and_confirm_order(self, order_id: str, raw_items: List[List[Any]]) -> None:
        assert self.store is not None, "Store is not initialized."
        # Convert JSON lists into (sku, quantity) tuples expected by the domain layer
        items: List[Tuple[str, int]] = [(str(sku), int(qty)) for sku, qty in raw_items]
        self.last_error = None
        try:
            self.last_order = self.store.create_and_confirm_order(order_id=order_id, items=items)
        except Exception as exc:
            self.last_error = exc
            raise

    @keyword("Create And Confirm Order Expecting Error")
    def create_and_confirm_order_expecting_error(
        self, order_id: str, raw_items: List[List[Any]], expected_error_name: str
        ) -> None:
        assert self.store is not None, "Store is not initialized."
        items: List[Tuple[str, int]] = [(str(sku), int(qty)) for sku, qty in raw_items]
        try: 
            self.store.create_and_confirm_order(order_id=order_id, items=items)
        except Exception as exc:
            # Verify the raised exception class matches the expected error type
            actual_name = type(exc).__name__
            assert actual_name == expected_error_name, (
                f"Expected exception '{expected_error_name}', but got '{actual_name}': {exc}. "
            )
            return
        raise AssertionError(f"Expected exception '{expected_error_name}', but no exception was raise.")

    @keyword("Cancel Order")
    def cancel_order(self, order_id: str) -> None:
        assert self.store is not None, "Store is not initialized."
        self.last_order = self.store.cancel_order(order_id)

    @keyword("Last Order Status Should Be")
    def last_order_status_should_be(self, expected_status: str) -> None:
        assert self.last_order is not None, "No order available."
        assert self.last_order.status == expected_status, (
            f"Expected status '{expected_status}', got '{self.last_order.status}'. "
        )


    @keyword("Last Order Total Should Be")
    def last_order_total_should_be(self, expected_total: float) -> None:
        assert self.last_order is not None, "No order available."
        actual = float(self.last_order.total)
        expected = float(expected_total)
        assert abs(actual - expected)< 1e-6, (
            f"Expected total '{expected_total}', got '{self.last_order.total}'. "
        )

    @keyword("Product Stock Should Be")
    def product_stock_should_be(self, sku: str, expected_stock: int) -> None:
        assert self.store is not None, "Store is not initialized."
        actual_stock = self.store.products[sku].stock
        assert actual_stock == int(expected_stock), (
            f"Expected stock '{expected_stock}' for '{sku}', got '{actual_stock}'. "
        )

    def _load_json_data(self) -> Dict[str, Any]:
        # Load external test data file once per helper call
        with self.data_file.open("r", encoding="utf-8") as file:
            return json.load(file)