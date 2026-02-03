# Binance Futures Trading Bot

A simplified Python trading bot for Binance Futures Testnet (USDT-M) with clean architecture, proper logging, and comprehensive error handling.

## Features

✅ **Order Types Supported**
- Market Orders (BUY/SELL)
- Limit Orders (BUY/SELL)

✅ **Core Capabilities**
- Place orders on Binance Futures Testnet
- Validate all input parameters
- Comprehensive logging to file
- Exception handling for API errors, network failures, and invalid inputs
- Clean, reusable code structure
- CLI interface with argument parsing

✅ **Code Quality**
- Structured layers (client, orders, validators, CLI)
- Type hints throughout
- Detailed docstrings
- Comprehensive error messages

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Binance API client wrapper
│   ├── orders.py             # Order placement logic
│   ├── validators.py         # Input validation functions
│   └── logging_config.py     # Logging configuration
├── logs/                     # Log files directory
├── cli.py                    # CLI entry point
├── requirements.txt          # Python dependencies
├── .env.example              # Example environment file
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account

### 2. Get API Credentials

1. Go to [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Register and login
3. Generate API Key and Secret
4. Save these credentials securely

### 3. Install Dependencies

```bash
# Clone or download the repository
cd trading_bot

# Install required packages
pip install -r requirements.txt
```

### 4. Configure API Credentials

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
BINANCE_API_KEY=your_actual_api_key_here
BINANCE_API_SECRET=your_actual_api_secret_here
```

**Alternatively**, set environment variables:

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="your_api_key"
$env:BINANCE_API_SECRET="your_api_secret"
```

**Linux/Mac:**
```bash
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
```

## Usage

### Command Line Interface

The bot provides a CLI with two main commands: `order` and `balance`.

#### Check Account Balance

```bash
python cli.py balance
```

This will display:
- Current balances for all assets
- Open positions (if any)
- Unrealized PnL

#### Place a Market Order

**Buy Example:**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Sell Example:**
```bash
python cli.py order --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

#### Place a Limit Order

**Buy Limit:**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 40000
```

**Sell Limit:**
```bash
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

#### Skip Confirmation Prompt

Add `-y` or `--yes` flag:

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 -y
```

### CLI Options

**Global Options:**
- `--testnet` - Use testnet (default: True)

**Order Command Options:**
- `--symbol` - Trading pair (e.g., BTCUSDT) *[required]*
- `--side` - BUY or SELL *[required]*
- `--type` - MARKET or LIMIT *[required]*
- `--quantity` - Order quantity *[required]*
- `--price` - Order price (required for LIMIT orders)
- `-y, --yes` - Skip confirmation prompt

## Example Workflow

### 1. Test Connection & Check Balance

```bash
python cli.py balance
```

Expected output:
```
🔄 Testing API connection...
✅ Connection successful! Server time: 1234567890000

🔄 Fetching account information...

==================================================
ACCOUNT BALANCES
==================================================
USDT          10000.00000000
==================================================
```

### 2. Place a Market Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Expected output:
```
🔄 Testing API connection...
✅ Connection successful!

==================================================
ORDER REQUEST SUMMARY
==================================================
Symbol:       BTCUSDT
Side:         BUY
Order Type:   MARKET
Quantity:     0.001
==================================================

⚠️  Do you want to proceed? (yes/no): yes

🔄 Placing order...

✅ Order placed successfully!
==================================================
ORDER RESPONSE DETAILS
==================================================
Order ID:       12345678
Client Order:   web_abcdef123456
Symbol:         BTCUSDT
Side:           BUY
Type:           MARKET
Status:         FILLED
Quantity:       0.001
Executed Qty:   0.001
Avg Price:      45000.00
Cumulative:     45.00
Update Time:    1234567890000
==================================================
```

### 3. Place a Limit Order

```bash
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

### 4. Check Logs

All operations are logged to `logs/trading_bot_YYYYMMDD_HHMMSS.log`

```bash
# View latest log file
ls -lt logs/
cat logs/trading_bot_*.log
```

## Logging

The bot creates detailed log files in the `logs/` directory with:
- Timestamp for each operation
- API request/response details
- Validation errors
- Exception stack traces

**Log Levels:**
- `DEBUG` - Detailed information (file only)
- `INFO` - General information (console + file)
- `WARNING` - Warning messages
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

## Error Handling

The bot handles various error scenarios:

### Validation Errors
- Empty or invalid symbols
- Invalid order sides (must be BUY/SELL)
- Invalid order types (must be MARKET/LIMIT)
- Invalid quantities (must be > 0)
- Missing price for LIMIT orders
- Invalid API credentials

### API Errors
- Network connectivity issues
- API rate limits
- Insufficient balance
- Invalid symbols
- Order placement failures

### Network Errors
- Connection timeouts
- DNS resolution failures
- SSL/TLS errors

## Assumptions

1. **Testnet Environment**: Designed for Binance Futures Testnet by default
2. **USDT-M Futures**: Targets USDT-margined futures contracts
3. **Environment Variables**: API credentials via environment variables or `.env` file
4. **Python 3.8+**: Requires modern Python with type hints support
5. **No position management**: Focuses on order placement, not position tracking

## API Reference

### Base URL
- **Testnet**: `https://testnet.binancefuture.com`
- **Mainnet**: `https://fapi.binance.com` (use with caution)

### Endpoints Used
- `GET /fapi/v1/time` - Server time
- `GET /fapi/v1/exchangeInfo` - Trading rules
- `GET /fapi/v2/account` - Account information
- `POST /fapi/v1/order` - Place order
- `GET /fapi/v1/order` - Query order
- `DELETE /fapi/v1/order` - Cancel order

## Advanced Usage

### Using as a Python Module

```python
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.logging_config import setup_logger

# Setup logging
logger = setup_logger()

# Initialize client
client = BinanceFuturesClient(
    api_key='your_key',
    api_secret='your_secret',
    testnet=True
)

# Initialize order manager
order_manager = OrderManager(client)

# Place market order
response = order_manager.place_market_order(
    symbol='BTCUSDT',
    side='BUY',
    quantity=0.001
)

# Place limit order
response = order_manager.place_limit_order(
    symbol='BTCUSDT',
    side='SELL',
    quantity=0.001,
    price=50000
)
```

## Troubleshooting

### API Credentials Not Found
```
❌ Error: API credentials not found!
```
**Solution**: Ensure `.env` file exists or environment variables are set.

### Connection Failed
```
❌ Connection failed: ...
```
**Solution**: 
- Check internet connection
- Verify testnet is accessible
- Check firewall settings

### Invalid Symbol
```
❌ Binance API Error -1121: Invalid symbol
```
**Solution**: Use valid futures symbols (e.g., BTCUSDT, ETHUSDT)

### Insufficient Balance
```
❌ Binance API Error -2019: Margin is insufficient
```
**Solution**: Check account balance with `python cli.py balance`

## Security Best Practices

1. **Never commit `.env` file** - It's in `.gitignore`
2. **Use testnet for testing** - Don't risk real funds
3. **Rotate API keys regularly**
4. **Restrict API key permissions** - Only enable futures trading
5. **Monitor API usage** - Avoid rate limits

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Write docstrings
- Handle exceptions properly

### Testing
```bash
# Test connection
python cli.py balance

# Test market order (small amount)
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 -y

# Test limit order
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000 -y
```

## License

This project is for educational purposes. Use at your own risk.

## Support

For issues or questions:
1. Check the logs in `logs/` directory
2. Review error messages carefully
3. Verify API credentials
4. Ensure testnet account is active

## Acknowledgments

- Built for Binance Futures Testnet
- Uses official Binance Futures API
- Inspired by clean architecture principles

---

**⚠️ Important**: This bot is designed for testnet only. Always test thoroughly before considering any mainnet usage.
