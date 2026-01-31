# AI Face & Skin Analyzer - Backend Documentation
## Face++ Edition v7.0

Production-ready FastAPI backend for face detection, shape analysis, and personalized skincare recommendations.

---

## 📁 Project Structure

```
backend/
├── app.py                    ← Main FastAPI server (ONLY server file)
├── config.py                 ← Configuration & thresholds
├── facepp_client.py          ← Face++ API client class
├── face_shape.py             ← Face shape detection engine
├── skin_model.py             ← Skin classification & recommendations
├── image_utils.py            ← Base64 decoding & image resizing
│
├── tests/
│   ├── __init__.py
│   ├── test_backend.py       ← Unit tests
│   └── test_run.py           ← Integration tests
│
├── requirements.txt          ← Python dependencies
├── .env                      ← API keys (git ignored)
├── .gitignore                ← Git ignore rules
├── run.sh                    ← Linux/Mac startup script
├── run.bat                   ← Windows startup script
└── README.md                 ← This file
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- Face++ API credentials (get from https://www.faceplusplus.com)
- pip package manager

### 2. Setup

**Windows:**
```bash
cd backend
run.bat
```

**Linux/Mac:**
```bash
cd backend
bash run.sh
```

**Manual Setup:**
```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your Face++ credentials

# Run server
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Verify Installation

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "facepp_api": "enabled",
  "supported_skin_types": ["Oily", "Dry", "Normal", "Combination"],
  "supported_face_shapes": ["Oval", "Round", "Square", "Heart", "Long", "Diamond"],
  "version": "7.0"
}
```

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Face++ API Credentials (REQUIRED)
FACEPP_API_KEY=your-api-key-here
FACEPP_API_SECRET=your-api-secret-here

# Logging Level (INFO, DEBUG, WARNING, ERROR)
LOG_LEVEL=INFO
```

### Adjustable Thresholds (config.py)

**Face Shape Detection:**
- `FACE_LONG_RATIO`: Height/width threshold for "Long" faces (default: 1.65)
- `FACE_ROUND_RATIO`: Height/width threshold for "Round" faces (default: 1.3)

**Skin Analysis:**
- `SHINE_HIGH_THRESHOLD`: Threshold for oily skin shine (default: 0.15)
- `TEXTURE_HIGH_THRESHOLD`: Texture variance threshold for dry skin (default: 180)
- `SATURATION_DRY_THRESHOLD`: Saturation threshold for dry skin (default: 45)

**Image Processing:**
- `IMAGE_RESIZE_THRESHOLD`: Resize images larger than this (default: 800KB)
- `IMAGE_RESIZE_WIDTH`: Target width for resized images (default: 800px)
- `MAX_FILE_SIZE`: Maximum image file size (default: 2MB)

---

## 📡 API Endpoints

### GET `/`
**Root endpoint - API status**

Response:
```json
{
  "status": "online",
  "version": "7.0",
  "facepp_enabled": true,
  "features": [...]
}
```

### GET `/health`
**Health check endpoint**

Response:
```json
{
  "status": "healthy",
  "facepp_api": "enabled",
  "supported_skin_types": ["Oily", "Dry", "Normal", "Combination"],
  "supported_face_shapes": ["Oval", "Round", "Square", "Heart", "Long", "Diamond"]
}
```

### POST `/analyze`
**Main analysis endpoint**

Request:
```json
{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "enable_stability": false
}
```

Response:
```json
{
  "success": true,
  "face_analysis": {
    "face_shape": "Oval",
    "face_detected": true,
    "detection_method": "facepp",
    "landmark_count": 106,
    "attributes": {
      "age": 25,
      "gender": "Female",
      "emotion": "neutral"
    }
  },
  "skin_analysis": {
    "skin_type": "Normal",
    "confidence": 0.598,
    "probabilities": {
      "Normal": 0.598,
      "Oily": 0.178,
      "Dry": 0.142,
      "Combination": 0.082
    },
    "reasoning": [...]
  },
  "metrics": {
    "shine_percentage": 12.5,
    "texture_variance": 156.3,
    "saturation_mean": 87.2,
    "brightness": 145.6
  },
  "recommendations": {
    "skin_type": "Normal",
    "face_shape": "Oval",
    "confidence": "59.8%",
    "description": "Your skin is well-balanced...",
    "morning_routine": [...],
    "evening_routine": [...],
    "key_ingredients": [...],
    "personalized_notes": [...]
  }
}
```

---

## 🔍 Module Documentation

### config.py
Global configuration, thresholds, and constants.

Key exports:
- Face++ API settings
- Image processing thresholds
- Face shape detection thresholds
- Supported skin types and face shapes

### facepp_client.py
Face++ API integration with automatic retry and resize.

Key features:
- High-accuracy face detection (106 landmarks)
- Automatic image resize for reliability
- Graceful fallback on API errors
- Attribute extraction (age, gender, emotion)

