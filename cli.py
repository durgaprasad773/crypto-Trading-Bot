"""
Command-line interface for the trading bot
"""
import sys
import os
from typing import Optional
import argparse

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager, format_order_summary, format_order_response
from bot.validators import validate_api_credentials, ValidationError
from bot.logging_config import setup_logger


logger = setup_logger()


def load_api_credentials() -> tuple[str, str]:
    """
    Load API credentials from environment variables
    
    Returns:
        Tuple of (api_key, api_secret)
    """
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("\n❌ Error: API credentials not found!")
        print("\nPlease set the following environment variables:")
        print("  - BINANCE_API_KEY")
        print("  - BINANCE_API_SECRET")
        print("\nOr create a .env file with these values.")
        sys.exit(1)
    
    try:
        return validate_api_credentials(api_key, api_secret)
    except ValidationError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


def test_connection(client: BinanceFuturesClient) -> bool:
    """
    Test API connection
    
    Args:
        client: BinanceFuturesClient instance
        
    Returns:
        True if connection successful
    """
    try:
        print("\n🔄 Testing API connection...")
        server_time = client.get_server_time()
        print(f"✅ Connection successful! Server time: {server_time.get('serverTime')}")
        return True
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        logger.error(f"Connection test failed: {e}")
        return False


def place_order_command(args: argparse.Namespace) -> None:
    """
    Handle place order command
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        # Load credentials
        api_key, api_secret = load_api_credentials()
        
        # Initialize client
        client = BinanceFuturesClient(api_key, api_secret, testnet=args.testnet)
        
        # Test connection first
        if not test_connection(client):
            sys.exit(1)
        
        # Initialize order manager
        order_manager = OrderManager(client)
        
        # Prepare order parameters
        params = {
            'symbol': args.symbol,
            'side': args.side,
            'order_type': args.type,
            'quantity': args.quantity,
            'price': args.price
        }
        
        # Print order summary
        print(format_order_summary(params))
        
        # Confirm if not in auto mode
        if not args.yes:
            confirmation = input("\n⚠️  Do you want to proceed? (yes/no): ")
            if confirmation.lower() not in ['yes', 'y']:
                print("❌ Order cancelled by user")
                return
        
        # Place order
        print("\n🔄 Placing order...")
        response = order_manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )
        
        # Print response
        print("\n✅ Order placed successfully!")
        print(format_order_response(response))
        
    except ValidationError as e:
        print(f"\n❌ Validation Error: {e}")
        logger.error(f"Validation error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ API Error: {e}")
        logger.error(f"API error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


def check_balance_command(args: argparse.Namespace) -> None:
    """
    Handle check balance command
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        # Load credentials
        api_key, api_secret = load_api_credentials()
        
        # Initialize client
        client = BinanceFuturesClient(api_key, api_secret, testnet=args.testnet)
        
        # Test connection
        if not test_connection(client):
            sys.exit(1)
        
        # Get account info
        print("\n🔄 Fetching account information...")
        account_info = client.get_account_info()
        
        # Display balances
        print("\n" + "=" * 50)
        print("ACCOUNT BALANCES")
        print("=" * 50)
        
        assets = account_info.get('assets', [])
        for asset in assets:
            balance = float(asset.get('walletBalance', 0))
            if balance > 0:  # Only show non-zero balances
                print(f"{asset.get('asset'):10} {balance:>15.8f}")
        
        print("=" * 50)
        
        # Display positions
        positions = account_info.get('positions', [])
        open_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
        
        if open_positions:
            print("\nOPEN POSITIONS")
            print("=" * 50)
            for pos in open_positions:
                symbol = pos.get('symbol')
                amt = float(pos.get('positionAmt', 0))
                entry = float(pos.get('entryPrice', 0))
                pnl = float(pos.get('unrealizedProfit', 0))
                print(f"{symbol:10} Amt: {amt:>10.4f} | Entry: {entry:>10.4f} | PnL: {pnl:>10.4f}")
            print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Error checking balance: {e}", exc_info=True)
        sys.exit(1)


def main():
    """
    Main CLI entry point
    """
    parser = argparse.ArgumentParser(
        description='Binance Futures Trading Bot - CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  
  # Place a limit sell order
  python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 45000
  
  # Check account balance
  python cli.py balance
        """
    )
    
    parser.add_argument(
        '--testnet',
        action='store_true',
        default=True,
        help='Use testnet (default: True)'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Order command
    order_parser = subparsers.add_parser('order', help='Place an order')
    order_parser.add_argument(
        '--symbol',
        type=str,
        required=True,
        help='Trading pair symbol (e.g., BTCUSDT)'
    )
    order_parser.add_argument(
        '--side',
        type=str,
        required=True,
        choices=['BUY', 'SELL', 'buy', 'sell'],
        help='Order side: BUY or SELL'
    )
    order_parser.add_argument(
        '--type',
        type=str,
        required=True,
        choices=['MARKET', 'LIMIT', 'market', 'limit'],
        help='Order type: MARKET or LIMIT'
    )
    order_parser.add_argument(
        '--quantity',
        type=float,
        required=True,
        help='Order quantity'
    )
    order_parser.add_argument(
        '--price',
        type=float,
        help='Order price (required for LIMIT orders)'
    )
    order_parser.add_argument(
        '-y', '--yes',
        action='store_true',
        help='Skip confirmation prompt'
    )
    
    # Balance command
    balance_parser = subparsers.add_parser('balance', help='Check account balance')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Handle commands
    if args.command == 'order':
        place_order_command(args)
    elif args.command == 'balance':
        check_balance_command(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
