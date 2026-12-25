"""Interactive CLI demo entry point for ``python -m campusmart``."""

from __future__ import annotations

import argparse
from datetime import date, timedelta
from decimal import Decimal
import json
import sys

from .checkout_pricing import DeliveryMethod, ProductCategory
from .checkout_service import CartItem, CheckoutService
from .shopper_role import ShopperRole


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m campusmart",
        description="CampusMart end-to-end checkout calculator demo.",
    )
    parser.add_argument(
        "--role",
        choices=[role.value for role in ShopperRole],
        default=ShopperRole.STUDENT.value,
        help="Shopper role (default: student).",
    )
    parser.add_argument(
        "--delivery",
        choices=[method.value for method in DeliveryMethod],
        default=DeliveryMethod.STANDARD_SHIPPING.value,
        help="Delivery method (default: standard_shipping).",
    )
    parser.add_argument(
        "--points",
        type=int,
        default=120,
        help="Loyalty points balance (default: 120).",
    )
    parser.add_argument(
        "--alumni",
        action="store_true",
        help="Mark shopper as an alumni member (exempt from loyalty expiry).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output the order summary as JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.points < 0:
        parser.error("--points must be a non-negative integer")

    role = ShopperRole(args.role)
    delivery = DeliveryMethod(args.delivery)
    sample_cart = [
        CartItem(
            name="Software Engineering Textbook",
            unit_price=Decimal("49.99"),
            quantity=1,
            category=ProductCategory.TEXTBOOK,
        ),
        CartItem(
            name="Grid Notebook Pack",
            unit_price=Decimal("4.50"),
            quantity=2,
            category=ProductCategory.STATIONERY,
        ),
        CartItem(
            name="Roasted Almond Snack",
            unit_price=Decimal("3.25"),
            quantity=1,
            category=ProductCategory.SNACK,
        ),
    ]
    today = date.today()
    last_activity = today - timedelta(days=90)

    summary = CheckoutService.calculate_order(
        items=sample_cart,
        role=role,
        delivery_method=delivery,
        loyalty_points=args.points,
        alumni=args.alumni,
        last_activity=last_activity,
        balance_date=today,
    )

    if args.json:
        payload = {
            "role": role.value,
            "delivery_method": delivery.value,
            "items": [
                {
                    "name": item.name,
                    "category": item.category.value,
                    "unit_price": str(item.unit_price),
                    "quantity": item.quantity,
                }
                for item in sample_cart
            ],
            "merchandise_subtotal": str(summary.merchandise_subtotal),
            "delivery_fee": str(summary.delivery_fee),
            "total_due": str(summary.total_due),
            "available_payment_methods": [
                method.label for method in summary.available_payment_methods
            ],
            "usable_loyalty_points": summary.usable_loyalty_points,
        }
        print(json.dumps(payload, indent=2))
        return 0

    print("CampusMart Checkout Summary")
    print("=" * 32)
    print(f"Role             : {role.value}")
    print(f"Delivery Method  : {delivery.value}")
    print("Cart Items       :")
    for item in sample_cart:
        print(
            f"  - {item.name} ({item.category.value}) x{item.quantity} @ AUD {item.unit_price}"
        )
    print(f"Subtotal (exact) : AUD {summary.merchandise_subtotal}")
    print(f"Delivery Fee     : AUD {summary.delivery_fee}")
    print(f"Total Due        : AUD {summary.total_due}")
    print(
        "Payment Methods  : "
        + ", ".join(method.label for method in summary.available_payment_methods)
    )
    print(
        f"Loyalty Points   : {summary.usable_loyalty_points} "
        f"({'alumni exempt' if args.alumni else 'active within 12 months'})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
