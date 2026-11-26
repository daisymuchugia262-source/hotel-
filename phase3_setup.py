"""
phase3_setup.py — Completes Phase 3 (Business Logic / Services).

Creates and fills:
  - app/services/menu_service.py
  - app/services/order_service.py
  - app/services/payment_service.py
  - app/services/billing_service.py
  - app/services/auth_service.py
  - app/services/__init__.py
  - tests/test_services.py

Run from: C:\\Users\\user\\OneDrive\\Desktop\\scaffold.sh\\backend
    python phase3_setup.py

Idempotent — safe to re-run.
"""

from pathlib import Path


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote  {path}")


# ===========================================================================
# FILE CONTENTS
# ===========================================================================

MENU_SERVICE_PY = r'''"""
Menu service — thin layer over MenuRepository.
All business rules about menu items live here (none currently beyond lookups).
"""
from __future__ import annotations

from typing import List, Optional

from app.core.exceptions import NotFoundError
from app.models.menu import MenuItem
from app.repositories.menu_repository import MenuRepository


class MenuService:
    def __init__(self, repo: Optional[MenuRepository] = None) -> None:
        self.repo = repo or MenuRepository()

    def list_menu(self) -> List[MenuItem]:
        """Return all menu items."""
        return self.repo.list_all()

    def list_available(self) -> List[MenuItem]:
        """Return only items currently available."""
        return self.repo.find_available()

    def list_by_category(self, category: str) -> List[MenuItem]:
        return self.repo.find_by_category(category)

    def get_item(self, item_id: int) -> MenuItem:
        item = self.repo.get_by_id(item_id)
        if item is None:
            raise NotFoundError(f"Menu item {item_id} not found")
        return item

    def add_item(self, item: MenuItem) -> MenuItem:
        return self.repo.create(item)

    def update_item(self, item: MenuItem) -> MenuItem:
        if item.id is None:
            raise ValueError("Cannot update item without id")
        updated = self.repo.update(item)
        if updated is None:
            raise NotFoundError(f"Menu item {item.id} not found")
        return updated
'''


ORDER_SERVICE_PY = r'''"""
Order service — creates orders, computes subtotals and grand total.

Accepts order lines as:
    [{"menu_item_id": 1, "quantity": 2}, {"menu_item_id": 3, "quantity": 1}]

Looks up the current price of each menu item and snapshots it.
"""
from __future__ import annotations

from decimal import Decimal
from typing import List, Optional

from app.core.constants import OrderStatus
from app.core.exceptions import NotFoundError, ValidationError
from app.models.menu import MenuItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.repositories.menu_repository import MenuRepository
from app.repositories.order_repository import OrderRepository


class OrderService:
    def __init__(
        self,
        order_repo: Optional[OrderRepository] = None,
        menu_repo: Optional[MenuRepository] = None,
    ) -> None:
        self.order_repo = order_repo or OrderRepository()
        self.menu_repo = menu_repo or MenuRepository()

    # ---- create ----
    def create_order(
        self,
        raw_items: List[dict],
        customer_id: Optional[int] = None,
        table_id: Optional[int] = None,
    ) -> Order:
        """Create an order. Items = [{'menu_item_id': int, 'quantity': int}, ...]"""
        if not raw_items:
            raise ValidationError("Order must contain at least one item")

        order = Order(customer_id=customer_id, table_id=table_id,
                      status=OrderStatus.PENDING)

        for raw in raw_items:
            menu_item_id = raw.get("menu_item_id")
            quantity = raw.get("quantity")

            if menu_item_id is None or quantity is None:
                raise ValidationError("Each order line needs menu_item_id and quantity")

            menu_item = self._fetch_menu_item(menu_item_id)

            line = OrderItem(
                menu_item_id=menu_item.id,
                item_name=menu_item.name,
                unit_price=menu_item.price,
                quantity=int(quantity),
            )
            line.compute_subtotal()
            order.items.append(line)

        order.total = sum((i.subtotal for i in order.items), Decimal("0.00"))
        return self.order_repo.create(order)

    # ---- read ----
    def get_order(self, order_id: int) -> Order:
        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order

    def list_orders(self) -> List[Order]:
        return self.order_repo.list_all()

    # ---- update ----
    def set_status(self, order_id: int, status: OrderStatus) -> Order:
        order = self.get_order(order_id)
        order.status = status
        updated = self.order_repo.update(order)
        if updated is None:
            raise NotFoundError(f"Order {order_id} not found")
        return updated

    # ---- helpers ----
    def _fetch_menu_item(self, menu_item_id: int) -> MenuItem:
        item = self.menu_repo.get_by_id(menu_item_id)
        if item is None:
            raise NotFoundError(f"Menu item {menu_item_id} not found")
        if not item.is_available:
            raise ValidationError(f"Menu item '{item.name}' is not available")
        return item
'''


