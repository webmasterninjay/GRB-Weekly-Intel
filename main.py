#!/usr/bin/env python3
"""
Discord Image Bot - Main Entry Point
Starts the Discord bot with scheduled image posting functionality.
"""

import asyncio
import logging
import sys
from bot import DiscordImageBot
from config import Config

def setup_logging():
    """Setup logging configuration for the bot."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bot.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

async def main():
    """Main function to start the Discord bot."""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = Config()
        
        # Validate configuration
        if not config.validate():
            logger.error("Configuration validation failed. Please check your .env file.")
            return
        
        # Create and start the bot
        bot = DiscordImageBot(config)
        logger.info("Starting Discord Image Bot...")
        
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
