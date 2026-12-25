"""Step definitions for US153 Loyalty points expiry."""

from __future__ import annotations

from datetime import date

from campusmart import LoyaltyBalance

from . import feature_parameters  # noqa: F401
from .gherkin_runner import ScenarioContext, given, then, when


def _set_account(ctx: ScenarioContext, alumni: bool, balance: int, last_used: date) -> None:
    ctx.alumni = alumni
    ctx.points = balance
    ctx.last_activity = last_used


@given("a non-alumni member has {int} points and last used the account on {isoDate}")
def set_non_alumni_account(ctx: ScenarioContext, balance: int, last_used: date) -> None:
    _set_account(ctx, False, balance, last_used)


@given("an alumni member has {int} points and last used the account on {isoDate}")
def set_alumni_account(ctx: ScenarioContext, balance: int, last_used: date) -> None:
    _set_account(ctx, True, balance, last_used)


@when("the member checks the balance on {isoDate}")
def check_balance(ctx: ScenarioContext, check_date: date) -> None:
    ctx.available_points = LoyaltyBalance.available_points(
        ctx.points, ctx.alumni, ctx.last_activity, check_date
    )


@then("the member has {int} available points")
def assert_available_points(ctx: ScenarioContext, expected: int) -> None:
    assert ctx.available_points == expected, (
        f"Expected {expected} points, got {ctx.available_points}"
    )
