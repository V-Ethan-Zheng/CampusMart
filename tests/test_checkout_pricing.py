"""Unit tests for CheckoutPricing."""

from decimal import Decimal
import unittest

from campusmart import CheckoutPricing, DeliveryMethod, ProductCategory, ShopperRole


class TestCheckoutPricing(unittest.TestCase):
    def test_checkout_total_always_has_two_decimal_places(self) -> None:
        result = CheckoutPricing.round_checkout_total(Decimal("20"))
        self.assertEqual(str(result), "20.00")
        self.assertEqual(result, Decimal("20.00"))

    def test_bundle_precision_can_be_used_before_the_final_total_is_rounded(self) -> None:
        unit_price = Decimal("2.125")
        self.assertEqual(CheckoutPricing.bundle_display_price(unit_price), Decimal("2.125"))
        self.assertEqual(
            CheckoutPricing.round_checkout_total(unit_price * Decimal(3)),
            Decimal("6.38"),
        )

    def test_textbook_discount_preserves_precision_for_the_order_total(self) -> None:
        discounted_price = CheckoutPricing.apply_role_discount(
            Decimal("9.99"), ProductCategory.TEXTBOOK, ShopperRole.STAFF
        )
        self.assertEqual(discounted_price, Decimal("8.7912"))

    def test_customer_without_an_eligible_role_receives_no_textbook_discount(self) -> None:
        price = Decimal("23.95")
        self.assertEqual(
            CheckoutPricing.apply_role_discount(
                price, ProductCategory.TEXTBOOK, ShopperRole.CUSTOMER
            ),
            price,
        )

    def test_delivery_below_the_threshold_uses_the_configured_fee(self) -> None:
        configured_fee = Decimal("7.25")
        self.assertEqual(
            CheckoutPricing.delivery_charge(
                Decimal("22.00"), DeliveryMethod.STANDARD_SHIPPING, configured_fee
            ),
            configured_fee,
        )

    def test_standard_shipping_remains_free_above_the_threshold(self) -> None:
        self.assertEqual(
            CheckoutPricing.delivery_charge(
                Decimal("50.01"), DeliveryMethod.STANDARD_SHIPPING, Decimal("5.00")
            ),
            Decimal("0.00"),
        )

    def test_rejects_negative_and_non_finite_decimals(self) -> None:
        for bad_value in (Decimal("-0.01"), Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.subTest(bad_value=bad_value):
                with self.assertRaises(ValueError):
                    CheckoutPricing.round_checkout_total(bad_value)
                with self.assertRaises(ValueError):
                    CheckoutPricing.bundle_display_price(bad_value)
                with self.assertRaises(ValueError):
                    CheckoutPricing.apply_role_discount(
                        bad_value, ProductCategory.TEXTBOOK, ShopperRole.STUDENT
                    )
                with self.assertRaises(ValueError):
                    CheckoutPricing.delivery_charge(
                        bad_value, DeliveryMethod.STANDARD_SHIPPING, Decimal("5.00")
                    )
        with self.assertRaises(ValueError):
            CheckoutPricing.delivery_charge(
                Decimal("20.00"), DeliveryMethod.STANDARD_SHIPPING, Decimal("-5.00")
            )

    def test_rejects_non_decimal_monetary_inputs(self) -> None:
        for bad_type in (24.995, 20, True, "20.00", None):
            with self.subTest(bad_type=bad_type):
                with self.assertRaises(TypeError):
                    CheckoutPricing.round_checkout_total(bad_type)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    CheckoutPricing.bundle_display_price(bad_type)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    CheckoutPricing.apply_role_discount(
                        bad_type, ProductCategory.TEXTBOOK, ShopperRole.STUDENT  # type: ignore[arg-type]
                    )
                with self.assertRaises(TypeError):
                    CheckoutPricing.delivery_charge(
                        bad_type, DeliveryMethod.STANDARD_SHIPPING, Decimal("5.00")  # type: ignore[arg-type]
                    )
        with self.assertRaises(TypeError):
            CheckoutPricing.delivery_charge(
                Decimal("20.00"), DeliveryMethod.STANDARD_SHIPPING, 5.0  # type: ignore[arg-type]
            )

    def test_rejects_invalid_enum_types(self) -> None:
        with self.assertRaises(TypeError):
            CheckoutPricing.apply_role_discount(
                Decimal("10.00"), "textbook", ShopperRole.STUDENT  # type: ignore[arg-type]
            )
        with self.assertRaises(TypeError):
            CheckoutPricing.apply_role_discount(
                Decimal("10.00"), ProductCategory.TEXTBOOK, "student"  # type: ignore[arg-type]
            )
        with self.assertRaises(TypeError):
            CheckoutPricing.delivery_charge(
                Decimal("10.00"), "standard_shipping", Decimal("5.00")  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main()
