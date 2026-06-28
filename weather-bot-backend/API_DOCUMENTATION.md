# Weather Bot API Documentation

Complete REST API reference for the Weather Bot backend.

## Base URL

```
http://localhost:5000
```

## Authentication

Currently, no authentication is required. For production, consider adding API keys or JWT tokens.

## Rate Limiting

- **Limit**: 100 requests per hour per IP address
- **Response on exceed**: 429 Too Many Requests

## Response Format

All responses follow this format:

**Success Response:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Optional message",
  "timestamp": "2024-01-01T12:00:00"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Error message",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Endpoints

### 1. Root Endpoint

Get API information and available endpoints.

**Request:**
```
GET /
```

**Response:**
```json
{
  "name": "Weather Bot API",
  "version": "1.0.0",
  "status": "operational",
  "endpoints": { ... }
}
```

---

### 2. Predict Weather

Upload an image to get weather prediction.

**Request:**
```
POST /api/predict
```

**Headers:**
```
Content-Type: multipart/form-data
```

**Form Data:**
- `image` (required): Image file (PNG, JPG, JPEG)
- `location` (optional): Location name

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/predict \
  -F "image=@/path/to/image.jpg" \
  -F "location=New York"
```

**Python Example:**
```python
import requests

url = "http://localhost:5000/api/predict"
files = {"image": open("image.jpg", "rb")}
data = {"location": "New York"}

response = requests.post(url, files=files, data=data)
print(response.json())
```

**Success Response (200):**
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
      "foggy": 0.005,
      "snowy": 0.005
    },
    "processing_time": 1.23,
    "timestamp": "2024-01-01T12:00:00",
    "location": "New York",
    "image_path": "/path/to/saved/image.jpg"
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

**Error Responses:**
- `400 Bad Request`: No image provided or invalid file type
- `413 Payload Too Large`: Image exceeds 16MB
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Prediction failed

---

### 3. Get Predictions History

Retrieve past weather predictions.

**Request:**
```
GET /api/predictions
```

**Query Parameters:**
- `limit` (optional): Number of records to return (default: 100)
- `location` (optional): Filter by location name
- `days` (optional): Number of days to look back

**Examples:**

Get last 10 predictions:
```bash
curl "http://localhost:5000/api/predictions?limit=10"
```

Get predictions for New York:
```bash
curl "http://localhost:5000/api/predictions?location=New%20York"
```

Get predictions from last 7 days:
```bash
curl "http://localhost:5000/api/predictions?days=7"
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "predictions": [
      {
        "id": 123,
        "timestamp": "2024-01-01T12:00:00",
        "image_path": "/path/to/image.jpg",
        "predicted_weather": "sunny",
        "confidence": 0.95,
        "all_predictions": { ... },
        "location": "New York",
        "model_version": "MobileNetV2",
        "processing_time": 1.23
      },
      ...
    ],
    "count": 10
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

---

### 4. Get Latest Prediction

Get the most recent weather prediction.

**Request:**
```
GET /api/predictions/latest
```

**Query Parameters:**
- `location` (optional): Filter by location

**Examples:**

Get latest prediction for any location:
```bash
curl "http://localhost:5000/api/predictions/latest"
```

Get latest for specific location:
```bash
curl "http://localhost:5000/api/predictions/latest?location=London"
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 123,
    "timestamp": "2024-01-01T12:00:00",
    "predicted_weather": "sunny",
    "confidence": 0.95,
    "all_predictions": { ... },
    "location": "London",
    ...
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

**Error Response:**
- `404 Not Found`: No predictions found

---

### 5. Get Prediction Statistics

Get statistics about predictions over a time period.

**Request:**
```
GET /api/predictions/stats
```

**Query Parameters:**
- `days` (optional): Number of days to analyze (default: 7)

**Example:**

Get stats for last 30 days:
```bash
curl "http://localhost:5000/api/predictions/stats?days=30"
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "total_predictions": 100,
    "by_weather": {
      "sunny": {
        "count": 45,
        "avg_confidence": 0.92
      },
      "cloudy": {
        "count": 30,
        "avg_confidence": 0.88
      },
      "rainy": {
        "count": 15,
        "avg_confidence": 0.85
      },
      "foggy": {
        "count": 7,
        "avg_confidence": 0.79
      },
      "snowy": {
        "count": 3,
        "avg_confidence": 0.91
      }
    }
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

