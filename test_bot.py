"""
Test script to verify the trading bot setup and functionality
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.client import BinanceFuturesClient
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, ValidationError
)
from bot.logging_config import setup_logger


logger = setup_logger()


def test_validators():
    """Test validation functions"""
    print("\n" + "=" * 60)
    print("TESTING VALIDATORS")
    print("=" * 60)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test symbol validation
    try:
        assert validate_symbol("BTCUSDT") == "BTCUSDT"
        assert validate_symbol("btcusdt") == "BTCUSDT"
        print("✓ Symbol validation: PASSED")
        tests_passed += 1
    except AssertionError:
        print("✗ Symbol validation: FAILED")
        tests_failed += 1
    
    # Test side validation
    try:
        assert validate_side("BUY") == "BUY"
        assert validate_side("buy") == "BUY"
        assert validate_side("SELL") == "SELL"
        print("Side validation: PASSED")
        tests_passed += 1
    except AssertionError:
        print("Side validation: FAILED")
        tests_failed += 1
    
    # Test order type validation
    try:
        assert validate_order_type("MARKET") == "MARKET"
        assert validate_order_type("limit") == "LIMIT"
        print("Order type validation: PASSED")
        tests_passed += 1
    except AssertionError:
        print("Order type validation: FAILED")
        tests_failed += 1
    
    # Test quantity validation
    try:
        assert validate_quantity(0.001) == 0.001
        assert validate_quantity("0.001") == 0.001
        print("✓ Quantity validation: PASSED")
        tests_passed += 1
    except AssertionError:
        print("✗ Quantity validation: FAILED")
        tests_failed += 1
    
    # Test price validation
    try:
        assert validate_price(50000.0) == 50000.0
        assert validate_price("50000") == 50000.0
        assert validate_price(None, required=False) is None
        print("✓ Price validation: PASSED")
        tests_passed += 1
    except AssertionError:
        print("✗ Price validation: FAILED")
        tests_failed += 1
    
    # Test invalid inputs
    try:
        try:
            validate_symbol("")
            print("Empty symbol validation: FAILED (should raise error)")
            tests_failed += 1
        except ValidationError:
            print("Empty symbol validation: PASSED")
            tests_passed += 1
        
        try:
            validate_side("INVALID")
            print("Invalid side validation: FAILED (should raise error)")
            tests_failed += 1
        except ValidationError:
            print("Invalid side validation: PASSED")
            tests_passed += 1
        
        try:
            validate_quantity(-1)
            print("Negative quantity validation: FAILED (should raise error)")
            tests_failed += 1
        except ValidationError:
            print("Negative quantity validation: PASSED")
            tests_passed += 1
            
    except Exception as e:
        print(f"✗ Error validation tests: FAILED ({e})")
        tests_failed += 1
    
    print(f"\nValidator Tests: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


def test_api_connection():
    """Test API connection"""
    print("\n" + "=" * 60)
    print("TESTING API CONNECTION")
    print("=" * 60)
    
    # Get credentials
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("⚠️  WARNING: API credentials not found in environment")
        print("   Set BINANCE_API_KEY and BINANCE_API_SECRET to test API")
        return False
    
    try:
        # Initialize client
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        # Test server time
        print("Testing server time endpoint...")
        server_time = client.get_server_time()
        print(f"✓ Server time: {server_time.get('serverTime')}")
        
        # Test exchange info
        print("Testing exchange info endpoint...")
        exchange_info = client.get_exchange_info(symbol='BTCUSDT')
        print(f"✓ Exchange info: Retrieved {len(exchange_info.get('symbols', []))} symbols")
        
        # Test account info
        print("Testing account info endpoint...")
        account_info = client.get_account_info()
        print(f"✓ Account info: Retrieved {len(account_info.get('assets', []))} assets")
        
        print("\n✓ All API connection tests PASSED")
        return True
        
    except Exception as e:
        print(f"\n✗ API connection test FAILED: {e}")
        logger.error(f"API connection test failed: {e}", exc_info=True)
        return False


def main():
    """
    Run all tests
    """
    print("\n" + "=" * 60)
    print("BINANCE FUTURES TRADING BOT - TEST SUITE")
    print("=" * 60)
    
    # Test validators
    validators_ok = test_validators()
    
    # Test API connection (optional, requires credentials)
    api_ok = test_api_connection()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Validators: {'✓ PASSED' if validators_ok else '✗ FAILED'}")
    print(f"API Connection: {'✓ PASSED' if api_ok else '⚠️  SKIPPED (no credentials)' if not os.getenv('BINANCE_API_KEY') else '✗ FAILED'}")
    
    if validators_ok and (api_ok or not os.getenv('BINANCE_API_KEY')):
        print("\n✓ All tests PASSED!")
        return 0
    else:
        print("\n✗ Some tests FAILED")
        return 1


if __name__ == '__main__':
    sys.exit(main())
