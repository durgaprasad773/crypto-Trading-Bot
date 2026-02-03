"""
Order placement and management logic
"""
from typing import Optional, Dict, Any

from .client import BinanceFuturesClient
from .validators import validate_order_params, ValidationError
from .logging_config import get_logger


logger = get_logger(__name__)


class OrderManager:
    """
    Manages order placement and execution
    """
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize order manager
        
        Args:
            client: BinanceFuturesClient instance
        """
        self.client = client
        logger.info("OrderManager initialized")
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> Dict[str, Any]:
        """
        Place a market order
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            
        Returns:
            Order response
        """
        try:
            # Validate parameters
            params = validate_order_params(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=quantity
            )
            
            logger.info(f"Placing MARKET order: {params}")
            
            # Place order
            response = self.client.place_order(
                symbol=params['symbol'],
                side=params['side'],
                order_type='MARKET',
                quantity=params['quantity']
            )
            
            logger.info(f"MARKET order placed successfully: OrderID={response.get('orderId')}")
            return response
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to place MARKET order: {e}")
            raise
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = 'GTC'
    ) -> Dict[str, Any]:
        """
        Place a limit order
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Order price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response
        """
        try:
            # Validate parameters
            params = validate_order_params(
                symbol=symbol,
                side=side,
                order_type='LIMIT',
                quantity=quantity,
                price=price
            )
            
            logger.info(f"Placing LIMIT order: {params}")
            
            # Place order
            response = self.client.place_order(
                symbol=params['symbol'],
                side=params['side'],
                order_type='LIMIT',
                quantity=params['quantity'],
                price=params['price'],
                time_in_force=time_in_force
            )
            
            logger.info(f"LIMIT order placed successfully: OrderID={response.get('orderId')}")
            return response
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to place LIMIT order: {e}")
            raise
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Universal order placement method
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT)
            **kwargs: Additional parameters
            
        Returns:
            Order response
        """
        order_type = order_type.upper()
        
        if order_type == 'MARKET':
            return self.place_market_order(symbol, side, quantity)
        elif order_type == 'LIMIT':
            if price is None:
                raise ValidationError("Price is required for LIMIT orders")
            return self.place_limit_order(
                symbol, side, quantity, price,
                time_in_force=kwargs.get('time_in_force', 'GTC')
            )
        else:
            raise ValidationError(f"Unsupported order type: {order_type}")
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an order
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response
        """
        try:
            logger.info(f"Cancelling order {order_id} for {symbol}")
            response = self.client.cancel_order(symbol, order_id)
            logger.info(f"Order cancelled successfully")
            return response
        except Exception as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order status
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order details
        """
        try:
            return self.client.get_order(symbol, order_id)
        except Exception as e:
            logger.error(f"Failed to get order status: {e}")
            raise
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders
        
        Args:
            symbol: Optional symbol to filter
            
        Returns:
            List of open orders
        """
        try:
            return self.client.get_open_orders(symbol)
        except Exception as e:
            logger.error(f"Failed to get open orders: {e}")
            raise


def format_order_summary(params: dict) -> str:
    """
    Format order parameters for display
    
    Args:
        params: Order parameters dictionary
        
    Returns:
        Formatted string
    """
    lines = [
        "=" * 50,
        "ORDER REQUEST SUMMARY",
        "=" * 50,
        f"Symbol:       {params.get('symbol')}",
        f"Side:         {params.get('side')}",
        f"Order Type:   {params.get('order_type')}",
        f"Quantity:     {params.get('quantity')}",
    ]
    
    if params.get('price'):
        lines.append(f"Price:        {params.get('price')}")
    
    lines.append("=" * 50)
    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    """
    Format order response for display
    
    Args:
        response: Order response dictionary
        
    Returns:
        Formatted string
    """
    lines = [
        "=" * 50,
        "ORDER RESPONSE DETAILS",
        "=" * 50,
        f"Order ID:       {response.get('orderId')}",
        f"Client Order:   {response.get('clientOrderId')}",
        f"Symbol:         {response.get('symbol')}",
        f"Side:           {response.get('side')}",
        f"Type:           {response.get('type')}",
        f"Status:         {response.get('status')}",
        f"Quantity:       {response.get('origQty')}",
        f"Executed Qty:   {response.get('executedQty')}",
    ]
    
    if response.get('price'):
        lines.append(f"Price:          {response.get('price')}")
    
    if response.get('avgPrice'):
        lines.append(f"Avg Price:      {response.get('avgPrice')}")
    
    if response.get('cumQuote'):
        lines.append(f"Cumulative:     {response.get('cumQuote')}")
    
    lines.append(f"Update Time:    {response.get('updateTime')}")
    lines.append("=" * 50)
    
    return "\n".join(lines)