PAYMENT_SERVICE_PY = r'''"""
Payment service — the heart of the billing flow.

Rules:
  * A payment must be > 0.
  * Payments can be partial — the order stays open until balance == 0.
  * Multiple payments accumulate until fully paid.
  * If a payment exceeds the balance, the overpaid amount is CHANGE.
  * Cancelled orders can't accept payments.
"""
from __future__ import annotations

from decimal import Decimal
from typing import List, Optional

from app.core.constants import OrderStatus, PaymentMethod
from app.core.exceptions import (
    NotFoundError, OrderNotPayableError, ValidationError,
)
from app.models.payment import Payment
from app.repositories.order_repository import OrderRepository
from app.repositories.payment_repository import PaymentRepository


class PaymentService:
    def __init__(
        self,
        payment_repo: Optional[PaymentRepository] = None,
        order_repo: Optional[OrderRepository] = None,
    ) -> None:
        self.payment_repo = payment_repo or PaymentRepository()
        self.order_repo = order_repo or OrderRepository()

    # ---- public ----
    def add_payment(
        self,
        order_id: int,
        amount: Decimal | str | int | float,
        method: PaymentMethod = PaymentMethod.CASH,
        reference: str = "",
    ) -> Payment:
        """Record a payment. Allows partial, exact, or overpayment."""
        amt = Decimal(str(amount))
        if amt <= 0:
            raise ValidationError("Payment amount must be greater than zero")

        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        if order.status == OrderStatus.CANCELLED:
            raise OrderNotPayableError(f"Order {order_id} is cancelled")

        return self.payment_repo.create(
            Payment(order_id=order_id, amount=amt, method=method, reference=reference)
        )

    def total_paid(self, order_id: int) -> Decimal:
        return self.payment_repo.total_paid_for_order(order_id)

    def balance(self, order_id: int) -> Decimal:
        """Remaining amount owed (never negative)."""
        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        paid = self.total_paid(order_id)
        remaining = order.total - paid
        return remaining if remaining > 0 else Decimal("0.00")

    def change(self, order_id: int) -> Decimal:
        """Amount to give back if overpaid (never negative)."""
        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        paid = self.total_paid(order_id)
        over = paid - order.total
        return over if over > 0 else Decimal("0.00")

    def is_fully_paid(self, order_id: int) -> bool:
        return self.balance(order_id) == Decimal("0.00")

    def list_payments(self, order_id: int) -> List[Payment]:
        return self.payment_repo.find_by_order(order_id)
'''


BILLING_SERVICE_PY = r'''"""
Billing service — builds receipt data and (optionally) creates invoices.

The receipt is a plain dict that the frontend can render directly:
    {
        "order_id": 1,
        "items": [{"name": ..., "price": ..., "qty": ..., "subtotal": ...}],
        "total": "1200.00",
        "payments": [{"amount": "500.00", "method": "cash"}, ...],
        "total_paid": "1300.00",
        "change": "100.00",
        "balance": "0.00",
        "is_fully_paid": true,
    }
"""
from __future__ import annotations

from decimal import Decimal
from typing import Optional

from app.core.constants import DEFAULT_TAX_RATE, InvoiceStatus
from app.core.exceptions import NotFoundError
from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.order_repository import OrderRepository
from app.services.payment_service import PaymentService


class BillingService:
    def __init__(
        self,
        order_repo: Optional[OrderRepository] = None,
        invoice_repo: Optional[InvoiceRepository] = None,
        payment_service: Optional[PaymentService] = None,
    ) -> None:
        self.order_repo = order_repo or OrderRepository()
        self.invoice_repo = invoice_repo or InvoiceRepository()
        self.payment_service = payment_service or PaymentService()

    def build_receipt(self, order_id: int) -> dict:
        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")

        items = [
            {
                "name": i.item_name,
                "price": str(i.unit_price),
                "qty": i.quantity,
                "subtotal": str(i.subtotal),
            }
            for i in order.items
        ]

        payments = [
            {"id": p.id, "amount": str(p.amount),
             "method": p.method.value, "status": p.status.value}
            for p in self.payment_service.list_payments(order_id)
        ]

        total_paid = self.payment_service.total_paid(order_id)
        balance = self.payment_service.balance(order_id)
        change = self.payment_service.change(order_id)

        return {
            "order_id": order.id,
            "customer_id": order.customer_id,
            "table_id": order.table_id,
            "status": order.status.value,
            "items": items,
            "total": str(order.total),
            "payments": payments,
            "total_paid": str(total_paid),
            "balance": str(balance),
            "change": str(change),
            "is_fully_paid": balance == Decimal("0.00"),
        }

    def generate_invoice(self, order_id: int, invoice_number: str) -> Invoice:
        order = self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")

        tax_rate = Decimal(DEFAULT_TAX_RATE)
        subtotal = order.total
        tax = (subtotal * tax_rate).quantize(Decimal("0.01"))
        total = subtotal + tax

        existing = self.invoice_repo.find_by_order(order_id)
        if existing:
            return existing

        return self.invoice_repo.create(Invoice(
            order_id=order_id,
            invoice_number=invoice_number,
            subtotal=subtotal,
            tax=tax,
            total=total,
            status=InvoiceStatus.ISSUED,
        ))
'''


