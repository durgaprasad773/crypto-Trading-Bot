"""
Configuration management for the trading bot
"""
import os
from typing import Optional
from pathlib import Path

from dotenv import load_dotenv


class Config:
    """
    Configuration management class
    """
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize configuration
        
        Args:
            env_file: Path to .env file (optional)
        """
        # Load .env file if it exists
        if env_file:
            load_dotenv(env_file)
        else:
            # Try to load from default locations
            load_dotenv()  # Current directory
            load_dotenv(Path.home() / '.env')  # Home directory
    
    @property
    def api_key(self) -> str:
        """Get Binance API key"""
        return os.getenv('BINANCE_API_KEY', '')
    
    @property
    def api_secret(self) -> str:
        """Get Binance API secret"""
        return os.getenv('BINANCE_API_SECRET', '')
    
    @property
    def testnet(self) -> bool:
        """Check if testnet mode is enabled"""
        return os.getenv('BINANCE_TESTNET', 'true').lower() == 'true'
    
    @property
    def log_level(self) -> str:
        """Get logging level"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()
    
    @property
    def log_dir(self) -> str:
        """Get log directory path"""
        return os.getenv('LOG_DIR', 'logs')
    
    def validate(self) -> bool:
        """
        Validate configuration
        
        Returns:
            True if configuration is valid
        """
        return bool(self.api_key and self.api_secret)


# Global config instance
config = Config()
