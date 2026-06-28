# Weather Bot Backend - Complete Setup Guide

An intelligent autonomous bot that analyzes location images using deep learning to predict weather conditions without relying on traditional weather APIs.

## 🌟 Features

- **Machine Learning Pipeline**: CNN model with transfer learning (MobileNetV2/ResNet)
- **Automated Web Scraping**: Collects images from weather websites
- **REST API**: Flask-based API for frontend integration
- **Automated Scheduling**: Runs predictions at configurable intervals
- **Database Logging**: Tracks all predictions and system events
- **Real-time Predictions**: Processes images in < 2 seconds

## 📁 Project Structure

```
weather-bot-backend/
├── api/
│   └── app.py                 # Flask REST API
├── config/
│   └── config.py              # All configuration settings
├── scripts/
│   ├── preprocessor.py        # Image preprocessing
│   ├── train_model.py         # Model training
│   ├── scraper.py            # Web scraping
│   ├── database.py           # Database operations
│   └── scheduler.py          # Automated scheduling
├── models/
│   ├── saved_models/         # Trained model files
│   └── checkpoints/          # Training checkpoints
├── data/
│   ├── raw/                  # Downloaded images
│   ├── processed/            # Preprocessed images
│   ├── train/                # Training data
│   ├── validation/           # Validation data
│   └── test/                 # Test data
├── logs/                      # Application logs
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🚀 Quick Start

### Step 1: Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- ChromeDriver (for web scraping)
- 4GB RAM minimum (8GB recommended for training)
- GPU optional (speeds up training)

### Step 2: Installation

```bash
# Clone or download the project
cd weather-bot-backend

# Create project virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, prefer the provided setup script so packages install into the project-local `.venv` instead of the Microsoft Store Python package directory:

```powershell
.\setup_backend.ps1
```

# Install ChromeDriver (for web scraping)
# On Ubuntu/Debian:
sudo apt-get install chromium-chromedriver
# On macOS:
brew install chromedriver
# On Windows: Download from https://chromedriver.chromium.org/
```

### Step 3: Download Training Data

**Option A: Use Kaggle Dataset (Recommended for beginners)**

1. Go to Kaggle: https://www.kaggle.com/datasets/pratik2901/multiclass-weather-dataset
2. Download the dataset
3. Extract and organize in this structure:

```
data/
├── train/
│   ├── sunny/      (200+ images)
│   ├── cloudy/     (200+ images)
│   ├── rainy/      (200+ images)
│   ├── foggy/      (200+ images)
│   └── snowy/      (200+ images)
├── validation/
│   ├── sunny/
│   ├── cloudy/
│   ├── rainy/
│   ├── foggy/
│   └── snowy/
└── test/
    ├── sunny/
    ├── cloudy/
    ├── rainy/
    ├── foggy/
    └── snowy/
```

**Option B: Collect Your Own Data**

Use the provided scraper (see "Web Scraping" section below)

### Step 4: Configure Settings

Edit `config/config.py` to customize:

```python
# Model settings
MODEL_CONFIG = {
    'base_model': 'MobileNetV2',  # or 'ResNet50'
    'epochs': 30,
    'batch_size': 32,
    # ... other settings
}

# Image sources for scraping
SCRAPER_CONFIG = {
    'image_sources': [
        {'name': 'NewYork', 'url': 'https://your-webcam-url.com'},
        # Add more sources
    ]
}
```

### Step 5: Train the Model

```bash
python scripts/train_model.py
```

This will:
- Load training data from `data/train/`
- Train CNN model with transfer learning
- Save trained model to `models/saved_models/`
- Display training progress and metrics

**Training time**: 20-60 minutes depending on your hardware

**Expected accuracy**: 70-85% on test data

### Step 6: Start the API Server

```bash
python api/app.py
```

The API will start on `http://localhost:5000`

### Step 7: (Optional) Start Automated Scheduler

```bash
python scripts/scheduler.py
```