AUTH_SERVICE_PY = r'''"""
Auth service — password hashing and user authentication.

Uses hashlib (PBKDF2-HMAC-SHA256) — no external dependencies.
Format stored: "salt_hex$hash_hex"
"""
from __future__ import annotations

import hashlib
import hmac
import os
from typing import Optional

from app.core.constants import UserRole
from app.core.exceptions import AuthenticationError, DuplicateError
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repo: Optional[UserRepository] = None) -> None:
        self.user_repo = user_repo or UserRepository()

    # ---- hashing ----
    @staticmethod
    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
        return f"{salt.hex()}${digest.hex()}"

    @staticmethod
    def verify_password(password: str, stored: str) -> bool:
        try:
            salt_hex, digest_hex = stored.split("$")
        except ValueError:
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
        return hmac.compare_digest(actual, expected)

    # ---- registration / login ----
    def register(self, username: str, email: str, password: str,
                 role: UserRole = UserRole.WAITER) -> User:
        if self.user_repo.find_by_username(username):
            raise DuplicateError(f"Username '{username}' is taken")
        if self.user_repo.find_by_email(email):
            raise DuplicateError(f"Email '{email}' is already registered")

        user = User(
            username=username,
            email=email,
            password_hash=self.hash_password(password),
            role=role,
        )
        return self.user_repo.create(user)

    def login(self, username: str, password: str) -> User:
        user = self.user_repo.find_by_username(username)
        if user is None or not user.is_active:
            raise AuthenticationError("Invalid credentials")
        if not self.verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid credentials")
        return user
'''


SERVICES_INIT_PY = r'''"""Business-logic services — the only place business rules live."""
from app.services.menu_service    import MenuService
from app.services.order_service   import OrderService
from app.services.payment_service import PaymentService
from app.services.billing_service import BillingService
from app.services.auth_service    import AuthService

__all__ = [
    "MenuService", "OrderService", "PaymentService",
    "BillingService", "AuthService",
]
'''


