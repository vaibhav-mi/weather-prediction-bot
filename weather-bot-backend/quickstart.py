#!/usr/bin/env python3
"""
Quick Start Script for Weather Bot Backend
Helps users get started quickly with common tasks
"""

import sys
import subprocess
from pathlib import Path


def backend_python():
    """Prefer the project virtualenv interpreter when it exists."""
    candidate = Path(".venv") / "Scripts" / "python.exe"
    return str(candidate) if candidate.exists() else sys.executable

def ensure_virtualenv():
    """Create the project virtualenv when it does not exist yet."""
    venv_python = Path(".venv") / "Scripts" / "python.exe"
    if venv_python.exists():
        return str(venv_python)

    print("Creating project virtual environment at .venv ...")
    subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
    return str(venv_python)

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def print_menu():
    """Display main menu"""
    print_header("WEATHER BOT BACKEND - QUICK START")
    print("Choose an option:\n")
    print("1. Install dependencies")
    print("2. Setup project structure")
    print("3. Train model (requires training data)")
    print("4. Start API server")
    print("5. Start scheduler (autonomous mode)")
    print("6. Test prediction on sample image")
    print("7. View system status")
    print("8. Check configuration")
    print("9. Exit")
    print()

def install_dependencies():
    """Install Python dependencies"""
    print_header("INSTALLING DEPENDENCIES")
    print("Installing packages from requirements.txt into .venv...")
    try:
        python_exe = ensure_virtualenv()
        subprocess.run([python_exe, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        subprocess.run([python_exe, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("\n✓ Dependencies installed successfully!")
    except subprocess.CalledProcessError:
        print("\n✗ Failed to install dependencies")
        print("Try: .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt")

def setup_structure():
    """Create necessary directories"""
    print_header("SETTING UP PROJECT STRUCTURE")
    
    directories = [
        'data/raw',
        'data/processed',
        'data/train/sunny',
        'data/train/cloudy',
        'data/train/rainy',
        'data/train/foggy',
        'data/train/snowy',
        'data/validation/sunny',
        'data/validation/cloudy',
        'data/validation/rainy',
        'data/validation/foggy',
        'data/validation/snowy',
        'data/test/sunny',
        'data/test/cloudy',
        'data/test/rainy',
        'data/test/foggy',
        'data/test/snowy',
        'data/uploads',
        'models/saved_models',
        'models/checkpoints',
        'logs',
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}")
    
    print("\n✓ Project structure ready!")
    print("\nNext step: Add training data to data/train/ folders")

def train_model():
    """Train the weather classification model"""
    print_header("TRAINING MODEL")
    
    # Check if training data exists
    train_dir = Path('data/train')
    if not any(train_dir.iterdir()):
        print("✗ No training data found!")
        print("\nPlease add images to:")
        print("  data/train/sunny/")
        print("  data/train/cloudy/")
        print("  data/train/rainy/")
        print("  data/train/foggy/")
        print("  data/train/snowy/")
        print("\nDownload dataset from:")
        print("  https://www.kaggle.com/datasets/pratik2901/multiclass-weather-dataset")
        return
    
    print("Starting model training...")
    print("This may take 20-60 minutes depending on your hardware.\n")
    
    try:
        subprocess.run([backend_python(), "scripts/train_model.py"], check=True)
        print("\n✓ Model training completed!")
    except subprocess.CalledProcessError:
        print("\n✗ Training failed")
    except KeyboardInterrupt:
        print("\n\nTraining interrupted by user")

def start_api():
    """Start the Flask API server"""
    print_header("STARTING API SERVER")
    
    # Check if model exists
    models_dir = Path('models/saved_models')
    if not any(models_dir.glob('*.h5')):
        print("✗ No trained model found!")
        print("\nPlease train a model first (Option 3)")
        return
    
    print("Starting API server on http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([backend_python(), "api/app.py"], check=True)
    except KeyboardInterrupt:
        print("\n\nAPI server stopped")

def start_scheduler():
    """Start the automated scheduler"""
    print_header("STARTING SCHEDULER")
    
    # Check if model exists
    models_dir = Path('models/saved_models')
    if not any(models_dir.glob('*.h5')):
        print("✗ No trained model found!")
        print("\nPlease train a model first (Option 3)")
        return
    
    print("Starting autonomous scheduler...")
    print("This will run scraping and predictions automatically")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([backend_python(), "scripts/scheduler.py"], check=True)
    except KeyboardInterrupt:
        print("\n\nScheduler stopped")

def test_prediction():
    """Test prediction on a sample image"""
    print_header("TEST PREDICTION")
    
    # Check if model exists
    models_dir = Path('models/saved_models')
    model_files = list(models_dir.glob('*.h5'))
    
    if not model_files:
        print("✗ No trained model found!")
        print("\nPlease train a model first (Option 3)")
        return
    
    # Get image path from user
    image_path = input("Enter path to test image: ").strip()
    
    if not Path(image_path).exists():
        print(f"\n✗ Image not found: {image_path}")
        return
    
    print("\nMaking prediction...")
    
    try:
        # Import here to avoid errors if dependencies not installed
        sys.path.append(str(Path.cwd()))
        from scripts.preprocessor import preprocess_image_for_prediction
        from scripts.train_model import WeatherModel
        
        # Load model
        model = WeatherModel()
        latest_model = max(model_files, key=lambda p: p.stat().st_mtime)
        model.load_model(str(latest_model))
        
        # Preprocess and predict
        image = preprocess_image_for_prediction(image_path)
        result = model.predict(image)
        
        print(f"\n{'='*40}")
        print(f"Weather: {result['weather'].upper()}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"{'='*40}\n")
        print("All predictions:")
        for weather, conf in result['all_predictions'].items():
            bar = '█' * int(conf * 50)
            print(f"  {weather:10s}: {bar} {conf:.2%}")
        
    except Exception as e:
        print(f"\n✗ Prediction failed: {e}")

def view_status():
    """View system status"""
    print_header("SYSTEM STATUS")
    
    # Check model
    models_dir = Path('models/saved_models')
    model_files = list(models_dir.glob('*.h5'))
    print(f"Trained models: {len(model_files)}")
    if model_files:
        latest = max(model_files, key=lambda p: p.stat().st_mtime)
        print(f"Latest model: {latest.name}")
    
    # Check data
    train_dir = Path('data/train')
    if train_dir.exists():
        categories = [d for d in train_dir.iterdir() if d.is_dir()]
        print(f"\nTraining data categories: {len(categories)}")
        for cat in categories:
            num_images = len(list(cat.glob('*')))
            print(f"  {cat.name}: {num_images} images")
    
    # Check database
    db_path = Path('weather_bot.db')
    if db_path.exists():
        print(f"\nDatabase: Found ({db_path.stat().st_size / 1024:.1f} KB)")
    else:
        print("\nDatabase: Not initialized")
    
    print()

def check_config():
    """Display current configuration"""
    print_header("CONFIGURATION")
    
    try:
        sys.path.append(str(Path.cwd()))
        from config.config import (
            WEATHER_CATEGORIES, MODEL_CONFIG, API_CONFIG, 
            SCHEDULER_CONFIG, SCRAPER_CONFIG
        )
        
        print("Weather Categories:")
        print(f"  {', '.join(WEATHER_CATEGORIES)}\n")
        
        print("Model Settings:")
        print(f"  Base Model: {MODEL_CONFIG['base_model']}")
        print(f"  Epochs: {MODEL_CONFIG['epochs']}")
        print(f"  Batch Size: {MODEL_CONFIG['batch_size']}\n")
        
        print("API Settings:")
        print(f"  Host: {API_CONFIG['host']}")
        print(f"  Port: {API_CONFIG['port']}")
        print(f"  Debug: {API_CONFIG['debug']}\n")
        
        print("Scheduler Settings:")
        print(f"  Enabled: {SCHEDULER_CONFIG['enabled']}")
        print(f"  Interval: {SCHEDULER_CONFIG['scrape_interval_minutes']} minutes\n")
        
        print("Image Sources:")
        sources = SCRAPER_CONFIG.get('image_sources', [])
        if sources:
            for source in sources:
                print(f"  - {source.get('name', 'Unknown')}")
        else:
            print("  (No sources configured)")
        
        print("\nEdit config/config.py to change settings")
        
    except Exception as e:
        print(f"Error reading configuration: {e}")

def main():
    """Main menu loop"""
    while True:
        print_menu()
        choice = input("Enter your choice (1-9): ").strip()
        
        if choice == '1':
            install_dependencies()
        elif choice == '2':
            setup_structure()
        elif choice == '3':
            train_model()
        elif choice == '4':
            start_api()
        elif choice == '5':
            start_scheduler()
        elif choice == '6':
            test_prediction()
        elif choice == '7':
            view_status()
        elif choice == '8':
            check_config()
        elif choice == '9':
            print("\nGoodbye! 🌦️\n")
            break
        else:
            print("\n✗ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...\n")
        sys.exit(0)
