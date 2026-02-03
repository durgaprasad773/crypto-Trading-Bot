"""
Example script: Place a market order
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager, format_order_summary, format_order_response
from bot.logging_config import setup_logger

# Setup logging
logger = setup_logger()


def main():
    """
    Example: Place a market buy order for BTC
    """
    # Get API credentials from environment
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("Error: Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)
    
    try:
        # Initialize client (testnet=True by default)
        print("Initializing Binance Futures client...")
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        # Test connection
        print("Testing connection...")
        server_time = client.get_server_time()
        print(f"✓ Connected! Server time: {server_time.get('serverTime')}")
        
        # Initialize order manager
        order_manager = OrderManager(client)
        
        # Order parameters
        symbol = 'BTCUSDT'
        side = 'BUY'
        quantity = 0.001
        
        # Print order summary
        params = {
            'symbol': symbol,
            'side': side,
            'order_type': 'MARKET',
            'quantity': quantity
        }
        print("\n" + format_order_summary(params))
        
        # Confirm
        response = input("\nProceed with order? (yes/no): ")
        if response.lower() != 'yes':
            print("Order cancelled")
            return
        
        # Place market order
        print("\nPlacing market order...")
        order_response = order_manager.place_market_order(
            symbol=symbol,
            side=side,
            quantity=quantity
        )
        
        # Print response
        print("\n✓ Order placed successfully!")
        print(format_order_response(order_response))
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.error(f"Error in example script: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
