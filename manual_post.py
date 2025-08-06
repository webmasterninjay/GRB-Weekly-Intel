#!/usr/bin/env python3
"""
Manual post script to immediately post set5.png to Discord
"""

import asyncio
import logging
import discord
from pathlib import Path
from config import Config

async def manual_post_set5():
    """Post set5.png immediately to Discord channel."""
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = Config()
        
        if not config.validate():
            logger.error("Configuration validation failed")
            return
        
        # Setup Discord bot with minimal intents
        intents = discord.Intents.default()
        intents.message_content = False
        
        bot = discord.Client(intents=intents)
        
        @bot.event
        async def on_ready():
            logger.info(f'Bot connected as {bot.user}')
            
            # Get the target channel
            channel = bot.get_channel(config.target_channel_id)
            if not channel:
                logger.error(f"Target channel with ID {config.target_channel_id} not found!")
                await bot.close()
                return
            
            # Post set5.png
            image_path = Path("images/set5.png")
            if not image_path.exists():
                logger.error(f"Image file {image_path} not found!")
                await bot.close()
                return
            
            try:
                with open(image_path, 'rb') as image_file:
                    file = discord.File(image_file, filename=image_path.name)
                    await channel.send(file=file)
                
                logger.info(f"Successfully posted {image_path.name} to channel: {channel.name}")
                
            except Exception as e:
                logger.error(f"Error posting image: {e}")
            
            await bot.close()
        
        # Start the bot
        await bot.start(config.discord_token)
        
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(manual_post_set5())