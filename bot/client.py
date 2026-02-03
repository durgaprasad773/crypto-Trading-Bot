"""
Binance Futures API client wrapper
"""
import hashlib
import hmac
import time
from typing import Dict, Optional, Any
from urllib.parse import urlencode

import requests

from .logging_config import get_logger


logger = get_logger(__name__)


class BinanceFuturesClient:
    """
    Wrapper for Binance Futures Testnet API
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Initialize Binance Futures client
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Use testnet if True, mainnet if False
        """
        self.api_key = api_key
        self.api_secret = api_secret
        
        if testnet:
            self.base_url = "https://testnet.binancefuture.com"
        else:
            self.base_url = "https://fapi.binance.com"
            
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/json'
        })
        
        logger.info(f"Initialized BinanceFuturesClient (testnet={testnet})")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature
        
        Args:
            params: Request parameters
            
        Returns:
            Signature string
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _request(
        self,
        method: str,
        endpoint: str,
        signed: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            signed: Whether request requires signature
            **kwargs: Additional parameters
            
        Returns:
            API response as dictionary
            
        Raises:
            requests.exceptions.RequestException: On network errors
            ValueError: On API errors
        """
        url = f"{self.base_url}{endpoint}"
        params = kwargs.get('params', {})
        
        # Add timestamp for signed requests
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        logger.debug(f"API Request: {method} {endpoint}")
        logger.debug(f"Parameters: {params}")
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=10
            )
            
            logger.debug(f"Response Status: {response.status_code}")
            logger.debug(f"Response Body: {response.text}")
            
            # Check for HTTP errors
            response.raise_for_status()
            
            # Parse JSON response
            data = response.json()
            
            # Check for API errors
            if 'code' in data and 'msg' in data:
                error_msg = f"Binance API Error {data['code']}: {data['msg']}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.info(f"API request successful: {method} {endpoint}")
            return data
            
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for {endpoint}")
            raise
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error for {endpoint}")
            raise
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise
    
    def get_server_time(self) -> Dict[str, Any]:
        """
        Test connectivity and get server time
        
        Returns:
            Server time information
        """
        return self._request('GET', '/fapi/v1/time')
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange trading rules and symbol information
        
        Args:
            symbol: Optional symbol to filter
            
        Returns:
            Exchange information
        """
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/fapi/v1/exchangeInfo', params=params)
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get current account information
        
        Returns:
            Account information including balances
        """
        return self._request('GET', '/fapi/v2/account', signed=True)
    
    def get_position_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get current position information
        
        Args:
            symbol: Optional symbol to filter
            
        Returns:
            Position information
        """
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/fapi/v2/positionRisk', signed=True, params=params)
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = 'GTC',
        **kwargs
    ) -> Dict[str, Any]:
        """
        Place a new order
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET or LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            time_in_force: Time in force (GTC, IOC, FOK)
            **kwargs: Additional order parameters
            
        Returns:
            Order response
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': quantity,
        }
        
        # Add price for LIMIT orders
        if order_type.upper() == 'LIMIT':
            if price is None:
                raise ValueError("Price is required for LIMIT orders")
            params['price'] = price
            params['timeInForce'] = time_in_force
        
        # Add any additional parameters
        params.update(kwargs)
        
        logger.info(f"Placing {order_type} {side} order for {symbol}")
        return self._request('POST', '/fapi/v1/order', signed=True, params=params)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an active order
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response
        """
        params = {
            'symbol': symbol.upper(),
            'orderId': order_id
        }
        
        logger.info(f"Cancelling order {order_id} for {symbol}")
        return self._request('DELETE', '/fapi/v1/order', signed=True, params=params)
    
    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Query order status
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order details
        """
        params = {
            'symbol': symbol.upper(),
            'orderId': order_id
        }
        
        return self._request('GET', '/fapi/v1/order', signed=True, params=params)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get all open orders
        
        Args:
            symbol: Optional symbol to filter
            
        Returns:
            List of open orders
        """
        params = {}
        if symbol:
            params['symbol'] = symbol.upper()
            
        return self._request('GET', '/fapi/v1/openOrders', signed=True, params=params)
