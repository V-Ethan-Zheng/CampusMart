"""Unit tests for CheckoutPayments."""

from decimal import Decimal
import unittest

from campusmart import CheckoutPayments, PaymentMethod, ShopperRole


class TestCheckoutPayments(unittest.TestCase):
    def test_customer_below_the_limit_can_use_pay_later(self) -> None:
        self.assertEqual(
            CheckoutPayments.available_methods(Decimal("299.99"), ShopperRole.CUSTOMER),
            [PaymentMethod.CARD, PaymentMethod.PAYPAL, PaymentMethod.PAY_LATER],
        )

    def test_staff_exception_applies_for_large_amounts(self) -> None:
        self.assertEqual(
            CheckoutPayments.available_methods(Decimal("100000.00"), ShopperRole.STAFF),
            [PaymentMethod.CARD, PaymentMethod.PAYPAL, PaymentMethod.PAY_LATER],
        )

    def test_rejects_invalid_amount_due_values_and_types(self) -> None:
        for bad_value in (Decimal("-1.00"), Decimal("NaN"), Decimal("Infinity")):
            with self.subTest(bad_value=bad_value):
                with self.assertRaises(ValueError):
                    CheckoutPayments.available_methods(bad_value, ShopperRole.CUSTOMER)

        for bad_type in (300.0, 300, False, "300.00", None):
            with self.subTest(bad_type=bad_type):
                with self.assertRaises(TypeError):
                    CheckoutPayments.available_methods(
                        bad_type, ShopperRole.CUSTOMER  # type: ignore[arg-type]
                    )

    def test_rejects_invalid_shopper_role_type(self) -> None:
        with self.assertRaises(TypeError):
            CheckoutPayments.available_methods(
                Decimal("50.00"), "staff"  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main()
