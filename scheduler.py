"""
Image Posting Scheduler
Handles timing and scheduling logic for automatic image posting.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
import pytz

class ImageScheduler:
    """Manages scheduling for automatic image posting."""
    
    def __init__(self, interval_minutes: int = 60):
        """
        Initialize the scheduler for weekly Tuesday 14:00 GMT+8 posting.
        
        Args:
            interval_minutes: Interval between posts in minutes (kept for compatibility)
        """
        self.interval_minutes = interval_minutes
        self.last_post_time: Optional[datetime] = None
        self.logger = logging.getLogger(__name__)
        
        # Set up timezone for GMT+8
        self.timezone = pytz.timezone('Asia/Singapore')  # GMT+8
        self.target_weekday = 1  # Tuesday (0=Monday, 1=Tuesday, etc.)
        self.target_hour = 16  # 16:00 (4:00 PM)
        self.target_minute = 0
        
        self.logger.info(f"Scheduler initialized for weekly Tuesday 16:00 GMT+8 posting")
    
    def should_post(self) -> bool:
        """
        Check if it's time to post a new image (Tuesday 14:00 GMT+8).
        
        Returns:
            bool: True if it's time to post, False otherwise
        """
        now_utc = datetime.now(pytz.UTC)
        now_local = now_utc.astimezone(self.timezone)
        
        # If no previous post, check if it's the right time to start
        if self.last_post_time is None:
            if (now_local.weekday() == self.target_weekday and 
                now_local.hour == self.target_hour and 
                now_local.minute >= self.target_minute):
                self.logger.info("First run - it's Tuesday 16:00 GMT+8, scheduling post")
                return True
            else:
                next_post = self.get_next_run_time()
                if next_post:
                    self.logger.info(f"First run - waiting for next Tuesday 16:00 GMT+8: {next_post.strftime('%Y-%m-%d %H:%M %Z')}")
                return False
        
        # Check if it's been a week since last post and it's the right time
        last_post_local = self.last_post_time.astimezone(self.timezone)
        days_since_last = (now_local.date() - last_post_local.date()).days
        
        if (days_since_last >= 7 and 
            now_local.weekday() == self.target_weekday and 
            now_local.hour == self.target_hour and 
            now_local.minute >= self.target_minute):
            self.logger.info(f"Time to post! Weekly Tuesday 16:00 GMT+8 - last post was {days_since_last} days ago")
            return True
        
        return False
    
    def update_last_post(self):
        """Update the timestamp of the last post."""
        self.last_post_time = datetime.now(pytz.UTC)
        local_time = self.last_post_time.astimezone(self.timezone)
        self.logger.info(f"Updated last post time to {local_time.strftime('%Y-%m-%d %H:%M %Z')}")
    
    def get_next_run_time(self) -> Optional[datetime]:
        """
        Get the next scheduled run time (next Tuesday 14:00 GMT+8).
        
        Returns:
            datetime: Next scheduled run time in local timezone
        """
        now_utc = datetime.now(pytz.UTC)
        now_local = now_utc.astimezone(self.timezone)
        
        # Calculate next Tuesday 16:00
        days_until_tuesday = (self.target_weekday - now_local.weekday()) % 7
        
        # If today is Tuesday but past 16:00, schedule for next week
        if (now_local.weekday() == self.target_weekday and 
            (now_local.hour > self.target_hour or 
             (now_local.hour == self.target_hour and now_local.minute >= self.target_minute))):
            days_until_tuesday = 7
        elif days_until_tuesday == 0:
            # Today is Tuesday but before 16:00
            pass
        
        next_tuesday = now_local.replace(hour=self.target_hour, minute=self.target_minute, second=0, microsecond=0)
        next_tuesday += timedelta(days=days_until_tuesday)
        
        return next_tuesday
    
    def get_time_until_next_post(self) -> Optional[timedelta]:
        """
        Get the time remaining until the next post.
        
        Returns:
            timedelta: Time remaining, or None if not scheduled
        """
        next_run = self.get_next_run_time()
        if next_run is None:
            return None
        
        return max(timedelta(0), next_run - datetime.now())
    
    def set_interval(self, interval_minutes: int):
        """
        Update the posting interval.
        
        Args:
            interval_minutes: New interval in minutes
        """
        old_interval = self.interval_minutes
        self.interval_minutes = interval_minutes
        self.logger.info(f"Interval updated from {old_interval} to {interval_minutes} minutes")
    
    def reset(self):
        """Reset the scheduler state."""
        self.last_post_time = None
        self.logger.info("Scheduler reset - next check will trigger immediate post")
