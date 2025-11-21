"""Configuration manager for loading settings from INI file."""

import configparser
import logging
from pathlib import Path
from typing import Any, Optional


class Config:
    """Configuration manager for application settings."""
    
    # Default configuration values
    DEFAULTS = {
        'dns': {
            'server': '1.1.1.1',
            'timeout': 2.0,
            'max_workers': 10
        },
        'logging': {
            'level': 'INFO',
            'format': '%(asctime)s - %(levelname)s: %(message)s'
        }
    }
    
    def __init__(self, config_file: Path) -> None:
        """Initialize configuration from INI file.
        
        Args:
            config_file: Path to INI configuration file
        """
        self.config = configparser.ConfigParser(interpolation=None)
        self.config_file = config_file
        
        if config_file.exists():
            self.config.read(config_file)
    
    def get(self, section: str, key: str, fallback: Any = None) -> str:
        """Get configuration value.
        
        Args:
            section: Configuration section
            key: Configuration key
            fallback: Fallback value if key not found
            
        Returns:
            Configuration value as string
        """
        if fallback is None and section in self.DEFAULTS and key in self.DEFAULTS[section]:
            fallback = str(self.DEFAULTS[section][key])
        return self.config.get(section, key, fallback=fallback)
    
    def getint(self, section: str, key: str, fallback: Optional[int] = None) -> int:
        """Get configuration value as integer.
        
        Args:
            section: Configuration section
            key: Configuration key
            fallback: Fallback value if key not found
            
        Returns:
            Configuration value as integer
        """
        if fallback is None and section in self.DEFAULTS and key in self.DEFAULTS[section]:
            fallback = self.DEFAULTS[section][key]
        return self.config.getint(section, key, fallback=fallback)
    
    def getfloat(self, section: str, key: str, fallback: Optional[float] = None) -> float:
        """Get configuration value as float.
        
        Args:
            section: Configuration section
            key: Configuration key
            fallback: Fallback value if key not found
            
        Returns:
            Configuration value as float
        """
        if fallback is None and section in self.DEFAULTS and key in self.DEFAULTS[section]:
            fallback = self.DEFAULTS[section][key]
        return self.config.getfloat(section, key, fallback=fallback)
    
    def get_log_level(self) -> int:
        """Get logging level from configuration.
        
        Returns:
            Logging level constant
        """
        level_str = self.get('logging', 'level').upper()
        return getattr(logging, level_str, logging.INFO)
    
    def get_log_format(self) -> str:
        """Get log format from configuration.
        
        Returns:
            Log format string
        """
        return self.get('logging', 'format')
