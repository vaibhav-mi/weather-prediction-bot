"""
Configuration file for Weather Bot Backend
All settings in one place for easy customization
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env (if present)
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'
LOGS_DIR = BASE_DIR / 'logs'

# Weather categories
WEATHER_CATEGORIES = ['sunny', 'cloudy', 'rainy', 'foggy', 'snowy']
NUM_CLASSES = len(WEATHER_CATEGORIES)

# Model settings
MODEL_CONFIG = {
    'input_shape': (224, 224, 3),
    'base_model': 'MobileNetV2',  # Options: 'MobileNetV2', 'ResNet50', 'EfficientNetB0'
    'learning_rate': 0.001,
    'batch_size': 32,
    'epochs': 30,
    'validation_split': 0.15,
    'test_split': 0.15,
    'dropout_rate': 0.5,
    'min_accuracy_threshold': 0.70
}

# Image processing settings
IMAGE_CONFIG = {
    'target_size': (224, 224),
    'supported_formats': ['.jpg', '.jpeg', '.png', '.bmp'],
    'max_file_size_mb': 10,
    'normalize': True,  # Scale to 0-1
    'color_mode': 'rgb'
}

# Data augmentation settings
AUGMENTATION_CONFIG = {
    'rotation_range': 20,
    'width_shift_range': 0.2,
    'height_shift_range': 0.2,
    'horizontal_flip': True,
    'zoom_range': 0.2,
    'fill_mode': 'nearest',
    'brightness_range': [0.8, 1.2]
}

# Web scraping settings
SCRAPER_CONFIG = {
    'user_agents': [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    ],
    'request_delay': 3,  # Be respectful, wait 3 seconds
    'timeout': 30,
    'max_retries': 3,
    'headless': True,
    
    'image_sources': [
        # US Cities
        {'name': 'NYC_TimesSquare', 'url': 'https://www.earthcam.com/usa/newyork/timessquare/?cam=tsrobo1'},
        {'name': 'Chicago_Navy_Pier', 'url': 'https://www.earthcam.com/usa/illinois/chicago/navypier/?cam=navypier'},
        {'name': 'Miami_Beach', 'url': 'https://www.earthcam.com/usa/florida/miamibeach/?cam=miamibeach'},
        {'name': 'LA_Hollywood', 'url': 'https://www.earthcam.com/usa/california/losangeles/hollywood/?cam=hollywood_hd'},
        
        # European Cities
        {'name': 'London_AbbeyRoad', 'url': 'https://www.earthcam.com/world/england/london/abbeyroad/?cam=abbeyroad_uk'},
        {'name': 'Paris_EiffelTower', 'url': 'https://www.earthcam.com/world/france/paris/?cam=eiffeltower'},
        {'name': 'Rome_Pantheon', 'url': 'https://www.earthcam.com/world/italy/rome/?cam=pantheon_hd'},
        {'name': 'Barcelona_Beach', 'url': 'https://www.skylinewebcams.com/en/webcam/espana/cataluna/barcelona/playa-barceloneta.html'},
        
        # Asian Cities
        {'name': 'Tokyo_Shibuya', 'url': 'https://www.earthcam.com/world/japan/tokyo/?cam=tokyo'},
        {'name': 'Dubai_Marina', 'url': 'https://www.earthcam.com/world/unitedarabemirates/dubai/?cam=dubaimarina'},
        
        # Beach/Coastal (Good for clear weather)
        {'name': 'Hawaii_Waikiki', 'url': 'https://www.earthcam.com/usa/hawaii/waikiki/?cam=waikiki'},
        {'name': 'Maldives_Resort', 'url': 'https://www.skylinewebcams.com/en/webcam/maldives/male/male.html'},
        
        # Mountain/Alpine (Good for snow/fog)
        {'name': 'Swiss_Alps', 'url': 'https://www.webcams.travel/webcam/1643479462-Weather-Zurich-Zurich'},
        {'name': 'Colorado_Skiing', 'url': 'https://www.earthcam.com/usa/colorado/vail/?cam=vail'},
    ]
}
# API settings
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': True,
    'max_content_length': 16 * 1024 * 1024,  # 16MB max file upload
    'allowed_extensions': {'png', 'jpg', 'jpeg'},
    'cors_origins': '*',  # Change in production
    # API keys for simple API-key authentication. If empty list, auth is disabled.
    # Provide keys via environment variable `WEATHER_API_KEYS` (comma-separated).
    # Example in .env: WEATHER_API_KEYS=key1,key2
    'api_keys': [k for k in os.getenv('WEATHER_API_KEYS', '').split(',') if k],
    'rate_limit': '100 per hour'
}

# Database settings
DATABASE_CONFIG = {
    'type': 'sqlite',  # Options: 'sqlite', 'postgresql'
    'sqlite_path': BASE_DIR / 'weather_bot.db',
    # For PostgreSQL:
    # 'host': 'localhost',
    # 'port': 5432,
    # 'database': 'weather_bot',
    # 'user': 'your_user',
    # 'password': 'your_password'
}

# Scheduling settings
SCHEDULER_CONFIG = {
    'enabled': True,
    'scrape_interval_minutes': 60,  # Run every hour
    'timezone': 'UTC',
    'max_instances': 1,  # Prevent overlapping jobs
    'coalesce': True,  # Combine missed runs
    'misfire_grace_time': 300  # 5 minutes grace period
}

# Logging settings
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'weather_bot.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'standard',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'root': {
        'level': 'INFO',
        'handlers': ['file', 'console']
    }
}

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
    
for subdir in ['raw', 'processed', 'train', 'validation', 'test']:
    (DATA_DIR / subdir).mkdir(parents=True, exist_ok=True)
    
for subdir in ['saved_models', 'checkpoints']:
    (MODELS_DIR / subdir).mkdir(parents=True, exist_ok=True)
