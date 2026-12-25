"""Checkout payment option availability rules (FR-6.1 / US161)."""

from __future__ import annotations

from decimal import Decimal
from enum import Enum

from .checkout_pricing import _require_non_negative_decimal
from .shopper_role import ShopperRole


class PaymentMethod(Enum):
    """Payment methods offered at CampusMart checkout."""

    CARD = "Card"
    PAYPAL = "PayPal"
    PAY_LATER = "Pay Later"

    @property
    def label(self) -> str:
        """Human-readable display name used in UI and acceptance criteria."""
        return self.value


class CheckoutPayments:
    """Implements FR-6.1: Card and PayPal always available; Pay Later up to AUD 300 or uncapped for staff."""

    PAY_LATER_LIMIT = Decimal("300.00")
    Method = PaymentMethod

    @classmethod
    def available_methods(
        cls,
        amount_due: Decimal,
        role: ShopperRole,
    ) -> list[PaymentMethod]:
        """Return the list of available payment methods for the given amount and shopper role."""
        _require_non_negative_decimal(amount_due, "amount_due")
        if not isinstance(role, ShopperRole):
            raise TypeError(f"role must be a ShopperRole, got {type(role).__name__}")

        if role.has_staff_role() or amount_due <= cls.PAY_LATER_LIMIT:
            return [PaymentMethod.CARD, PaymentMethod.PAYPAL, PaymentMethod.PAY_LATER]
        return [PaymentMethod.CARD, PaymentMethod.PAYPAL]
