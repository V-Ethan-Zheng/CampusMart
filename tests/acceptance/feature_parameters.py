"""Custom Gherkin parameter types for CampusMart acceptance tests."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from campusmart import DeliveryMethod, ProductCategory, ShopperRole

from .gherkin_runner import parameter_type


@parameter_type("aud", r"[0-9]+\.[0-9]+")
def parse_aud(amount: str) -> Decimal:
    return Decimal(amount)


@parameter_type(
    "shopperRole",
    r"a student and staff member|a staff member|a student|a customer",
)
def parse_shopper_role(label: str) -> ShopperRole:
    mapping = {
        "a student": ShopperRole.STUDENT,
        "a staff member": ShopperRole.STAFF,
        "a student and staff member": ShopperRole.STUDENT_STAFF,
        "a customer": ShopperRole.CUSTOMER,
    }
    if label not in mapping:
        raise ValueError(f"Unknown shopper role: {label}")
    return mapping[label]


@parameter_type("productCategory", r"a textbook|a stationery item|a snack")
def parse_product_category(label: str) -> ProductCategory:
    mapping = {
        "a textbook": ProductCategory.TEXTBOOK,
        "a stationery item": ProductCategory.STATIONERY,
        "a snack": ProductCategory.SNACK,
    }
    if label not in mapping:
        raise ValueError(f"Unknown product category: {label}")
    return mapping[label]


@parameter_type("deliveryMethod", r"standard shipping|campus pickup")
def parse_delivery_method(label: str) -> DeliveryMethod:
    mapping = {
        "standard shipping": DeliveryMethod.STANDARD_SHIPPING,
        "campus pickup": DeliveryMethod.CAMPUS_PICKUP,
    }
    if label not in mapping:
        raise ValueError(f"Unknown delivery method: {label}")
    return mapping[label]


@parameter_type("isoDate", r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
def parse_iso_date(value: str) -> date:
    return date.fromisoformat(value)