TEST_SERVICES_PY = r'''"""
Phase 3 tests — business rules.
Run:  pytest tests/test_services.py -v
"""
from decimal import Decimal
import pytest

from app.database.session import JsonStore
from app.models.menu import MenuItem
from app.repositories.menu_repository      import MenuRepository
from app.repositories.order_repository     import OrderRepository
from app.repositories.payment_repository   import PaymentRepository
from app.repositories.invoice_repository   import InvoiceRepository
from app.repositories.user_repository      import UserRepository
from app.services.menu_service      import MenuService
from app.services.order_service     import OrderService
from app.services.payment_service   import PaymentService
from app.services.billing_service   import BillingService
from app.services.auth_service      import AuthService
from app.core.constants import OrderStatus, PaymentMethod, UserRole
from app.core.exceptions import (
    NotFoundError, ValidationError, OrderNotPayableError, AuthenticationError,
)


@pytest.fixture
def stores(tmp_path):
    """Bundle all repos pointing at an isolated data dir."""
    s = JsonStore(data_dir=tmp_path)
    return {
        "menu":      MenuRepository(store=s),
        "orders":    OrderRepository(store=s),
        "payments":  PaymentRepository(store=s),
        "invoices":  InvoiceRepository(store=s),
        "users":     UserRepository(store=s),
    }


@pytest.fixture
def menu_with_items(stores):
    repo = stores["menu"]
    return [
        repo.create(MenuItem(name="Biryani", price="450.00", category="food")),
        repo.create(MenuItem(name="Burger",  price="350.00", category="food")),
        repo.create(MenuItem(name="Soda",    price="100.00", category="drink")),
    ]


# =====================================================================
# MenuService
# =====================================================================
def test_menu_service_lists_and_gets(stores, menu_with_items):
    svc = MenuService(repo=stores["menu"])
    assert len(svc.list_menu()) == 3
    assert svc.get_item(menu_with_items[0].id).name == "Biryani"


def test_menu_service_raises_on_missing(stores):
    svc = MenuService(repo=stores["menu"])
    with pytest.raises(NotFoundError):
        svc.get_item(999)


# =====================================================================
# OrderService
# =====================================================================
def test_create_order_computes_total(stores, menu_with_items):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    biryani, burger, _ = menu_with_items

    order = svc.create_order([
        {"menu_item_id": biryani.id, "quantity": 2},   # 900
        {"menu_item_id": burger.id,  "quantity": 3},   # 1050
    ])

    assert len(order.items) == 2
    assert order.total == Decimal("1950.00")
    assert order.items[0].subtotal == Decimal("900.00")
    assert order.items[1].subtotal == Decimal("1050.00")


def test_create_order_rejects_empty(stores, menu_with_items):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    with pytest.raises(ValidationError):
        svc.create_order([])


def test_create_order_rejects_unknown_item(stores):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    with pytest.raises(NotFoundError):
        svc.create_order([{"menu_item_id": 999, "quantity": 1}])


def test_create_order_rejects_zero_qty(stores, menu_with_items):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    with pytest.raises(ValueError):
        svc.create_order([{"menu_item_id": menu_with_items[0].id, "quantity": 0}])


def test_set_status(stores, menu_with_items):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    order = svc.create_order([{"menu_item_id": menu_with_items[0].id, "quantity": 1}])
    updated = svc.set_status(order.id, OrderStatus.PREPARING)
    assert updated.status == OrderStatus.PREPARING


# =====================================================================
# PaymentService — the key billing rules
# =====================================================================
def _make_order(stores, menu_with_items, qty_biryani=2, qty_burger=3):
    svc = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    return svc.create_order([
        {"menu_item_id": menu_with_items[0].id, "quantity": qty_biryani},
        {"menu_item_id": menu_with_items[1].id, "quantity": qty_burger},
    ])


def test_partial_payment_keeps_balance(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    svc = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    svc.add_payment(order.id, "500")
    assert svc.balance(order.id) == Decimal("1450.00")
    assert svc.is_fully_paid(order.id) is False


def test_exact_payment_clears_balance(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    svc = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    svc.add_payment(order.id, "1950")
    assert svc.balance(order.id) == Decimal("0.00")
    assert svc.is_fully_paid(order.id) is True


def test_overpayment_gives_change(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    svc = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    svc.add_payment(order.id, "2000")
    assert svc.balance(order.id) == Decimal("0.00")
    assert svc.change(order.id) == Decimal("50.00")


def test_multiple_payments_accumulate(stores, menu_with_items):
    """Your original requirement: pay more than once if balance remains."""
    order = _make_order(stores, menu_with_items)          # 1950
    svc = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])

    svc.add_payment(order.id, "500")
    assert svc.balance(order.id) == Decimal("1450.00")

    svc.add_payment(order.id, "700")
    assert svc.balance(order.id) == Decimal("750.00")

    svc.add_payment(order.id, "800")          # overpays by 50
    assert svc.balance(order.id) == Decimal("0.00")
    assert svc.change(order.id) == Decimal("50.00")
    assert svc.total_paid(order.id) == Decimal("2000.00")


def test_payment_rejects_zero(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)
    svc = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    with pytest.raises(ValidationError):
        svc.add_payment(order.id, "0")


def test_payment_rejects_cancelled_order(stores, menu_with_items):
    svc_order = OrderService(order_repo=stores["orders"], menu_repo=stores["menu"])
    order = _make_order(stores, menu_with_items)
    svc_order.set_status(order.id, OrderStatus.CANCELLED)

    svc_pay = PaymentService(payment_repo=stores["payments"],
                             order_repo=stores["orders"])
    with pytest.raises(OrderNotPayableError):
        svc_pay.add_payment(order.id, "100")


# =====================================================================
# BillingService — receipt
# =====================================================================
def test_receipt_contains_everything(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    pay = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    pay.add_payment(order.id, "500")
    pay.add_payment(order.id, "1600")                     # overpays by 150

    billing = BillingService(
        order_repo=stores["orders"],
        invoice_repo=stores["invoices"],
        payment_service=pay,
    )
    receipt = billing.build_receipt(order.id)

    assert receipt["order_id"] == order.id
    assert len(receipt["items"]) == 2
    assert receipt["items"][0]["name"] == "Biryani"
    assert receipt["items"][0]["qty"] == 2
    assert receipt["items"][0]["subtotal"] == "900.00"
    assert receipt["total"] == "1950.00"
    assert receipt["total_paid"] == "2100.00"
    assert receipt["balance"] == "0.00"
    assert receipt["change"] == "150.00"
    assert receipt["is_fully_paid"] is True
    assert len(receipt["payments"]) == 2


def test_receipt_before_full_payment(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    pay = PaymentService(payment_repo=stores["payments"],
                         order_repo=stores["orders"])
    pay.add_payment(order.id, "500")

    billing = BillingService(order_repo=stores["orders"],
                             invoice_repo=stores["invoices"],
                             payment_service=pay)
    receipt = billing.build_receipt(order.id)
    assert receipt["balance"] == "1450.00"
    assert receipt["is_fully_paid"] is False


def test_generate_invoice_applies_tax(stores, menu_with_items):
    order = _make_order(stores, menu_with_items)          # 1950
    billing = BillingService(order_repo=stores["orders"],
                             invoice_repo=stores["invoices"])
    inv = billing.generate_invoice(order.id, "INV-001")

    assert inv.subtotal == Decimal("1950.00")
    assert inv.tax == Decimal("312.00")                   # 16% VAT
    assert inv.total == Decimal("2262.00")


# =====================================================================
# AuthService
# =====================================================================
def test_register_and_login(stores):
    svc = AuthService(user_repo=stores["users"])
    svc.register("alice", "a@x.com", "s3cret", role=UserRole.CASHIER)

    user = svc.login("alice", "s3cret")
    assert user.username == "alice"
    assert user.role == UserRole.CASHIER


def test_login_rejects_bad_password(stores):
    svc = AuthService(user_repo=stores["users"])
    svc.register("alice", "a@x.com", "s3cret")
    with pytest.raises(AuthenticationError):
        svc.login("alice", "wrong")


def test_password_hashing_roundtrip():
    h = AuthService.hash_password("hello123")
    assert AuthService.verify_password("hello123", h) is True
    assert AuthService.verify_password("wrong", h) is False
'''


