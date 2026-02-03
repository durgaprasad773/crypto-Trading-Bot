"""
Input validation functions
"""
import re
from typing import Optional

from .logging_config import get_logger


logger = get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
        
    Returns:
        Validated and normalized symbol
        
    Raises:
        ValidationError: If symbol is invalid
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    # Convert to uppercase
    symbol = symbol.upper().strip()
    
    # Check if symbol follows expected pattern (letters/numbers only)
    if not re.match(r'^[A-Z0-9]+$', symbol):
        raise ValidationError(f"Invalid symbol format: {symbol}")
    
    # Most futures symbols end with USDT
    if not symbol.endswith('USDT'):
        logger.warning(f"Symbol {symbol} doesn't end with USDT - this may not be a valid USDT-M futures symbol")
    
    logger.debug(f"Validated symbol: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side
    
    Args:
        side: Order side (BUY or SELL)
        
    Returns:
        Validated and normalized side
        
    Raises:
        ValidationError: If side is invalid
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ['BUY', 'SELL']:
        raise ValidationError(f"Invalid side: {side}. Must be 'BUY' or 'SELL'")
    
    logger.debug(f"Validated side: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type
    
    Args:
        order_type: Order type (MARKET or LIMIT)
        
    Returns:
        Validated and normalized order type
        
    Raises:
        ValidationError: If order type is invalid
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in ['MARKET', 'LIMIT']:
        raise ValidationError(f"Invalid order type: {order_type}. Must be 'MARKET' or 'LIMIT'")
    
    logger.debug(f"Validated order type: {order_type}")
    return order_type


def validate_quantity(quantity: float, min_qty: float = 0.0) -> float:
    """
    Validate order quantity
    
    Args:
        quantity: Order quantity
        min_qty: Minimum allowed quantity
        
    Returns:
        Validated quantity
        
    Raises:
        ValidationError: If quantity is invalid
    """
    try:
        quantity = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity: {quantity}. Must be a number")
    
    if quantity <= min_qty:
        raise ValidationError(f"Quantity must be greater than {min_qty}")
    
    logger.debug(f"Validated quantity: {quantity}")
    return quantity


def validate_price(price: Optional[float], required: bool = False) -> Optional[float]:
    """
    Validate order price
    
    Args:
        price: Order price
        required: Whether price is required
        
    Returns:
        Validated price or None
        
    Raises:
        ValidationError: If price is invalid
    """
    if price is None:
        if required:
            raise ValidationError("Price is required for LIMIT orders")
        return None
    
    try:
        price = float(price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid price: {price}. Must be a number")
    
    if price <= 0:
        raise ValidationError("Price must be greater than 0")
    
    logger.debug(f"Validated price: {price}")
    return price


def validate_api_credentials(api_key: str, api_secret: str) -> tuple[str, str]:
    """
    Validate API credentials
    
    Args:
        api_key: Binance API key
        api_secret: Binance API secret
        
    Returns:
        Tuple of (api_key, api_secret)
        
    Raises:
        ValidationError: If credentials are invalid
    """
    if not api_key or not api_key.strip():
        raise ValidationError("API key cannot be empty")
    
    if not api_secret or not api_secret.strip():
        raise ValidationError("API secret cannot be empty")
    
    api_key = api_key.strip()
    api_secret = api_secret.strip()
    
    # Basic length checks (Binance keys are typically 64 chars)
    if len(api_key) < 20:
        raise ValidationError("API key appears to be too short")
    
    if len(api_secret) < 20:
        raise ValidationError("API secret appears to be too short")
    
    logger.debug("API credentials validated")
    return api_key, api_secret


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None
) -> dict:
    """
    Validate all order parameters together
    
    Args:
        symbol: Trading pair symbol
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Order price (required for LIMIT)
        
    Returns:
        Dictionary of validated parameters
        
    Raises:
        ValidationError: If any parameter is invalid
    """
    validated_params = {
        'symbol': validate_symbol(symbol),
        'side': validate_side(side),
        'order_type': validate_order_type(order_type),
        'quantity': validate_quantity(quantity)
    }
    
    # Price is required for LIMIT orders
    if validated_params['order_type'] == 'LIMIT':
        validated_params['price'] = validate_price(price, required=True)
    else:
        validated_params['price'] = None
    
    logger.info(f"All order parameters validated: {validated_params}")
    return validated_params
