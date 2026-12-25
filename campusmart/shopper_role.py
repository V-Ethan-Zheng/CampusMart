"""Shopper roles supported by CampusMart."""

from __future__ import annotations

from enum import Enum


class ShopperRole(Enum):
    """Represents the CampusMart shopper role used for discounts and payment rules."""

    CUSTOMER = "customer"
    STUDENT = "student"
    STAFF = "staff"
    STUDENT_STAFF = "student_staff"

    def has_staff_role(self) -> bool:
        """Return True if the shopper holds a staff role (including dual-role)."""
        return self in (ShopperRole.STAFF, ShopperRole.STUDENT_STAFF)
