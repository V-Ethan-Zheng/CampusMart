"""Step definitions for US141 Textbook discounts."""

from __future__ import annotations

from decimal import Decimal

from campusmart import CheckoutPricing, ProductCategory, ShopperRole

from . import feature_parameters  # noqa: F401
from .gherkin_runner import ScenarioContext, given, then, when


@given("{shopperRole} shopping for {productCategory} priced at AUD {aud}")
def select_item(
    ctx: ScenarioContext,
    role: ShopperRole,
    category: ProductCategory,
    price: Decimal,
) -> None:
    ctx.shopper_role = role
    ctx.product_category = category
    ctx.original_price = price


@when("the shopper's role discount is applied")
def apply_role_discount(ctx: ScenarioContext) -> None:
    ctx.discounted_price = CheckoutPricing.apply_role_discount(
        ctx.original_price, ctx.product_category, ctx.shopper_role
    )


@then("the item costs AUD {aud}")
def assert_discounted_price(ctx: ScenarioContext, expected: Decimal) -> None:
    assert ctx.discounted_price == expected, (
        f"Expected AUD {expected}, got AUD {ctx.discounted_price}"
    )
