"""
Example script: Check account balance and positions
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logger

# Setup logging
logger = setup_logger()


def main():
    """
    Example: Check account balance and positions
    """
    # Get API credentials from environment
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("Error: Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)
    
    try:
        # Initialize client
        print("Initializing Binance Futures client...")
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        # Test connection
        print("Testing connection...")
        server_time = client.get_server_time()
        print(f"✓ Connected! Server time: {server_time.get('serverTime')}\n")
        
        # Get account info
        print("Fetching account information...")
        account_info = client.get_account_info()
        
        # Display balances
        print("\n" + "=" * 60)
        print("ACCOUNT BALANCES")
        print("=" * 60)
        
        assets = account_info.get('assets', [])
        for asset in assets:
            balance = float(asset.get('walletBalance', 0))
            if balance > 0:
                available = float(asset.get('availableBalance', 0))
                print(f"{asset.get('asset'):10} Balance: {balance:>15.8f}  Available: {available:>15.8f}")
        
        print("=" * 60)
        
        # Display positions
        print("\n" + "=" * 60)
        print("POSITIONS")
        print("=" * 60)
        
        positions = account_info.get('positions', [])
        open_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
        
        if open_positions:
            for pos in open_positions:
                symbol = pos.get('symbol')
                amt = float(pos.get('positionAmt', 0))
                entry = float(pos.get('entryPrice', 0))
                mark = float(pos.get('markPrice', 0))
                pnl = float(pos.get('unrealizedProfit', 0))
                
                print(f"\n{symbol}:")
                print(f"  Position Amount: {amt:>10.4f}")
                print(f"  Entry Price:     {entry:>10.4f}")
                print(f"  Mark Price:      {mark:>10.4f}")
                print(f"  Unrealized PnL:  {pnl:>10.4f} USDT")
        else:
            print("No open positions")
        
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.error(f"Error in example script: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
