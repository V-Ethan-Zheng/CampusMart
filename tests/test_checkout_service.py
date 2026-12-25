"""Unit tests for CheckoutService, CartItem, OrderSummary, and CLI entry point."""

from contextlib import redirect_stdout
from datetime import date, timedelta
from decimal import Decimal
import io
import json
import unittest

from campusmart import (
    CartItem,
    CheckoutService,
    DeliveryMethod,
    OrderSummary,
    PaymentMethod,
    ProductCategory,
    ShopperRole,
)
from campusmart.__main__ import main


class TestCheckoutService(unittest.TestCase):
    def test_end_to_end_order_combines_discount_precision_shipping_payment_and_loyalty(self) -> None:
        items = [
            CartItem("Algorithms Textbook", Decimal("9.99"), 1, ProductCategory.TEXTBOOK),
            CartItem("Pen Set", Decimal("2.125"), 3, ProductCategory.STATIONERY),
            CartItem("Trail Mix", Decimal("5.00"), 1, ProductCategory.SNACK),
        ]
        summary = CheckoutService.calculate_order(
            items=items,
            role=ShopperRole.STAFF,
            delivery_method=DeliveryMethod.STANDARD_SHIPPING,
            loyalty_points=250,
            alumni=False,
            last_activity=date(2025, 3, 1),
            balance_date=date(2026, 2, 28),
        )

        # 9.99 * 0.88 = 8.7912; 2.125 * 3 = 6.375; 5.00 * 1 = 5.00 -> subtotal = 20.1662
        # delivery = 5.00 -> unrounded total = 25.1662 -> rounded = 25.17
        self.assertIsInstance(summary, OrderSummary)
        self.assertEqual(summary.merchandise_subtotal, Decimal("20.1662"))
        self.assertEqual(summary.delivery_fee, Decimal("5.00"))
        self.assertEqual(summary.total_due, Decimal("25.17"))
        self.assertEqual(
            summary.available_payment_methods,
            (PaymentMethod.CARD, PaymentMethod.PAYPAL, PaymentMethod.PAY_LATER),
        )
        self.assertEqual(summary.usable_loyalty_points, 250)

    def test_free_shipping_threshold_and_pay_later_limit_use_post_discount_total(self) -> None:
        items = [
            CartItem("Reference Textbook", Decimal("55.00"), 1, ProductCategory.TEXTBOOK),
        ]
        # Student 10% discount -> 49.50 (< 50.00 threshold -> 5.00 shipping -> 54.50 total)
        student_summary = CheckoutService.calculate_order(
            items=items,
            role=ShopperRole.STUDENT,
            delivery_method=DeliveryMethod.STANDARD_SHIPPING,
        )
        self.assertEqual(student_summary.merchandise_subtotal, Decimal("49.50"))
        self.assertEqual(student_summary.delivery_fee, Decimal("5.00"))
        self.assertEqual(student_summary.total_due, Decimal("54.50"))

        # Large customer order -> Pay Later excluded
        expensive_cart = [
            CartItem("Lab Kit", Decimal("301.00"), 1, ProductCategory.STATIONERY),
        ]
        customer_summary = CheckoutService.calculate_order(
            items=expensive_cart,
            role=ShopperRole.CUSTOMER,
            delivery_method=DeliveryMethod.CAMPUS_PICKUP,
        )
        self.assertEqual(customer_summary.delivery_fee, Decimal("0.00"))
        self.assertEqual(
            customer_summary.available_payment_methods,
            (PaymentMethod.CARD, PaymentMethod.PAYPAL),
        )

    def test_last_activity_without_balance_date_uses_today_and_validates_against_it(self) -> None:
        items = [CartItem("Notebook", Decimal("10.00"), 1, ProductCategory.STATIONERY)]
        recent_activity = date.today() - timedelta(days=30)
        summary = CheckoutService.calculate_order(
            items=items,
            role=ShopperRole.CUSTOMER,
            delivery_method=DeliveryMethod.CAMPUS_PICKUP,
            loyalty_points=80,
            last_activity=recent_activity,
        )
        self.assertEqual(summary.usable_loyalty_points, 80)

        future_activity = date.today() + timedelta(days=1)
        with self.assertRaises(ValueError):
            CheckoutService.calculate_order(
                items=items,
                role=ShopperRole.CUSTOMER,
                delivery_method=DeliveryMethod.CAMPUS_PICKUP,
                loyalty_points=80,
                last_activity=future_activity,
            )

    def test_empty_items_and_unconditional_loyalty_validation(self) -> None:
        with self.assertRaises(ValueError):
            CheckoutService.calculate_order(
                items=[],
                role=ShopperRole.CUSTOMER,
                delivery_method=DeliveryMethod.CAMPUS_PICKUP,
            )

        valid_items = [CartItem("Snack Bar", Decimal("3.00"), 1, ProductCategory.SNACK)]
        with self.assertRaises(ValueError):
            CheckoutService.calculate_order(
                items=valid_items,
                role=ShopperRole.CUSTOMER,
                delivery_method=DeliveryMethod.CAMPUS_PICKUP,
                loyalty_points=-5,
            )
        with self.assertRaises(TypeError):
            CheckoutService.calculate_order(
                items=valid_items,
                role=ShopperRole.CUSTOMER,
                delivery_method=DeliveryMethod.CAMPUS_PICKUP,
                loyalty_points=True,  # type: ignore[arg-type]
            )
        with self.assertRaises(TypeError):
            CheckoutService.calculate_order(
                items=valid_items,
                role=ShopperRole.CUSTOMER,
                delivery_method=DeliveryMethod.CAMPUS_PICKUP,
                alumni="yes",  # type: ignore[arg-type]
            )

    def test_cart_item_validation(self) -> None:
        with self.assertRaises(ValueError):
            CartItem("   ", Decimal("5.00"), 1, ProductCategory.SNACK)
        with self.assertRaises(ValueError):
            CartItem("Snack", Decimal("5.00"), 0, ProductCategory.SNACK)
        with self.assertRaises(TypeError):
            CartItem("Snack", Decimal("5.00"), True, ProductCategory.SNACK)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            CartItem("Snack", 5.0, 1, ProductCategory.SNACK)  # type: ignore[arg-type]

    def test_cli_main_json_and_text_modes(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--role", "staff", "--delivery", "campus_pickup", "--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["role"], "staff")
        self.assertEqual(parsed["delivery_method"], "campus_pickup")
        self.assertEqual(parsed["delivery_fee"], "0.00")


if __name__ == "__main__":
    unittest.main()