### face_shape.py
Face shape detection from landmarks.

Supported shapes:
- **Oval**: Balanced proportions
- **Round**: Width ≈ Height, smooth edges
- **Square**: Balanced all dimensions, strong jaw
- **Heart**: Wide forehead, narrow chin
- **Long**: Height >> Width
- **Diamond**: Wide cheekbones, narrow forehead/chin

### skin_model.py
Skin feature extraction and classification.

Features extracted:
- Shine/Oiliness (specular highlights)
- Texture (Laplacian variance)
- Saturation (color intensity)
- Redness ratio
- Brightness

Skin types:
- **Oily**: Excess sebum, prone to breakouts
- **Dry**: Lacks moisture, may feel tight
- **Normal**: Well-balanced, minimal concerns
- **Combination**: Oily T-zone, dry cheeks

### image_utils.py
Image processing utilities.

Functions:
- `decode_base64_image()`: Safe base64 decoding with validation
- `resize_image_if_needed()`: Smart image resizing for API reliability

---

## 🐛 Troubleshooting

### Face++ API Returns "No Faces"

**Causes:**
- Image is tilted or cropped
- Poor lighting or low contrast
- Face is too close or too far
- Motion blur

**Solutions:**
- Auto-resize feature helps (enabled by default)
- Improve lighting
- Face camera directly
- Adjust distance/angle

### "Invalid or corrupted image data"

**Causes:**
- Base64 encoding is broken
- Image file is corrupted
- Unsupported format

**Solutions:**
- Verify base64 encoding
- Try a different image
- Use JPEG/PNG formats

### API Hanging or Timeout

**Causes:**
- Face++ API is slow/unresponsive
- Network connectivity issues
- Image is very large

**Solutions:**
- Check network connection
- Image resize helps (automatic)
- Increase timeout in config if needed

### Face Shape Always "Oval"

This was a v6.0 issue - **FIXED in v7.0**:
- ✅ Changed from `left_eyebrow_upper_midpoint` (missing) to `left_eye_top` (available)
- ✅ Removed strict landmark validation
- ✅ Added flexible prefix-based landmark matching
- ✅ Improved face shape ratios

---

## 📊 Performance

**Typical response times:**
- Face++ detection: 1-3 seconds
- OpenCV fallback: 0.5-1 second
- Skin analysis: 0.1-0.5 seconds
- Total: 2-4 seconds per request

**Resource usage:**
- RAM: ~200MB
- CPU: Low usage (OpenCV operations are optimized)
- Disk: ~2MB for models

---

## 🔐 Security

### Best Practices

1. **Credentials**: Store Face++ keys in `.env`, never in code
2. **CORS**: Configure allowed origins for production
3. **Rate Limiting**: Implement rate limiting for production
4. **Input Validation**: All inputs are validated
5. **Error Messages**: No sensitive data in error responses

### Production Deployment

Replace CORS config in `app.py`:
```python
CORSMiddleware(
    allow_origins=["https://yourdomain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["POST", "GET"],  # Specific methods
    allow_headers=["Content-Type"],
)
```

---

## 🧪 Testing

**Unit Tests:**
```bash
cd tests
python -m pytest test_backend.py -v
```

**Integration Tests:**
```bash
# Start server first
python -m uvicorn app:app --reload

# In another terminal
cd tests
python test_run.py
```

---

## 📝 API Response Codes

| Code | Meaning | Cause |
|------|---------|-------|
| 200 | Success | Image analyzed successfully |
| 400 | Bad Request | Invalid image or corrupted data |
| 500 | Internal Error | Server error (see logs) |

---

## 🚀 Deployment

### Docker (Optional)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0"]
```

### Production Server (Gunicorn)

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app --bind 0.0.0.0:8000
```

### Environment Variables for Production

```env
FACEPP_API_KEY=your-production-key
FACEPP_API_SECRET=your-production-secret
LOG_LEVEL=INFO
```

---

## 📚 Additional Resources

- [Face++ API Docs](https://www.faceplusplus.com)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [OpenCV Docs](https://docs.opencv.org)

---

## 📄 Version History

**v7.0** (Current)
- ✅ Modular architecture
- ✅ Fixed face shape detection (eye_top landmark)
- ✅ Flexible landmark matching
- ✅ Image auto-resize for reliability
- ✅ Better error handling
- ✅ Enhanced logging
- ✅ Production-ready structure

**v6.0**
- Face++ API integration with 106 landmarks
- Rule-based skin classification
- Personalized recommendations
- OpenCV fallback

---

## 📧 Support

For issues or questions:
1. Check logs: `server.log`
2. Enable debug mode: `LOG_LEVEL=DEBUG` in `.env`
3. Check Face++ API status
4. Verify image format (JPEG/PNG)
5. Try a different image

---

## 📄 License

Production-ready code. Use as needed for your project.

---

**Last Updated**: January 31, 2026
**Version**: 7.0
**Status**: ✅ Production Ready
