"""Loyalty points expiry rules (FR-5.3 / US153)."""

from __future__ import annotations

import calendar
from datetime import date, datetime


def _require_date(value: date, name: str) -> date:
    """Validate that a date input is a datetime.date (and not a datetime subclass)."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise TypeError(f"{name} must be a datetime.date, got {type(value).__name__}")
    return value


def _add_months(base_date: date, months: int) -> date:
    """Add calendar months to a date, clamping day to the target month's last day.

    Uses calendar-month clamping semantics (e.g., 2024-02-29 + 12 months -> 2025-02-28).
    """
    total_months = (base_date.year * 12 + (base_date.month - 1)) + months
    year, month_zero_based = divmod(total_months, 12)
    month = month_zero_based + 1
    day = min(base_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


class LoyaltyBalance:
    """Implements FR-5.3: points expire after 12 calendar months of inactivity; alumni are exempt."""

    INACTIVITY_MONTHS = 12

    @classmethod
    def available_points(
        cls,
        points: int,
        alumni: bool,
        last_activity: date,
        balance_date: date,
    ) -> int:
        """Return available loyalty points on ``balance_date``."""
        if isinstance(points, bool) or not isinstance(points, int):
            raise TypeError(f"points must be an int, got {type(points).__name__}")
        if points < 0:
            raise ValueError("points must be non-negative")
        if not isinstance(alumni, bool):
            raise TypeError(f"alumni must be a bool, got {type(alumni).__name__}")
        _require_date(last_activity, "last_activity")
        _require_date(balance_date, "balance_date")
        if balance_date < last_activity:
            raise ValueError("balance_date cannot be earlier than last_activity")

        expiry_date = _add_months(last_activity, cls.INACTIVITY_MONTHS)
        return points if (alumni or balance_date < expiry_date) else 0
