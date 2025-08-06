"""
Image Manager
Handles loading, validation, and rotation of images for posting.
"""

import logging
import random
from pathlib import Path
from typing import List, Optional
from PIL import Image

class ImageManager:
    """Manages image files and handles rotation through available images."""
    
    # Supported image formats
    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
    
    def __init__(self, images_directory: str):
        """
        Initialize the image manager.
        
        Args:
            images_directory: Path to directory containing images
        """
        self.images_directory = Path(images_directory)
        self.image_files: List[Path] = []
        self.current_index = 0
        self.logger = logging.getLogger(__name__)
        
        # Create images directory if it doesn't exist
        self.images_directory.mkdir(parents=True, exist_ok=True)
        
        # Load available images
        self.reload_images()
    
    def reload_images(self):
        """Reload the list of available images from the directory."""
        try:
            # Find all image files in the directory
            all_files = list(self.images_directory.iterdir())
            self.image_files = [
                f for f in all_files 
                if f.is_file() and f.suffix.lower() in self.SUPPORTED_FORMATS
            ]
            
            # Sort files for consistent ordering
            self.image_files.sort()
            
            # Reset index if it's out of bounds
            if self.current_index >= len(self.image_files):
                self.current_index = 0
            
            # Validate images
            self._validate_images()
            
            self.logger.info(f"Loaded {len(self.image_files)} valid images from {self.images_directory}")
            
            if len(self.image_files) == 0:
                self.logger.warning(f"No valid images found in {self.images_directory}")
                self.logger.info(f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}")
            
        except Exception as e:
            self.logger.error(f"Error loading images: {e}")
            self.image_files = []
    
    def _validate_images(self):
        """Validate that image files can be opened and are not corrupted."""
        valid_images = []
        
        for image_path in self.image_files:
            try:
                # Try to open and verify the image
                with Image.open(image_path) as img:
                    img.verify()
                valid_images.append(image_path)
            except Exception as e:
                self.logger.warning(f"Invalid or corrupted image {image_path.name}: {e}")
        
        removed_count = len(self.image_files) - len(valid_images)
        if removed_count > 0:
            self.logger.info(f"Removed {removed_count} invalid/corrupted images")
        
        self.image_files = valid_images
    
    def get_next_image(self) -> Optional[Path]:
        """
        Get the next image in the rotation sequence.
        
        Returns:
            Path: Path to the next image file, or None if no images available
        """
        if not self.image_files:
            self.logger.warning("No images available!")
            return None
        
        # Get current image
        current_image = self.image_files[self.current_index]
        
        # Move to next image for next call
        self.current_index = (self.current_index + 1) % len(self.image_files)
        
        self.logger.debug(f"Selected image: {current_image.name} (index: {self.current_index - 1})")
        
        return current_image
    
    def get_random_image(self) -> Optional[Path]:
        """
        Get a random image from the available images.
        
        Returns:
            Path: Path to a random image file, or None if no images available
        """
        if not self.image_files:
            self.logger.warning("No images available!")
            return None
        
        random_image = random.choice(self.image_files)
        self.logger.debug(f"Selected random image: {random_image.name}")
        
        return random_image
    
    def get_image_count(self) -> int:
        """
        Get the number of available images.
        
        Returns:
            int: Number of available images
        """
        return len(self.image_files)
    
    def get_image_list(self) -> List[str]:
        """
        Get a list of available image filenames.
        
        Returns:
            List[str]: List of image filenames
        """
        return [img.name for img in self.image_files]
    
    def set_current_index(self, index: int):
        """
        Set the current image index.
        
        Args:
            index: New index (will be clamped to valid range)
        """
        if self.image_files:
            self.current_index = max(0, min(index, len(self.image_files) - 1))
            self.logger.info(f"Current image index set to {self.current_index}")
        else:
            self.current_index = 0
    
    def get_image_info(self, image_path: Path) -> dict:
        """
        Get information about an image file.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            dict: Image information including size, format, etc.
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'filename': image_path.name,
                    'format': img.format,
                    'size': img.size,
                    'mode': img.mode,
                    'file_size': image_path.stat().st_size
                }
        except Exception as e:
            self.logger.error(f"Error getting image info for {image_path.name}: {e}")
            return {
                'filename': image_path.name,
                'error': str(e)
            }
