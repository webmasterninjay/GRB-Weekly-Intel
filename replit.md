# Overview

This is a Discord Image Bot written in Python that automatically posts raid intel images to the "Elite Filipino Raider Squad" Discord server. The bot posts weekly every Tuesday at 4:00 PM GMT+8, starting with set6.png on August 12, 2025, and rotating through all set*.png images (set6→set7→...→set21→set1→...→set5→set6). It uses Discord slash commands (/post_set5, /post_image, /status) for manual control and provides comprehensive logging and error handling.

# User Preferences

Preferred communication style: Simple, everyday language.

Weekly posting schedule: Start from set6.png on August 12, 2025 at 4:00 PM GMT+8, then continue weekly every Tuesday at 4:00 PM GMT+8, looping through set*.png images in sequence (set6→set7→...→set21→set1→...→set5→set6).

# System Architecture

## Core Design Pattern
The application follows a modular component-based architecture with clear separation of concerns:

- **Bot Controller** (`bot.py`): Main Discord bot class that orchestrates all components and handles Discord API interactions
- **Configuration Management** (`config.py`): Centralized configuration loading from environment variables with validation
- **Image Management** (`image_manager.py`): Handles image file discovery, validation, and rotation logic
- **Scheduling Engine** (`scheduler.py`): Manages timing logic for automated posting intervals
- **Entry Point** (`main.py`): Application bootstrap with logging setup and error handling

## Discord Integration
Uses the discord.py library with the commands extension for:
- Bot commands with configurable prefix
- Message content intents for command processing
- Asynchronous task scheduling for automated posting
- Event-driven architecture for Discord interactions

## Image Processing
- Supports multiple formats: PNG, JPG, GIF, BMP, WebP
- Uses PIL (Python Imaging Library) for image validation
- Sequential rotation through available images with index tracking
- Automatic directory scanning and image discovery

## Configuration Strategy
Environment variable-based configuration with .env file support:
- Discord token and channel ID management
- Configurable posting intervals and command prefixes
- Flexible image directory location
- Logging level configuration

## Error Handling and Logging
- Comprehensive logging to both file and console
- Structured error handling with graceful degradation
- Configuration validation before bot startup
- Detailed logging of scheduling and posting activities

# External Dependencies

## Discord API
- **discord.py**: Primary Discord API wrapper library
- Requires Discord bot token and channel permissions
- Uses Discord's WebSocket connection for real-time events

## Image Processing
- **Pillow (PIL)**: Image format validation and processing
- Supports reading various image formats for validation

## Configuration Management
- **python-dotenv**: Environment variable loading from .env files
- Standard library `os` module for environment variable access

## Runtime Dependencies
- **Python 3.8+**: Minimum Python version requirement
- **asyncio**: Asynchronous programming support (built-in)
- **logging**: Application logging (built-in)
- **pathlib**: Modern file path handling (built-in)

## File System
- Local file system for image storage
- Configurable images directory location
- Automatic directory creation if missing