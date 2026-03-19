"""Order placement domain logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .validators import ValidationError, validate_order_type, validate_positive_decimal, validate_side


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None

    def to_api_params(self) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
            "newOrderRespType": "RESULT",
        }
        if self.order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = self.price
        return params


def build_order_request(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> OrderRequest:
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_qty = validate_positive_decimal(quantity, "quantity")

    validated_price = None
    if validated_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        validated_price = validate_positive_decimal(price, "price")

    return OrderRequest(
        symbol=symbol,
        side=validated_side,
        order_type=validated_type,
        quantity=validated_qty,
        price=validated_price,
    )
