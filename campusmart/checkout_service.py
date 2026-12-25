"""End-to-end checkout orchestration service combining all CampusMart domain rules."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .checkout_payments import CheckoutPayments, PaymentMethod
from .checkout_pricing import (
    CheckoutPricing,
    DeliveryMethod,
    ProductCategory,
    _require_non_negative_decimal,
)
from .loyalty_balance import LoyaltyBalance, _require_date
from .shopper_role import ShopperRole


@dataclass(frozen=True)
class CartItem:
    """Single shopping cart line item."""

    name: str
    unit_price: Decimal
    quantity: int
    category: ProductCategory

    def __post_init__(self) -> None:
        if not isinstance(self.name, str):
            raise TypeError(f"name must be a str, got {type(self.name).__name__}")
        if not self.name.strip():
            raise ValueError("name must not be empty")
        _require_non_negative_decimal(self.unit_price, "unit_price")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int):
            raise TypeError(
                f"quantity must be an int, got {type(self.quantity).__name__}"
            )
        if self.quantity < 1:
            raise ValueError("quantity must be at least 1")
        if not isinstance(self.category, ProductCategory):
            raise TypeError(
                f"category must be a ProductCategory, got {type(self.category).__name__}"
            )


@dataclass(frozen=True)
class OrderSummary:
    """Aggregated checkout calculation summary across pricing, shipping, payments, and loyalty."""

    merchandise_subtotal: Decimal
    delivery_fee: Decimal
    total_due: Decimal
    available_payment_methods: tuple[PaymentMethod, ...]
    usable_loyalty_points: int


class CheckoutService:
    """Coordinates pricing, delivery, rounding, payment eligibility, and loyalty expiry."""

    DEFAULT_STANDARD_SHIPPING_FEE = Decimal("5.00")

    @classmethod
    def calculate_order(
        cls,
        items: Sequence[CartItem],
        role: ShopperRole,
        delivery_method: DeliveryMethod,
        *,
        standard_fee: Decimal = DEFAULT_STANDARD_SHIPPING_FEE,
        loyalty_points: int = 0,
        alumni: bool = False,
        last_activity: date | None = None,
        balance_date: date | None = None,
    ) -> OrderSummary:
        """Compute an end-to-end ``OrderSummary`` for a non-empty cart."""
        if not isinstance(items, Sequence) or isinstance(items, (str, bytes)):
            raise TypeError("items must be a sequence of CartItem")
        if not items:
            raise ValueError("items must not be empty")
        for item in items:
            if not isinstance(item, CartItem):
                raise TypeError(
                    f"each item must be a CartItem, got {type(item).__name__}"
                )

        if not isinstance(role, ShopperRole):
            raise TypeError(f"role must be a ShopperRole, got {type(role).__name__}")
        if not isinstance(delivery_method, DeliveryMethod):
            raise TypeError(
                f"delivery_method must be a DeliveryMethod, got {type(delivery_method).__name__}"
            )
        _require_non_negative_decimal(standard_fee, "standard_fee")

        if isinstance(loyalty_points, bool) or not isinstance(loyalty_points, int):
            raise TypeError(
                f"loyalty_points must be an int, got {type(loyalty_points).__name__}"
            )
        if loyalty_points < 0:
            raise ValueError("loyalty_points must be non-negative")
        if not isinstance(alumni, bool):
            raise TypeError(f"alumni must be a bool, got {type(alumni).__name__}")
        if last_activity is not None:
            _require_date(last_activity, "last_activity")
        if balance_date is not None:
            _require_date(balance_date, "balance_date")

        merchandise_subtotal = Decimal("0.00")
        for item in items:
            discounted_unit = CheckoutPricing.apply_role_discount(
                item.unit_price, item.category, role
            )
            merchandise_subtotal += discounted_unit * item.quantity

        delivery_fee = CheckoutPricing.delivery_charge(
            merchandise_subtotal, delivery_method, standard_fee
        )
        total_due = CheckoutPricing.round_checkout_total(
            merchandise_subtotal + delivery_fee
        )
        available_payment_methods = tuple(
            CheckoutPayments.available_methods(total_due, role)
        )

        effective_balance_date = (
            balance_date if balance_date is not None else date.today()
        )
        effective_last_activity = (
            last_activity if last_activity is not None else effective_balance_date
        )
        if (
            loyalty_points > 0
            or last_activity is not None
            or balance_date is not None
        ):
            usable_loyalty_points = LoyaltyBalance.available_points(
                loyalty_points,
                alumni,
                effective_last_activity,
                effective_balance_date,
            )
        else:
            usable_loyalty_points = 0

        return OrderSummary(
            merchandise_subtotal=merchandise_subtotal,
            delivery_fee=delivery_fee,
            total_due=total_due,
            available_payment_methods=available_payment_methods,
            usable_loyalty_points=usable_loyalty_points,
        )