# ===========================================================================
# BUILD
# ===========================================================================
def build() -> None:
    root = Path.cwd()

    if not (root / "app").exists():
        print(f"ERROR: no 'app' folder in {root}")
        print("       Run from C:\\Users\\user\\OneDrive\\Desktop\\scaffold.sh\\backend")
        return

    print(f"\nPhase 3 setup in: {root}\n")

    print("[1/3] Services (5 files)...")
    svc_dir = root / "app" / "services"
    write(svc_dir / "menu_service.py",     MENU_SERVICE_PY)
    write(svc_dir / "order_service.py",    ORDER_SERVICE_PY)
    write(svc_dir / "payment_service.py",  PAYMENT_SERVICE_PY)
    write(svc_dir / "billing_service.py",  BILLING_SERVICE_PY)
    write(svc_dir / "auth_service.py",     AUTH_SERVICE_PY)
    write(svc_dir / "__init__.py",         SERVICES_INIT_PY)

    print("\n[2/3] Tests...")
    write(root / "tests" / "test_services.py", TEST_SERVICES_PY)

    print("\n[3/3] Done.")
    print("\nNext steps:")
    print("  1) python -m pytest tests\\test_services.py -v")
    print("  2) Expect: 18 passed")
    print("  3) python -m pytest tests\\ -v   (full suite — expect 39 passed)\n")


if __name__ == "__main__":
    build()