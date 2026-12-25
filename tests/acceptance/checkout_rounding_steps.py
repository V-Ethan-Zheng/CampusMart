"""Step definitions for US133 Checkout rounding."""

from __future__ import annotations

from decimal import Decimal

from campusmart import CheckoutPricing

from . import feature_parameters  # noqa: F401
from .gherkin_runner import ScenarioContext, given, then, when


@given("the unrounded checkout total is AUD {aud}")
def set_unrounded_total(ctx: ScenarioContext, amount: Decimal) -> None:
    ctx.unrounded_total = amount


@given("a bundle unit price of AUD {aud}")
def set_bundle_unit_price(ctx: ScenarioContext, amount: Decimal) -> None:
    ctx.bundle_unit_price = amount


@when("the amount due is displayed")
def display_amount_due(ctx: ScenarioContext) -> None:
    ctx.displayed_amount = CheckoutPricing.round_checkout_total(ctx.unrounded_total)


@when("the bundle unit price is displayed")
def display_bundle_unit_price(ctx: ScenarioContext) -> None:
    ctx.displayed_amount = CheckoutPricing.bundle_display_price(ctx.bundle_unit_price)


@then("the amount due is AUD {aud}")
def assert_amount_due(ctx: ScenarioContext, expected: Decimal) -> None:
    assert str(ctx.displayed_amount) == str(expected), (
        f"Expected AUD {expected}, got AUD {ctx.displayed_amount}"
    )


@then("the displayed bundle unit price is AUD {aud}")
def assert_displayed_bundle_unit_price(ctx: ScenarioContext, expected: Decimal) -> None:
    assert str(ctx.displayed_amount) == str(expected), (
        f"Expected AUD {expected}, got AUD {ctx.displayed_amount}"
    )
