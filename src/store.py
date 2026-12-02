from dataclasses import dataclass, field
from typing import Dict, List, Tuple

VALID_TRANSITIONS ={
    "new" : {"confirmed", "cancelled"},
    "confirmed" : {"delivered", "cancelled"},
    "delivered" : set(),
    "canceled" : set(),
}

@dataclass
class Product:
    sku: str
    name: str
    price: float
    stock: int
    min_threshold: int = 5

    def __post_init__(self) -> None:
        if self.price < 0:
            raise ValueError("Product price cannot be negative.")
        if self.stock < 0:
            raise ValueError("Product stock cannot be negative.")
        if self.min_threshold < 0:
            raise ValueError("Minimum threshold cannot be negative.")

    def has_sufficient_stock(self, quantity: int) -> bool:
        return quantity > 0 and self.stock >= quantity

    def add_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Added quantity must be positive.")
        self.stock += quantity

    def decrease_stock(self, quantity: int) -> None:
        if quantity <=0:
            raise ValueError("Decreased quantity must be positive.")
        if not self.has_sufficient_stock(quantity):
            raise ValueError(f"Insufficient stock for product {self.sku}.")
        self.stock -= quantity

    def needs_restock(self) -> bool:
        return self.stock <= self.min_threshold

@dataclass
class Order:
    order_id: str
    items: List[Tuple[str, int]]
    total: float = 0.0
    status: str = "new"

    def change_status(self, new_status: str) -> None:
        if new_status not in VALID_TRANSITIONS.get(self.status, set()):
            raise ValueError(f"Invalid status transition from '{self.status}' to '{new_status}' for order {self.order_id}.")
        self.status = new_status

@dataclass
class OnlineStore:
    name: str
    products: Dict[str, Product] = field(default_factory=dict)
    orders: Dict[str, Order] = field(default_factory=dict)

    def add_product(self, product: Product) -> None:
        self.products[product.sku] = product

    def create_and_confirm_order(self, order_id: str, items:List[Tuple[str, int]]) -> Order:
        if not items:
            raise ValueError("Order must contain at least one item.")

        calculated_total = 0.0
        for sku, quantity in items:
            if sku not in self.products:
                raise KeyError(f"Product '{sku}' does not exist in store.")
            product = self.products[sku]
            if not product.has_sufficient_stock(quantity):
                raise ValueError(f"Insufficient stock for '{sku}': requested {quantity}, available {product.stock}.")
            calculated_total += product.price * quantity

        for sku, quantity in items:
            self.products[sku].decrease_stock(quantity)

        order = Order(
            order_id= order_id,
            items=items,
            total=round(calculated_total, 2),
            status="new",
        )
        order.change_status("confirmed")
        self.orders[order_id] = order
        return order

    def deliver_order(self, order_id: str) -> Order:
        order = self._get_order(order_id)
        order.change_status("delivered")
        return order

    def cancel_order(self, order_id: str) -> Order:
        order = self._get_order(order_id)
        previous_status = order.status
        order.change_status("cancelled")

        if previous_status == "confirmed":
            for sku, quantity in order.items:
                self.products[sku].add_stock(quantity)

        return order

    def products_needing_restock(self) -> List[Product]:
        return [product for product in self.products.values() if product.needs_restock()]

    def _get_order(self, order_id: str) -> Order:
        if order_id not in self.orders:
            raise KeyError(f"Order '{order_id}' does not exist.")
        return self.orders[order_id]