This enables autonomous operation:
- Scrapes images every hour (configurable)
- Makes predictions automatically
- Logs all activities
- Runs cleanup daily

## 📖 Usage Guide

### Making Predictions via API

**Upload an image for prediction:**

```bash
curl -X POST http://localhost:5000/api/predict \
  -F "image=@path/to/image.jpg" \
  -F "location=CityName"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "weather": "sunny",
    "confidence": 0.95,
    "all_predictions": {
      "sunny": 0.95,
      "cloudy": 0.03,
      "rainy": 0.01,
      "foggy": 0.01,
      "snowy": 0.00
    },
    "processing_time": 1.23,
    "timestamp": "2024-01-01T12:00:00"
  }
}
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/api/predict` | POST | Upload image for prediction |
| `/api/predictions` | GET | Get prediction history |
| `/api/predictions/latest` | GET | Get latest prediction |
| `/api/predictions/stats` | GET | Get statistics |
| `/api/status` | GET | System health status |
| `/api/categories` | GET | Weather categories |

**Example: Get prediction history**

```bash
curl http://localhost:5000/api/predictions?limit=10&days=7
```

**Example: Get system status**

```bash
curl http://localhost:5000/api/status
```

### Using Python Scripts Directly

**Make a prediction:**

```python
from scripts.preprocessor import preprocess_image_for_prediction
from scripts.train_model import WeatherModel

# Load model
model = WeatherModel()
model.load_model('models/saved_models/weather_model_final.h5')

# Preprocess and predict
image = preprocess_image_for_prediction('path/to/image.jpg')
result = model.predict(image)

print(f"Weather: {result['weather']}")
print(f"Confidence: {result['confidence']:.2%}")
```

**Scrape images:**

```python
from scripts.scraper import WeatherImageScraper

sources = [
    {'name': 'London', 'url': 'https://webcam-url.com/london'}
]

with WeatherImageScraper() as scraper:
    images = scraper.scrape_multiple_sources(sources)

print(f"Downloaded {len(images)} images")
```

## 🔧 Configuration

### Key Configuration Options

**config/config.py**

```python
# Weather categories
WEATHER_CATEGORIES = ['sunny', 'cloudy', 'rainy', 'foggy', 'snowy']

# Model settings
MODEL_CONFIG = {
    'base_model': 'MobileNetV2',  # MobileNetV2, ResNet50, EfficientNetB0
    'learning_rate': 0.001,
    'batch_size': 32,
    'epochs': 30,
    'min_accuracy_threshold': 0.70
}

# Scraper settings
SCRAPER_CONFIG = {
    'request_delay': 2,  # seconds between requests
    'timeout': 30,
    'max_retries': 3,
    'image_sources': [
        # Add your webcam URLs here
    ]
}

# Scheduler settings
SCHEDULER_CONFIG = {
    'enabled': True,
    'scrape_interval_minutes': 60,  # Run every hour
    'timezone': 'UTC'
}

# API settings
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': True,
    'max_content_length': 16 * 1024 * 1024  # 16MB
}
```

## 🧪 Testing

### Test Image Preprocessing

```python
python scripts/preprocessor.py
```

### Test Database Operations

```python
python scripts/database.py
```

### Test Model Prediction

```python
from scripts.train_model import WeatherModel
from scripts.preprocessor import preprocess_image_for_prediction

model = WeatherModel()
model.load_model('models/saved_models/your_model.h5')

image = preprocess_image_for_prediction('test_image.jpg')
result = model.predict(image)
print(result)
```

## 📊 Model Training Tips

### Improving Accuracy

1. **More Data**: Collect 500+ images per category
2. **Data Quality**: Ensure clear, diverse images
3. **Balance Dataset**: Equal images per category
4. **Data Augmentation**: Already enabled in config
5. **Fine-tuning**: Run `model.fine_tune()` after initial training
6. **Try Different Models**: ResNet50 or EfficientNetB0

### Training on Google Colab (Free GPU)

