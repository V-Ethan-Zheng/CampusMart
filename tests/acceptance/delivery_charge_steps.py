"""Step definitions for US143 Delivery charges."""

from __future__ import annotations

from decimal import Decimal

from campusmart import CheckoutPricing, DeliveryMethod

from . import feature_parameters  # noqa: F401
from .gherkin_runner import ScenarioContext, given, then, when


@given("a post-discount merchandise total of AUD {aud} before delivery")
def set_merchandise_total(ctx: ScenarioContext, total: Decimal) -> None:
    ctx.merchandise_total = total


@given("the standard shipping fee is AUD {aud}")
def set_standard_fee(ctx: ScenarioContext, fee: Decimal) -> None:
    ctx.standard_fee = fee


@when("the shopper chooses {deliveryMethod}")
def select_delivery_method(ctx: ScenarioContext, method: DeliveryMethod) -> None:
    ctx.delivery_charge = CheckoutPricing.delivery_charge(
        ctx.merchandise_total, method, ctx.standard_fee
    )


@then("the delivery charge is AUD {aud}")
def assert_delivery_charge(ctx: ScenarioContext, expected: Decimal) -> None:
    assert ctx.delivery_charge == expected, (
        f"Expected AUD {expected}, got AUD {ctx.delivery_charge}"
    )
