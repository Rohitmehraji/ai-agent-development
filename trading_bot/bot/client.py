"""Binance Futures Testnet API client wrapper."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class BinanceAPIError(Exception):
    """Raised for Binance API level errors."""


class BinanceFuturesClient:
    """Minimal Binance USDT-M Futures Testnet client using signed REST calls."""

    def __init__(self, api_key: str, api_secret: str, base_url: str, logger) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.logger = logger

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        params = params.copy() if params else {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params.setdefault("recvWindow", 5_000)
            params["signature"] = self._sign(params)

        query = urlencode(params, doseq=True)
        url = f"{self.base_url}{path}?{query}" if query else f"{self.base_url}{path}"

        redacted = params.copy()
        if "signature" in redacted:
            redacted["signature"] = "***"
        self.logger.info("API request | method=%s path=%s params=%s", method, path, redacted)

        request = Request(
            url=url,
            method=method,
            headers={"X-MBX-APIKEY": self.api_key},
        )

        try:
            with urlopen(request, timeout=15) as response:
                body = response.read().decode("utf-8")
                status_code = response.status
        except HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            self.logger.error(
                "API HTTP error | status_code=%s path=%s body=%s", exc.code, path, body
            )
            raise BinanceAPIError(f"HTTP {exc.code}: {body}") from exc
        except URLError as exc:
            self.logger.exception("Network failure | path=%s", path)
            raise BinanceAPIError(f"Network error: {exc}") from exc

        self.logger.info(
            "API response | status_code=%s path=%s body=%s",
            status_code,
            path,
            body,
        )

        try:
            payload = json.loads(body)
        except json.JSONDecodeError as exc:
            raise BinanceAPIError(f"Failed to decode JSON response: {body}") from exc

        if isinstance(payload, dict) and payload.get("code", 0) not in (0, None):
            raise BinanceAPIError(
                f"Binance API error code={payload.get('code')} msg={payload.get('msg')}"
            )

        return payload

    def place_order(self, order_params: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", params=order_params, signed=True)
