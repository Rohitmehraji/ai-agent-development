# Simplified Trading Bot (Binance Futures Testnet)

A small Python CLI application that places **USDT-M Futures** orders on Binance Testnet.

- Base URL: `https://testnet.binancefuture.com`
- Supports: `MARKET` and `LIMIT`
- Sides: `BUY` and `SELL`
- Includes: input validation, structured modules, logging, and exception handling

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py         # Binance signed REST client
    orders.py         # order request model + conversion to API params
    validators.py     # input validation and normalization
    logging_config.py # file + console logger setup
  cli.py              # CLI entry point
  logs/
    market_order.log  # sample log output
    limit_order.log   # sample log output
  README.md
  requirements.txt
```

## Setup

1. Create and activate a Binance Futures Testnet account.
2. Generate API credentials (API key + secret).
3. Ensure Python 3.10+ is installed.
4. (Optional) create virtualenv:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

> This implementation uses only Python standard library for API calls, so there are no required third-party packages.

## Environment Variables (optional)

```bash
export BINANCE_API_KEY="your_testnet_key"
export BINANCE_API_SECRET="your_testnet_secret"
```

## Usage

Run from repository root:

### MARKET order (BUY)

```bash
python3 trading_bot/cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001
```

### LIMIT order (SELL)

```bash
python3 trading_bot/cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --order-type LIMIT \
  --quantity 0.001 \
  --price 150000
```

### Dry-run mode (validation + logging only, no API call)

```bash
python3 trading_bot/cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001 \
  --dry-run \
  --log-file trading_bot/logs/market_order.log
```

## CLI Arguments

- `--symbol` (required): trading pair, e.g. `BTCUSDT`
- `--side` (required): `BUY` or `SELL`
- `--order-type` (required): `MARKET` or `LIMIT`
- `--quantity` (required): positive decimal
- `--price` (required only for `LIMIT`): positive decimal
- `--api-key` / `--api-secret`: optional if env vars are set
- `--base-url`: defaults to `https://testnet.binancefuture.com`
- `--log-file`: defaults to `logs/trading_bot.log`
- `--dry-run`: validate/print/log only, no order submission

## Output

The app prints:

1. Order request summary
2. Order response details (`orderId`, `status`, `executedQty`, `avgPrice` when present)
3. Final success/failure message

## Logging

Each run logs to file and console. Logged items include:

- Request metadata (`method`, `path`, redacted params)
- Full API response payload
- Errors and stack traces for network/API failures

Sample logs are included in:

- `trading_bot/logs/market_order.log`
- `trading_bot/logs/limit_order.log`

## Error Handling

Handled cases:

- Invalid CLI inputs (missing/invalid side, order type, quantity, or price)
- Missing credentials
- Network errors
- Binance HTTP/API errors
- Non-JSON API responses

## Assumptions

- `LIMIT` orders are sent with `timeInForce=GTC`.
- `newOrderRespType=RESULT` is used to maximize response details.
- Precise symbol filters (step size/tick size) are enforced by Binance; this app validates only positive numeric values locally.
- Included sample logs were generated in `--dry-run` mode in this environment (no live credentials available).
