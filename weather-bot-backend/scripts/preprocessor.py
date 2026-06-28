"""
Image Preprocessing Module
Handles all image processing tasks for the weather bot
"""

import cv2
import numpy as np
from PIL import Image
import logging
from pathlib import Path
from typing import Tuple, Union, List
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.config import IMAGE_CONFIG

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """Handles image preprocessing for weather classification"""
    
    def __init__(self, target_size: Tuple[int, int] = None):
        """
        Initialize the preprocessor
        
        Args:
            target_size: Target size for images (height, width)
        """
        self.target_size = target_size or IMAGE_CONFIG['target_size']
        self.supported_formats = IMAGE_CONFIG['supported_formats']
        self.normalize = IMAGE_CONFIG['normalize']
        
    def load_image(self, image_path: Union[str, Path]) -> np.ndarray:
        """
        Load an image from file path
        
        Args:
            image_path: Path to image file
            
        Returns:
            numpy array of the image
        """
        try:
            image_path = Path(image_path)
            
            # Check if file exists
            if not image_path.exists():
                raise FileNotFoundError(f"Image not found: {image_path}")
            
            # Check file format
            if image_path.suffix.lower() not in self.supported_formats:
                raise ValueError(f"Unsupported format: {image_path.suffix}")
            
            # Load image using OpenCV
            img = cv2.imread(str(image_path))
            
            if img is None:
                # Try with PIL as fallback
                img = Image.open(image_path)
                img = np.array(img)
            
            # Convert BGR to RGB (OpenCV loads as BGR)
            if len(img.shape) == 3 and img.shape[2] == 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            return img
            
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {e}")
            raise
    
    def resize_image(self, image: np.ndarray) -> np.ndarray:
        """
        Resize image to target size
        
        Args:
            image: Input image array
            
        Returns:
            Resized image array
        """
        return cv2.resize(image, self.target_size, interpolation=cv2.INTER_AREA)
    
    def normalize_image(self, image: np.ndarray) -> np.ndarray:
        """
        Normalize pixel values to [0, 1] range
        
        Args:
            image: Input image array
            
        Returns:
            Normalized image array
        """
        return image.astype(np.float32) / 255.0
    
    def preprocess_single_image(self, image_path: Union[str, Path]) -> np.ndarray:
        """
        Complete preprocessing pipeline for a single image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image array ready for model input
        """
        try:
            # Load image
            img = self.load_image(image_path)
            
            # Resize
            img_resized = self.resize_image(img)
            
            # Normalize
            if self.normalize:
                img_normalized = self.normalize_image(img_resized)
            else:
                img_normalized = img_resized
            
            logger.info(f"Successfully preprocessed image: {image_path}")
            return img_normalized
            
        except Exception as e:
            logger.error(f"Error preprocessing image {image_path}: {e}")
            raise
    
    def preprocess_batch(self, image_paths: List[Union[str, Path]]) -> np.ndarray:
        """
        Preprocess multiple images in batch
        
        Args:
            image_paths: List of image file paths
            
        Returns:
            Batch of preprocessed images as numpy array
        """
        preprocessed_images = []
        
        for img_path in image_paths:
            try:
                img = self.preprocess_single_image(img_path)
                preprocessed_images.append(img)
            except Exception as e:
                logger.warning(f"Skipping image {img_path}: {e}")
                continue
        
        if not preprocessed_images:
            raise ValueError("No images were successfully preprocessed")
        
        return np.array(preprocessed_images)
    
    def prepare_for_model(self, image: np.ndarray) -> np.ndarray:
        """
        Prepare preprocessed image for model input (add batch dimension)
        
        Args:
            image: Preprocessed image array
            
        Returns:
            Image with batch dimension
        """
        return np.expand_dims(image, axis=0)
    
    def augment_image(self, image: np.ndarray, 
                     rotation: int = 20,
                     flip_horizontal: bool = True,
                     zoom_range: float = 0.2) -> List[np.ndarray]:
        """
        Create augmented versions of an image
        
        Args:
            image: Input image array
            rotation: Max rotation angle in degrees
            flip_horizontal: Whether to flip horizontally
            zoom_range: Zoom range for augmentation
            
        Returns:
            List of augmented images
        """
        augmented = [image]  # Original image
        
        # Rotation
        if rotation > 0:
            angle = np.random.randint(-rotation, rotation)
            center = (image.shape[1] // 2, image.shape[0] // 2)
            matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(image, matrix, (image.shape[1], image.shape[0]))
            augmented.append(rotated)
        
        # Horizontal flip
        if flip_horizontal:
            flipped = cv2.flip(image, 1)
            augmented.append(flipped)
        
        # Brightness adjustment
        brightness_factor = np.random.uniform(0.8, 1.2)
        brightened = np.clip(image * brightness_factor, 0, 1)
        augmented.append(brightened)
        
        return augmented
    
    def validate_image(self, image_path: Union[str, Path]) -> bool:
        """
        Validate if an image can be processed
        
        Args:
            image_path: Path to image file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            image_path = Path(image_path)
            
            # Check existence
            if not image_path.exists():
                return False
            
            # Check format
            if image_path.suffix.lower() not in self.supported_formats:
                return False
            
            # Check file size
            max_size = IMAGE_CONFIG['max_file_size_mb'] * 1024 * 1024
            if image_path.stat().st_size > max_size:
                return False
            
            # Try loading
            img = self.load_image(image_path)
            
            # Check dimensions
            if img.shape[0] < 32 or img.shape[1] < 32:
                return False
            
            return True
            
        except Exception:
            return False


def preprocess_image_for_prediction(image_path: Union[str, Path]) -> np.ndarray:
    """
    Quick function to preprocess a single image for prediction
    
    Args:
        image_path: Path to image file
        
    Returns:
        Preprocessed image ready for model input (with batch dimension)
    """
    preprocessor = ImagePreprocessor()
    img = preprocessor.preprocess_single_image(image_path)
    return preprocessor.prepare_for_model(img)


if __name__ == "__main__":
    # Test the preprocessor
    preprocessor = ImagePreprocessor()
    print(f"Image preprocessor initialized")
    print(f"Target size: {preprocessor.target_size}")
    print(f"Supported formats: {preprocessor.supported_formats}")
