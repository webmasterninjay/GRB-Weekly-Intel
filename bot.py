"""
Discord Bot Implementation
Handles Discord connection, commands, and scheduled image posting.
"""

import asyncio
import logging
import discord
from discord.ext import commands, tasks
from scheduler import ImageScheduler
from image_manager import ImageManager
from config import Config

class DiscordImageBot:
    """Main Discord bot class that handles image posting and scheduling."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Setup Discord bot with intents
        intents = discord.Intents.default()
        # Don't require message content intent - use slash commands instead
        intents.message_content = False
        
        self.bot = commands.Bot(
            command_prefix=config.command_prefix,
            intents=intents,
            help_command=None
        )
        
        # Initialize components
        self.image_manager = ImageManager(config.images_directory, start_from_image="set6.png")
        self.scheduler = ImageScheduler(config.schedule_interval or 60)
        
        # Setup bot events and commands
        self.setup_events()
        self.setup_commands()
        
        # Start the scheduling task
        self.scheduled_post.start()
    
    def setup_events(self):
        """Setup Discord bot events."""
        
        @self.bot.event
        async def on_ready():
            self.logger.info(f'{self.bot.user} has connected to Discord!')
            self.logger.info(f'Bot is in {len(self.bot.guilds)} guilds')
            
            # Validate target channel exists
            if self.config.target_channel_id:
                channel = self.bot.get_channel(self.config.target_channel_id)
                if channel and hasattr(channel, 'name') and hasattr(channel, 'guild'):
                    self.logger.info(f'Target channel found: {channel.name} in {channel.guild.name}')
                elif channel:
                    self.logger.info(f'Target channel found: {type(channel).__name__}')
                else:
                    self.logger.error(f'Target channel with ID {self.config.target_channel_id} not found!')
            
            # Sync slash commands
            try:
                synced = await self.bot.tree.sync()
                self.logger.info(f'Synced {len(synced)} slash commands')
            except Exception as e:
                self.logger.error(f'Failed to sync slash commands: {e}')
        
        @self.bot.event
        async def on_error(event, *args, **kwargs):
            self.logger.error(f'An error occurred in event {event}', exc_info=True)
        
        @self.bot.event
        async def on_message(message):
            # Ignore messages from the bot itself
            if message.author == self.bot.user:
                return
            
            # Log all messages for debugging
            self.logger.info(f"Received message in channel {message.channel.id}: '{message.content}' from {message.author}")
            
            # Check if message is in the target channel
            if message.channel.id != self.config.target_channel_id:
                self.logger.info(f"Message not in target channel. Expected: {self.config.target_channel_id}, Got: {message.channel.id}")
                return
            
            # Process specific commands manually
            content = message.content.strip()
            self.logger.info(f"Processing command: '{content}'")
            
            if content == "!post_set5":
                try:
                    success = await self.post_specific_image("set5.png")
                    if success:
                        await message.channel.send("✅ Set5.png posted successfully!")
                    else:
                        await message.channel.send("❌ Failed to post set5.png. Check logs for details.")
                except Exception as e:
                    self.logger.error(f"Error in post_set5 command: {e}")
                    await message.channel.send("❌ An error occurred while posting set5.png.")
            
            elif content == "!post_image":
                try:
                    success = await self.post_next_image()
                    if success:
                        await message.channel.send("✅ Image posted successfully!")
                    else:
                        await message.channel.send("❌ Failed to post image. Check logs for details.")
                except Exception as e:
                    self.logger.error(f"Error in post_image command: {e}")
                    await message.channel.send("❌ An error occurred while posting the image.")
            
            elif content == "!status":
                try:
                    image_count = self.image_manager.get_image_count()
                    next_run = self.scheduler.get_next_run_time()
                    current_index = self.image_manager.current_index
                    
                    # Get current image name
                    current_image = "None"
                    if self.image_manager.image_files and current_index < len(self.image_manager.image_files):
                        current_image = self.image_manager.image_files[current_index].name
                    
                    embed = discord.Embed(title="Weekly Image Bot Status", color=0x00ff00)
                    embed.add_field(name="Images Available", value=str(image_count), inline=True)
                    embed.add_field(name="Current Image", value=current_image, inline=True)
                    embed.add_field(name="Schedule", value="Weekly Tuesday 16:00 GMT+8", inline=True)
                    embed.add_field(name="Next Post", value=next_run.strftime("%Y-%m-%d %H:%M %Z") if next_run else "Not scheduled", inline=False)
                    
                    await message.channel.send(embed=embed)
                except Exception as e:
                    self.logger.error(f"Error in status command: {e}")
                    await message.channel.send("❌ An error occurred while fetching status.")
            
            elif content == "!help":
                embed = discord.Embed(title="Weekly Discord Image Bot Commands", color=0x0099ff)
                embed.add_field(
                    name="Commands",
                    value="""
                    `!post_image` - Manually post the current scheduled image
                    `!post_set5` - Manually post set5.png immediately
                    `!status` - Show bot status and next post time
                    `!help` - Show this help message
                    """,
                    inline=False
                )
                embed.add_field(
                    name="Weekly Schedule",
                    value="Images are automatically posted every **Tuesday at 16:00 GMT+8**\nStarting from set6.png and looping through all set images",
                    inline=False
                )
                await message.channel.send(embed=embed)
    
    def setup_commands(self):
        """Setup Discord slash commands that work without privileged intents."""
        
        @self.bot.tree.command(name="post_set5", description="Post set5.png immediately")
        async def post_set5_slash(interaction: discord.Interaction):
            """Slash command to post set5.png."""
            try:
                # Check if command is used in correct channel
                if interaction.channel_id != self.config.target_channel_id:
                    await interaction.response.send_message("❌ This command can only be used in the weekly-raid-intels channel.", ephemeral=True)
                    return
                
                await interaction.response.defer()
                success = await self.post_specific_image("set5.png")
                
                if success:
                    await interaction.followup.send("✅ Set5.png posted successfully!")
                else:
                    await interaction.followup.send("❌ Failed to post set5.png. Check logs for details.")
                    
            except Exception as e:
                self.logger.error(f"Error in post_set5 slash command: {e}")
                try:
                    await interaction.followup.send("❌ An error occurred while posting set5.png.")
                except:
                    await interaction.response.send_message("❌ An error occurred while posting set5.png.", ephemeral=True)
        
        @self.bot.tree.command(name="post_image", description="Post the current scheduled image")
        async def post_image_slash(interaction: discord.Interaction):
            """Slash command to post current scheduled image."""
            try:
                # Check if command is used in correct channel
                if interaction.channel_id != self.config.target_channel_id:
                    await interaction.response.send_message("❌ This command can only be used in the weekly-raid-intels channel.", ephemeral=True)
                    return
                
                await interaction.response.defer()
                success = await self.post_next_image()
                
                if success:
                    await interaction.followup.send("✅ Image posted successfully!")
                else:
                    await interaction.followup.send("❌ Failed to post image. Check logs for details.")
                    
            except Exception as e:
                self.logger.error(f"Error in post_image slash command: {e}")
                try:
                    await interaction.followup.send("❌ An error occurred while posting the image.")
                except:
                    await interaction.response.send_message("❌ An error occurred while posting the image.", ephemeral=True)
        
        @self.bot.tree.command(name="status", description="Show bot status and next post time")
        async def status_slash(interaction: discord.Interaction):
            """Slash command to show bot status."""
            try:
                image_count = self.image_manager.get_image_count()
                next_run = self.scheduler.get_next_run_time()
                current_index = self.image_manager.current_index
                
                # Get current image name
                current_image = "None"
                if self.image_manager.image_files and current_index < len(self.image_manager.image_files):
                    current_image = self.image_manager.image_files[current_index].name
                
                embed = discord.Embed(title="Weekly Image Bot Status", color=0x00ff00)
                embed.add_field(name="Images Available", value=str(image_count), inline=True)
                embed.add_field(name="Current Image", value=current_image, inline=True)
                embed.add_field(name="Schedule", value="Weekly Tuesday 16:00 GMT+8", inline=True)
                embed.add_field(name="Next Post", value=next_run.strftime("%Y-%m-%d %H:%M %Z") if next_run else "Not scheduled", inline=False)
                
                await interaction.response.send_message(embed=embed)
                
            except Exception as e:
                self.logger.error(f"Error in status slash command: {e}")
                await interaction.response.send_message("❌ An error occurred while fetching status.", ephemeral=True)
    
    @tasks.loop(minutes=1)
    async def scheduled_post(self):
        """Task that runs every minute to check if it's time to post an image."""
        try:
            if self.scheduler.should_post():
                await self.post_next_image()
                self.scheduler.update_last_post()
        except Exception as e:
            self.logger.error(f"Error in scheduled post task: {e}")
    
    @scheduled_post.before_loop
    async def before_scheduled_post(self):
        """Wait for bot to be ready before starting the scheduled task."""
        await self.bot.wait_until_ready()
    
    async def post_next_image(self) -> bool:
        """
        Post the next image in the sequence to the target channel.
        
        Returns:
            bool: True if image was posted successfully, False otherwise
        """
        try:
            # Get the target channel
            if not self.config.target_channel_id:
                self.logger.error("No target channel ID configured!")
                return False
                
            channel = self.bot.get_channel(self.config.target_channel_id)
            if not channel:
                self.logger.error(f"Target channel with ID {self.config.target_channel_id} not found!")
                return False
            
            # Get the next image
            image_path = self.image_manager.get_next_image()
            if not image_path:
                self.logger.warning("No images available to post!")
                return False
            
            # Post the image - check if channel supports sending messages
            with open(image_path, 'rb') as image_file:
                file = discord.File(image_file, filename=image_path.name)
                if hasattr(channel, 'send'):
                    await channel.send(file=file)
                else:
                    self.logger.error(f"Channel {type(channel).__name__} doesn't support sending messages!")
                    return False
            
            channel_name = getattr(channel, 'name', str(channel.id))
            self.logger.info(f"Posted image: {image_path.name} to channel: {channel_name}")
            return True
            
        except discord.Forbidden:
            self.logger.error("Bot doesn't have permission to send messages to the target channel!")
            return False
        except discord.HTTPException as e:
            self.logger.error(f"Discord HTTP error while posting image: {e}")
            return False
        except FileNotFoundError:
            self.logger.error(f"Image file not found: {image_path}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error while posting image: {e}")
            return False
    
    async def post_specific_image(self, filename: str) -> bool:
        """
        Post a specific image by filename to the target channel.
        
        Args:
            filename: Name of the image file to post
            
        Returns:
            bool: True if image was posted successfully, False otherwise
        """
        try:
            # Get the target channel
            if not self.config.target_channel_id:
                self.logger.error("No target channel ID configured!")
                return False
                
            channel = self.bot.get_channel(self.config.target_channel_id)
            if not channel:
                self.logger.error(f"Target channel with ID {self.config.target_channel_id} not found!")
                return False
            
            # Get the specific image path
            image_path = self.image_manager.images_directory / filename
            if not image_path.exists():
                self.logger.error(f"Image file {filename} not found!")
                return False
            
            # Post the image - check if channel supports sending messages
            with open(image_path, 'rb') as image_file:
                file = discord.File(image_file, filename=filename)
                if hasattr(channel, 'send'):
                    await channel.send(file=file)
                else:
                    self.logger.error(f"Channel {type(channel).__name__} doesn't support sending messages!")
                    return False
            
            channel_name = getattr(channel, 'name', str(channel.id))
            self.logger.info(f"Posted specific image: {filename} to channel: {channel_name}")
            return True
            
        except discord.Forbidden:
            self.logger.error("Bot doesn't have permission to send messages to the target channel!")
            return False
        except discord.HTTPException as e:
            self.logger.error(f"Discord HTTP error while posting image: {e}")
            return False
        except FileNotFoundError:
            self.logger.error(f"Image file not found: {image_path}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error while posting image: {e}")
            return False
    
    async def start(self):
        """Start the Discord bot."""
        try:
            await self.bot.start(self.config.discord_token)
        except discord.LoginFailure:
            self.logger.error("Invalid Discord token provided!")
            raise
        except Exception as e:
            self.logger.error(f"Failed to start bot: {e}")
            raise
    
    async def stop(self):
        """Stop the Discord bot and cleanup."""
        self.scheduled_post.cancel()
        await self.bot.close()
        self.logger.info("Bot stopped and cleaned up.")
