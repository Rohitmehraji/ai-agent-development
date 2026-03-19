"""CLI entry point for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

from bot.client import BinanceAPIError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import build_order_request
from bot.validators import ValidationError, normalize_symbol

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simplified Binance Futures Testnet trading bot")
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--order-type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Price (required for LIMIT)")
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key (or set BINANCE_API_KEY)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret (or set BINANCE_API_SECRET)",
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Binance Futures base URL")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path to log file")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print payload without sending to Binance",
    )
    return parser.parse_args()


def print_summary(order_payload: dict[str, Any]) -> None:
    print("\n=== Order Request Summary ===")
    print(json.dumps(order_payload, indent=2))


def print_response(response: dict[str, Any]) -> None:
    print("\n=== Order Response Details ===")
    print(f"orderId: {response.get('orderId')}")
    print(f"status: {response.get('status')}")
    print(f"executedQty: {response.get('executedQty')}")

    avg_price = response.get("avgPrice") or response.get("price")
    if avg_price is not None:
        print(f"avgPrice: {avg_price}")

    print(json.dumps(response, indent=2))


def main() -> int:
    args = parse_args()
    logger = setup_logging(args.log_file)

    try:
        symbol = normalize_symbol(args.symbol)
        order = build_order_request(
            symbol=symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"Failure: invalid input - {exc}")
        return 2

    payload = order.to_api_params()
    print_summary(payload)

    if args.dry_run:
        logger.info("Dry-run enabled; order not sent | payload=%s", payload)
        print("\nSuccess: dry-run validation passed (order not sent).")
        return 0

    if not args.api_key or not args.api_secret:
        logger.error("Missing credentials: provide --api-key/--api-secret or environment variables")
        print("Failure: missing API credentials.")
        return 2

    client = BinanceFuturesClient(
        api_key=args.api_key,
        api_secret=args.api_secret,
        base_url=args.base_url,
        logger=logger,
    )

    try:
        response = client.place_order(payload)
    except BinanceAPIError as exc:
        print(f"Failure: API error - {exc}")
        return 1

    print_response(response)
    print("\nSuccess: order placed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