1. Upload this project to Google Drive
2. Open Google Colab: https://colab.research.google.com
3. Mount Drive and navigate to project
4. Change runtime to GPU (Runtime → Change runtime type → GPU)
5. Run training script

```python
# In Colab
!pip install -r requirements.txt
!python scripts/train_model.py
```

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'tensorflow'`
```bash
pip install tensorflow
```

**Issue**: ChromeDriver version mismatch
```bash
# Check Chrome version: chrome://version
# Download matching ChromeDriver from:
# https://chromedriver.chromium.org/downloads
```

**Issue**: Out of memory during training
```python
# In config.py, reduce batch size:
MODEL_CONFIG['batch_size'] = 16  # or 8
```

**Issue**: Model accuracy too low
- Collect more training data (500+ images per category)
- Check data quality and balance
- Try different base model (ResNet50)
- Increase training epochs

**Issue**: API returns "No trained model found"
```bash
# Train a model first:
python scripts/train_model.py
```

**Issue**: Scraper not working
- Check if ChromeDriver is installed and in PATH
- Verify website URLs are correct
- Some sites may block scraping (check robots.txt)

## 🚀 Deployment

### Local Deployment

The backend is ready to run locally. Just follow the Quick Start guide.

### Cloud Deployment (AWS/GCP/Azure)

1. **Prepare for deployment:**
   ```bash
   # Collect all files
   # Ensure trained model is in models/saved_models/
   ```

2. **Deploy to cloud server:**
   ```bash
   # Install dependencies on server
   pip install -r requirements.txt
   
   # Set production config
   # In config.py, set debug=False
   
   # Run with production server (gunicorn)
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 api.app:app
   ```

3. **Setup scheduler as system service:**
   ```bash
   # Create systemd service file
   sudo nano /etc/systemd/system/weather-bot.service
   ```

   ```ini
   [Unit]
   Description=Weather Bot Scheduler
   After=network.target

   [Service]
   User=your-user
   WorkingDirectory=/path/to/weather-bot-backend
   ExecStart=/path/to/venv/bin/python scripts/scheduler.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   # Enable and start service
   sudo systemctl enable weather-bot
   sudo systemctl start weather-bot
   ```

### Docker Deployment (Advanced)

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    chromium-chromedriver \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose API port
EXPOSE 5000

# Run API
CMD ["python", "api/app.py"]
```

Build and run:
```bash
docker build -t weather-bot .
docker run -p 5000:5000 -v $(pwd)/models:/app/models weather-bot
```

## 📝 Logging

Logs are stored in `logs/` directory:
- `weather_bot.log`: Main application log
- `tensorboard/`: TensorBoard training logs

**View logs:**
```bash
tail -f logs/weather_bot.log
```

**View TensorBoard (during training):**
```bash
tensorboard --logdir=logs/tensorboard
# Open: http://localhost:6006
```

## 🤝 Contributing

This is a learning project! Feel free to:
- Add new features
- Improve model accuracy
- Add more weather categories
- Enhance the API
- Create better documentation

## 📄 License

This project is for educational purposes.

## 🆘 Support

If you encounter issues:
1. Check this README thoroughly
2. Review logs in `logs/weather_bot.log`
3. Verify all dependencies are installed
4. Check configuration in `config/config.py`

## 🎓 Learning Resources

- TensorFlow: https://www.tensorflow.org/tutorials
- Flask: https://flask.palletsprojects.com/
- Selenium: https://selenium-python.readthedocs.io/
- Computer Vision: https://opencv.org/

## ✅ Checklist

Before running in production:

- [ ] Model trained with >70% accuracy
- [ ] API tested with sample images
- [ ] Database initialized
- [ ] Image sources configured
- [ ] Logs directory writable
- [ ] ChromeDriver installed
- [ ] All dependencies installed
- [ ] Configuration reviewed
- [ ] Backup strategy in place
- [ ] Error handling tested

---

**Ready to predict weather! 🌦️**

Start with: `python api/app.py`
