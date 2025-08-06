"""
Configuration Management
Handles loading and validation of bot configuration from environment variables.
"""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

class Config:
    """Configuration class for the Discord Image Bot."""
    
    def __init__(self):
        """Initialize configuration by loading from environment variables."""
        # Load environment variables from .env file
        load_dotenv()
        
        self.logger = logging.getLogger(__name__)
        
        # Discord Configuration
        self.discord_token = os.getenv('DISCORD_TOKEN', '')
        self.target_channel_id = self._get_int_env('TARGET_CHANNEL_ID')
        self.command_prefix = os.getenv('COMMAND_PREFIX', '!')
        
        # Scheduling Configuration
        self.schedule_interval = self._get_int_env('SCHEDULE_INTERVAL_MINUTES', 60)
        
        # Image Configuration
        self.images_directory = os.getenv('IMAGES_DIRECTORY', './images')
        
        # Logging Configuration
        self.log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
        
        self._log_configuration()
    
    def _get_int_env(self, key: str, default: Optional[int] = None) -> Optional[int]:
        """
        Get an integer value from environment variables.
        
        Args:
            key: Environment variable key
            default: Default value if not found or invalid
            
        Returns:
            int: The integer value or default
        """
        value = os.getenv(key)
        if value is None:
            return default
        
        try:
            return int(value)
        except ValueError:
            self.logger.warning(f"Invalid integer value for {key}: {value}. Using default: {default}")
            return default
    
    def _log_configuration(self):
        """Log the current configuration (excluding sensitive data)."""
        self.logger.info("Configuration loaded:")
        self.logger.info(f"  Discord Token: {'*' * len(self.discord_token) if self.discord_token else 'NOT SET'}")
        self.logger.info(f"  Target Channel ID: {self.target_channel_id}")
        self.logger.info(f"  Command Prefix: {self.command_prefix}")
        self.logger.info(f"  Schedule Interval: {self.schedule_interval} minutes")
        self.logger.info(f"  Images Directory: {self.images_directory}")
        self.logger.info(f"  Log Level: {self.log_level}")
    
    def validate(self) -> bool:
        """
        Validate the configuration.
        
        Returns:
            bool: True if configuration is valid, False otherwise
        """
        errors = []
        
        # Check required fields
        if not self.discord_token:
            errors.append("DISCORD_TOKEN is required")
        
        if self.target_channel_id is None:
            errors.append("TARGET_CHANNEL_ID is required")
        
        # Validate ranges
        if self.schedule_interval is not None and self.schedule_interval < 1:
            errors.append("SCHEDULE_INTERVAL_MINUTES must be at least 1")
        
        # Log errors
        if errors:
            self.logger.error("Configuration validation failed:")
            for error in errors:
                self.logger.error(f"  - {error}")
            return False
        
        self.logger.info("Configuration validation passed")
        return True
    
    def get_discord_token(self) -> str:
        """Get the Discord bot token."""
        return self.discord_token
    
    def get_target_channel_id(self) -> Optional[int]:
        """Get the target channel ID."""
        return self.target_channel_id
    
    def get_schedule_interval(self) -> int:
        """Get the schedule interval in minutes."""
        return self.schedule_interval or 60
    
    def get_images_directory(self) -> str:
        """Get the images directory path."""
        return self.images_directory
    
    def update_schedule_interval(self, minutes: int):
        """
        Update the schedule interval.
        
        Args:
            minutes: New interval in minutes
        """
        if minutes < 1:
            raise ValueError("Schedule interval must be at least 1 minute")
        
        self.schedule_interval = minutes
        self.logger.info(f"Schedule interval updated to {minutes} minutes")
