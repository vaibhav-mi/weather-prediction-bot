"""
Flask REST API for Weather Bot
Provides endpoints for predictions, history, and system status
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from datetime import datetime, timedelta
import time
import json
import logging
from functools import wraps
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from config.config import API_CONFIG, WEATHER_CATEGORIES, MODELS_DIR
from scripts.database import get_database
from scripts import key_manager

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = API_CONFIG['max_content_length']
app.config['UPLOAD_FOLDER'] = Path(__file__).resolve().parent.parent / 'data' / 'uploads'
app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)

# Enable CORS
CORS(app, origins=API_CONFIG['cors_origins'])

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize model and preprocessor (will be loaded on first request)
model = None
preprocessor = None
_preprocess_fn = None
db = get_database()


def load_model():
    """Load the trained model"""
    global model
    global preprocessor, _preprocess_fn
    if model is None:
        logger.info("Loading model...")
        # Import heavy modules lazily to avoid import-time failures
        try:
            from scripts.train_model import WeatherModel
            from scripts.preprocessor import ImagePreprocessor, preprocess_image_for_prediction
        except ModuleNotFoundError as exc:
            if exc.name and exc.name.startswith('tensorflow'):
                logger.error("TensorFlow import failed in interpreter: %s", sys.executable)
                raise RuntimeError(
                    "TensorFlow is not available in the Python interpreter running this API. "
                    f"Current interpreter: {sys.executable}. "
                    "Start the backend with weather-bot-backend/.venv/Scripts/python.exe "
                    "or run weather-bot-backend/start_backend.ps1, "
                    "or install the backend requirements into the active interpreter."
                ) from exc
            raise
        except ImportError as exc:
            logger.exception("TensorFlow or a backend dependency failed to import")
            raise RuntimeError(
                "The backend virtual environment was found, but TensorFlow failed to import correctly. "
                f"Current interpreter: {sys.executable}. "
                f"Import error: {exc}. "
                "Repair the backend environment with "
                "\"weather-bot-backend/.venv/Scripts/python.exe -m pip install --upgrade --force-reinstall tensorflow==2.18.0\" "
                "and then restart the API with weather-bot-backend/start_backend.ps1."
            ) from exc

        model_instance = WeatherModel()

        # Find latest model file
        saved_models_dir = MODELS_DIR / 'saved_models'
        model_files = list(saved_models_dir.glob('*.h5'))

        if not model_files:
            logger.error("No trained model found!")
            raise FileNotFoundError("No trained model found. Please train a model first.")

        # Load most recent model
        latest_model = max(model_files, key=lambda p: p.stat().st_mtime)
        model_instance.load_model(str(latest_model))
        logger.info(f"Model loaded: {latest_model.name}")

        model = model_instance
        preprocessor = ImagePreprocessor()
        _preprocess_fn = preprocess_image_for_prediction


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in API_CONFIG['allowed_extensions']


def error_response(message, status_code=400):
    """Create error response"""
    return jsonify({
        'success': False,
        'error': message,
        'timestamp': datetime.now().isoformat()
    }), status_code


def success_response(data, message=None):
    """Create success response"""
    response = {
        'success': True,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }
    if message:
        response['message'] = message
    return jsonify(response)


# Rate limiting decorator (simple implementation)
request_counts = {}

def rate_limit(max_requests=100, window_seconds=3600):
    """Simple rate limiting decorator"""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            client_ip = request.remote_addr
            current_time = time.time()
            
            # Clean old entries
            cutoff_time = current_time - window_seconds
            request_counts[client_ip] = [
                req_time for req_time in request_counts.get(client_ip, [])
                if req_time > cutoff_time
            ]
            
            # Check rate limit
            if len(request_counts.get(client_ip, [])) >= max_requests:
                return error_response(
                    f"Rate limit exceeded. Max {max_requests} requests per hour.",
                    429
                )
            
            # Add current request
            request_counts.setdefault(client_ip, []).append(current_time)
            
            return f(*args, **kwargs)
        return wrapped
    return decorator


def require_api_key(f):
    """Decorator to require an API key via `X-API-KEY` header or `api_key` query param.

    If `API_CONFIG['api_keys']` is empty, the check is disabled (useful for local/dev).
    """
    @wraps(f)
    def wrapped(*args, **kwargs):
        # If API keys configured via API_CONFIG (legacy), migrate them into key store
        env_keys = API_CONFIG.get('api_keys', [])
        if env_keys:
            # join into CSV and migrate
            key_manager.migrate_from_env(','.join(env_keys))

        # If no keys are configured and the key store is empty, treat API as open for local/dev use
        try:
            existing_keys = key_manager.list_keys()
        except Exception:
            existing_keys = []

        if not env_keys and not existing_keys:
            # No API keys present — skip authentication
            return f(*args, **kwargs)

        # First try header, then query param
        api_key = request.headers.get('X-API-KEY') or request.args.get('api_key')

        if not api_key:
            return error_response('Unauthorized: missing API key', 401)

        ok, key_id = key_manager.verify_key(api_key)
        if not ok:
            return error_response('Unauthorized: invalid API key', 401)

        # attach key id to request context if needed
        request.api_key_id = key_id
        return f(*args, **kwargs)
    return wrapped


# ============== API ENDPOINTS ==============

@app.route('/')
def index():
    """API root endpoint"""
    return jsonify({
        'name': 'Weather Bot API',
        'version': '1.0.0',
        'status': 'operational',
        'endpoints': {
            'POST /api/predict': 'Upload image for weather prediction',
            'GET /api/predictions': 'Get prediction history',
            'GET /api/predictions/latest': 'Get latest prediction',
            'GET /api/predictions/stats': 'Get prediction statistics',
            'GET /api/status': 'Get system health status',
            'GET /api/categories': 'Get weather categories'
        }
    })


@app.route('/api/predict', methods=['POST'])
@rate_limit(max_requests=50, window_seconds=3600)
@require_api_key
def predict():
    """
    Predict weather from uploaded image
    
    Request:
        POST /api/predict
        Form data: image file
        Optional: location (string)
    
    Response:
        {
            "success": true,
            "data": {
                "weather": "sunny",
                "confidence": 0.95,
                "all_predictions": {...},
                "processing_time": 1.23,
                "timestamp": "2024-01-01T12:00:00"
            }
        }
    """
    try:
        # Check if model is loaded
        if model is None:
            load_model()
        
        # Check if image file is present. If not, allow JSON {"location": "..."} to trigger scraping
        if 'image' in request.files:
            file = request.files['image']

            if file.filename == '':
                return error_response("No file selected")

            if not allowed_file(file.filename):
                return error_response(
                    f"Invalid file type. Allowed: {', '.join(API_CONFIG['allowed_extensions'])}"
                )

            # Get optional parameters
            location = request.form.get('location', 'Unknown')

            # Save uploaded file
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            save_filename = f"{timestamp}_{filename}"
            filepath = app.config['UPLOAD_FOLDER'] / save_filename
            file.save(str(filepath))

            logger.info(f"Image uploaded: {save_filename}")
        else:
            # No uploaded file — try JSON body with a location to scrape an image
            if request.is_json:
                body = request.get_json() or {}
                location = body.get('location', 'Unknown')
            else:
                return error_response("No image file provided")

            # Attempt to find a matching source from scraper config
            try:
                from config.config import SCRAPER_CONFIG
                from scripts.scraper import WeatherImageScraper
            except Exception:
                return error_response("Scraper not available on server", 500)

            sources = SCRAPER_CONFIG.get('image_sources', [])
            matched = [s for s in sources if location and location.lower() in s.get('name', '').lower()]
            source = matched[0] if matched else (sources[0] if sources else None)

            if not source:
                return error_response("No image sources configured", 500)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            save_filename = f"{source.get('name', 'source')}_{timestamp}.jpg"
            filepath = app.config['UPLOAD_FOLDER'] / save_filename

            scraper = WeatherImageScraper()
            try:
                success = scraper.scrape_and_download(
                    source['url'],
                    filepath,
                    use_selenium=False,
                    css_selector=source.get('css_selector')
                )
            finally:
                try:
                    scraper.close()
                except Exception:
                    pass

            if not success:
                return error_response("Failed to scrape image for prediction", 500)

            logger.info(f"Image scraped: {save_filename}")
        
        # Start timing
        start_time = time.time()
        
        # Preprocess image using lazy-loaded function (set by load_model)
        if _preprocess_fn is None:
            from scripts.preprocessor import preprocess_image_for_prediction as _pre_fn
            preprocessed_image = _pre_fn(filepath)
        else:
            preprocessed_image = _preprocess_fn(filepath)
        
        # Make prediction
        result = model.predict(preprocessed_image)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Add metadata
        result['processing_time'] = processing_time
        result['timestamp'] = datetime.now().isoformat()
        result['location'] = location
        result['image_path'] = str(filepath)
        
        # Save to database
        db.insert_prediction(
            image_path=str(filepath),
            predicted_weather=result['weather'],
            confidence=result['confidence'],
            all_predictions=result['all_predictions'],
            location=location,
            processing_time=processing_time
        )
        
        logger.info(f"Prediction: {result['weather']} ({result['confidence']:.2%})")
        
        return success_response(result)
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return error_response(f"Prediction failed: {str(e)}", 500)


@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    # Protected endpoint
    @require_api_key
    def inner_get_predictions():
        return _get_predictions()

    # Allow wrapper to use rate limiting or other decorators if needed
    return inner_get_predictions()


def _get_predictions():
    """
    Get prediction history
    
    Query parameters:
        limit (int): Number of records (default: 100)
        location (str): Filter by location
        days (int): Number of days to look back
    
    Response:
        {
            "success": true,
            "data": {
                "predictions": [...],
                "count": 10
            }
        }
    """
    try:
        # Get query parameters
        limit = request.args.get('limit', 100, type=int)
        location = request.args.get('location')
        days = request.args.get('days', type=int)

        # Calculate date range
        start_date = None
        if days:
            start_date = datetime.now() - timedelta(days=days)

        # Get predictions from database
        predictions = db.get_predictions(
            limit=limit,
            location=location,
            start_date=start_date
        )

        return success_response({
            'predictions': predictions,
            'count': len(predictions)
        })

    except Exception as e:
        logger.error(f"Error getting predictions: {e}")
        return error_response(f"Failed to get predictions: {str(e)}", 500)


@app.route('/api/predictions/latest', methods=['GET'])
@require_api_key
def get_latest_prediction():
    """
    Get the most recent prediction
    
    Query parameters:
        location (str): Filter by location (optional)
    
    Response:
        {
            "success": true,
            "data": {...}
        }
    """
    try:
        location = request.args.get('location')
        
        prediction = db.get_latest_prediction(location=location)
        
        if not prediction:
            return error_response("No predictions found", 404)
        
        return success_response(prediction)
        
    except Exception as e:
        logger.error(f"Error getting latest prediction: {e}")
        return error_response(f"Failed to get latest prediction: {str(e)}", 500)


@app.route('/api/predictions/stats', methods=['GET'])
@require_api_key
def get_prediction_stats():
    """
    Get prediction statistics
    
    Query parameters:
        days (int): Number of days to analyze (default: 7)
    
    Response:
        {
            "success": true,
            "data": {
                "total_predictions": 100,
                "by_weather": {...}
            }
        }
    """
    try:
        days = request.args.get('days', 7, type=int)
        
        stats = db.get_prediction_stats(days=days)
        
        return success_response(stats)
        
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return error_response(f"Failed to get statistics: {str(e)}", 500)


@app.route('/api/status', methods=['GET'])
@require_api_key
def get_status():
    """
    Get system health status
    
    Response:
        {
            "success": true,
            "data": {
                "status": "healthy",
                "model_loaded": true,
                "recent_predictions": 10,
                "recent_errors": 0,
                "uptime": "2h 34m"
            }
        }
    """
    try:
        health = db.get_system_health()
        
        # Add model status
        health['model_loaded'] = model is not None
        
        if model is not None:
            health['model_info'] = {
                'base_model': model.model_name,
                'num_classes': model.num_classes
            }
        
        return success_response(health)
        
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return error_response(f"Failed to get status: {str(e)}", 500)


@app.route('/api/categories', methods=['GET'])
def get_categories():
    """
    Get available weather categories
    
    Response:
        {
            "success": true,
            "data": {
                "categories": ["sunny", "cloudy", "rainy", "foggy", "snowy"],
                "count": 5
            }
        }
    """
    return success_response({
        'categories': WEATHER_CATEGORIES,
        'count': len(WEATHER_CATEGORIES)
    })


@app.route('/swagger.json')
def swagger_json():
        spec_path = Path(__file__).parent / 'openapi.json'
        if not spec_path.exists():
                return jsonify({"error": "OpenAPI spec not found"}), 404
        with open(spec_path, 'r', encoding='utf-8') as f:
                spec = json.load(f)
        return jsonify(spec)


@app.route('/api-docs')
def swagger_ui():
        html = '''<!DOCTYPE html>
<html>
    <head>
        <meta charset="utf-8" />
        <title>Weather Bot API Docs</title>
        <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@4/swagger-ui.css" />
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://unpkg.com/swagger-ui-dist@4/swagger-ui-bundle.js"></script>
        <script>
            window.onload = function() {
                SwaggerUIBundle({
                    url: '/swagger.json',
                    dom_id: '#swagger-ui',
                    presets: [SwaggerUIBundle.presets.apis],
                    layout: 'BaseLayout'
                });
            };
        </script>
    </body>
</html>'''
        return html, 200, {'Content-Type': 'text/html'}


# ============== ERROR HANDLERS ==============

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return error_response("Endpoint not found", 404)


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return error_response("Internal server error", 500)


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors"""
    max_size_mb = API_CONFIG['max_content_length'] / (1024 * 1024)
    return error_response(f"File too large. Maximum size: {max_size_mb}MB", 413)


# ============== STARTUP ==============

if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info("Weather Bot API Starting...")
    logger.info("=" * 50)
    logger.info(f"Python executable: {sys.executable}")
    
    # Skip loading the heavy ML model at startup to avoid native library
    # compatibility issues in developer environments. The model will be
    # loaded lazily on the first prediction request via `load_model()`.
    logger.info("Skipping model load on startup; model will load on first prediction request")
    
    # Start server
    logger.info(f"Starting server on {API_CONFIG['host']}:{API_CONFIG['port']}")
    logger.info(f"Debug mode: {API_CONFIG['debug']}")
    logger.info("=" * 50)
    
    app.run(
        host=API_CONFIG['host'],
        port=API_CONFIG['port'],
        debug=API_CONFIG['debug']
    )
