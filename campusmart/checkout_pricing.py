"""Checkout pricing, rounding, role discounts, and delivery charge rules."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from enum import Enum

from .shopper_role import ShopperRole


def _require_non_negative_decimal(value: Decimal, name: str) -> Decimal:
    """Validate that a monetary input is a finite, non-negative Decimal."""
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal, got {type(value).__name__}")
    if not value.is_finite():
        raise ValueError(f"{name} must be a finite Decimal")
    if value < Decimal("0"):
        raise ValueError(f"{name} must be non-negative")
    return value


class ProductCategory(Enum):
    """Supported CampusMart product categories."""

    TEXTBOOK = "textbook"
    STATIONERY = "stationery"
    SNACK = "snack"


class DeliveryMethod(Enum):
    """Supported CampusMart delivery methods."""

    STANDARD_SHIPPING = "standard_shipping"
    CAMPUS_PICKUP = "campus_pickup"


class CheckoutPricing:
    """Implements FR-3.3 (rounding), FR-4.1 (textbook discounts), and FR-4.3 (delivery charges)."""

    STUDENT_TEXTBOOK_DISCOUNT = Decimal("0.10")
    STAFF_TEXTBOOK_DISCOUNT = Decimal("0.12")
    FREE_SHIPPING_THRESHOLD = Decimal("50.00")
    FREE_DELIVERY = Decimal("0.00")

    @staticmethod
    def round_checkout_total(total: Decimal) -> Decimal:
        """Round the final checkout total to 2 decimal places using half-up rounding (FR-3.3)."""
        _require_non_negative_decimal(total, "total")
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @staticmethod
    def bundle_display_price(unit_price: Decimal) -> Decimal:
        """Format a bundle unit price to 3 decimal places using half-up rounding (FR-3.3)."""
        _require_non_negative_decimal(unit_price, "unit_price")
        return unit_price.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

    @classmethod
    def apply_role_discount(
        cls,
        original_price: Decimal,
        category: ProductCategory,
        role: ShopperRole,
    ) -> Decimal:
        """Apply student (10%) or staff/dual-role (12%) discount to textbooks only (FR-4.1).

        Precision is preserved without intermediate rounding so the final checkout total
        rounds once at the end.
        """
        _require_non_negative_decimal(original_price, "original_price")
        if not isinstance(category, ProductCategory):
            raise TypeError(
                f"category must be a ProductCategory, got {type(category).__name__}"
            )
        if not isinstance(role, ShopperRole):
            raise TypeError(f"role must be a ShopperRole, got {type(role).__name__}")

        if category != ProductCategory.TEXTBOOK:
            return original_price

        if role == ShopperRole.STUDENT:
            rate = cls.STUDENT_TEXTBOOK_DISCOUNT
        elif role in (ShopperRole.STAFF, ShopperRole.STUDENT_STAFF):
            rate = cls.STAFF_TEXTBOOK_DISCOUNT
        else:
            rate = Decimal("0")

        return original_price - (original_price * rate)

    @classmethod
    def delivery_charge(
        cls,
        post_discount_merchandise_total: Decimal,
        method: DeliveryMethod,
        standard_fee: Decimal,
    ) -> Decimal:
        """Calculate delivery charge based on method and post-discount merchandise total (FR-4.3)."""
        _require_non_negative_decimal(
            post_discount_merchandise_total, "post_discount_merchandise_total"
        )
        if not isinstance(method, DeliveryMethod):
            raise TypeError(
                f"method must be a DeliveryMethod, got {type(method).__name__}"
            )
        _require_non_negative_decimal(standard_fee, "standard_fee")

        if (
            method == DeliveryMethod.CAMPUS_PICKUP
            or post_discount_merchandise_total >= cls.FREE_SHIPPING_THRESHOLD
        ):
            return cls.FREE_DELIVERY
        return standard_fee
