"""Input validation helpers."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when CLI input fails validation."""


def normalize_symbol(symbol: str) -> str:
    if not symbol:
        raise ValidationError("symbol is required")
    normalized = symbol.strip().upper()
    if not normalized.isalnum():
        raise ValidationError("symbol must be alphanumeric, e.g., BTCUSDT")
    return normalized


def validate_side(side: str) -> str:
    candidate = side.strip().upper()
    if candidate not in VALID_SIDES:
        raise ValidationError(f"side must be one of {sorted(VALID_SIDES)}")
    return candidate


def validate_order_type(order_type: str) -> str:
    candidate = order_type.strip().upper()
    if candidate not in VALID_ORDER_TYPES:
        raise ValidationError(f"order_type must be one of {sorted(VALID_ORDER_TYPES)}")
    return candidate


def validate_positive_decimal(value: str, field_name: str) -> str:
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, TypeError) as exc:
        raise ValidationError(f"{field_name} must be a valid decimal value") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be > 0")

    return format(parsed.normalize(), "f")
