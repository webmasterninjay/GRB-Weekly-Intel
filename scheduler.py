"""
Image Posting Scheduler
Handles timing and scheduling logic for automatic image posting.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

class ImageScheduler:
    """Manages scheduling for automatic image posting."""
    
    def __init__(self, interval_minutes: int):
        """
        Initialize the scheduler.
        
        Args:
            interval_minutes: Interval between posts in minutes
        """
        self.interval_minutes = interval_minutes
        self.last_post_time: Optional[datetime] = None
        self.logger = logging.getLogger(__name__)
        
        self.logger.info(f"Scheduler initialized with {interval_minutes} minute interval")
    
    def should_post(self) -> bool:
        """
        Check if it's time to post a new image.
        
        Returns:
            bool: True if it's time to post, False otherwise
        """
        if self.last_post_time is None:
            # First run - post immediately
            self.logger.info("First run - scheduling immediate post")
            return True
        
        time_since_last = datetime.now() - self.last_post_time
        should_post = time_since_last >= timedelta(minutes=self.interval_minutes)
        
        if should_post:
            self.logger.info(f"Time to post! Last post was {time_since_last} ago")
        
        return should_post
    
    def update_last_post(self):
        """Update the timestamp of the last post."""
        self.last_post_time = datetime.now()
        self.logger.info(f"Updated last post time to {self.last_post_time}")
    
    def get_next_run_time(self) -> Optional[datetime]:
        """
        Get the next scheduled run time.
        
        Returns:
            datetime: Next scheduled run time, or None if not set
        """
        if self.last_post_time is None:
            return None
        
        return self.last_post_time + timedelta(minutes=self.interval_minutes)
    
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
