"""Step definitions for US161 Payment options."""

from __future__ import annotations

from decimal import Decimal

from campusmart import CheckoutPayments, ShopperRole

from . import feature_parameters  # noqa: F401
from .gherkin_runner import ScenarioContext, given, then, when


@given("{shopperRole} at checkout with an amount due of AUD {aud}")
def visit_checkout(ctx: ScenarioContext, role: ShopperRole, amount: Decimal) -> None:
    ctx.shopper_role = role
    ctx.amount_due = amount


@when("the shopper views the payment options")
def view_payment_options(ctx: ScenarioContext) -> None:
    ctx.payment_options = CheckoutPayments.available_methods(
        ctx.amount_due, ctx.shopper_role
    )


@then(r"^the available payment options are (.+)$")
def assert_payment_options(ctx: ScenarioContext, options: str) -> None:
    expected = set(options.replace(" and ", ", ").split(", "))
    actual = {method.label for method in ctx.payment_options}
    assert actual == expected, f"Expected payment options {expected}, got {actual}"