---

### 6. Get System Status

Get system health and operational status.

**Request:**
```
GET /api/status
```

**Example:**
```bash
curl "http://localhost:5000/api/status"
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "model_loaded": true,
    "model_info": {
      "base_model": "MobileNetV2",
      "num_classes": 5
    },
    "recent_predictions": 10,
    "recent_errors": 0,
    "scraping_success_rate": 0.95,
    "timestamp": "2024-01-01T12:00:00"
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

**Status Values:**
- `healthy`: System operating normally
- `degraded`: System has recent errors but still functional

---

### 7. Get Weather Categories

Get list of supported weather categories.

**Request:**
```
GET /api/categories
```

**Example:**
```bash
curl "http://localhost:5000/api/categories"
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "categories": [
      "sunny",
      "cloudy",
      "rainy",
      "foggy",
      "snowy"
    ],
    "count": 5
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Error Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid request parameters |
| 404 | Not Found | Resource not found |
| 413 | Payload Too Large | File size exceeds limit |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error occurred |

---

## HTTP Status Code Examples

**400 Bad Request:**
```json
{
  "success": false,
  "error": "No image file provided",
  "timestamp": "2024-01-01T12:00:00"
}
```

**404 Not Found:**
```json
{
  "success": false,
  "error": "No predictions found",
  "timestamp": "2024-01-01T12:00:00"
}
```

**429 Too Many Requests:**
```json
{
  "success": false,
  "error": "Rate limit exceeded. Max 100 requests per hour.",
  "timestamp": "2024-01-01T12:00:00"
}
```

**500 Internal Server Error:**
```json
{
  "success": false,
  "error": "Prediction failed: Model not loaded",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Integration Examples

### JavaScript (Fetch API)

```javascript
// Predict weather from image
async function predictWeather(imageFile, location) {
  const formData = new FormData();
  formData.append('image', imageFile);
  formData.append('location', location);
  
  const response = await fetch('http://localhost:5000/api/predict', {
    method: 'POST',
    body: formData
  });
  
  const data = await response.json();
  return data;
}

// Get predictions history
async function getPredictions(limit = 10) {
  const response = await fetch(
    `http://localhost:5000/api/predictions?limit=${limit}`
  );
  const data = await response.json();
  return data;
}
```

### Python (Requests)

```python
import requests

# Predict weather
def predict_weather(image_path, location):
    url = "http://localhost:5000/api/predict"
    files = {"image": open(image_path, "rb")}
    data = {"location": location}
    
    response = requests.post(url, files=files, data=data)
    return response.json()

# Get predictions
def get_predictions(limit=10):
    url = f"http://localhost:5000/api/predictions?limit={limit}"
    response = requests.get(url)
    return response.json()

# Get system status
def get_status():
    url = "http://localhost:5000/api/status"
    response = requests.get(url)
    return response.json()
```

### cURL Examples

```bash
# Upload and predict
curl -X POST http://localhost:5000/api/predict \
  -F "image=@image.jpg" \
  -F "location=Paris"

# Get last 20 predictions
curl "http://localhost:5000/api/predictions?limit=20"

# Get latest prediction
curl "http://localhost:5000/api/predictions/latest"

# Get 30-day statistics
curl "http://localhost:5000/api/predictions/stats?days=30"

# Check system health
curl "http://localhost:5000/api/status"

# Get weather categories
curl "http://localhost:5000/api/categories"
```

---

## Testing with Postman

1. **Import Collection**: Create a new collection in Postman
2. **Set Base URL**: `http://localhost:5000`
3. **Test Predict Endpoint**:
   - Method: POST
   - URL: `/api/predict`
   - Body: form-data
   - Add file field: `image`
   - Add text field: `location`

---

## WebSocket Support (Future)

Currently, the API uses HTTP REST. WebSocket support for real-time updates is planned for future versions.

---

## CORS Configuration

By default, CORS is enabled for all origins (`*`). For production:

1. Edit `config/config.py`
2. Set `API_CONFIG['cors_origins']` to specific domains:
   ```python
   'cors_origins': 'https://your-frontend-domain.com'
   ```

---

## API Versioning

Current version: `v1.0.0`

Future updates will maintain backward compatibility. Breaking changes will be released as new major versions.

---

## Support

For issues or questions about the API:
1. Check this documentation
2. Review the main README.md
3. Check logs: `logs/weather_bot.log`
