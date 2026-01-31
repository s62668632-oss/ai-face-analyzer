"""
Configuration and Constants for AI Face & Skin Analyzer
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== FACE++ API CONFIGURATION ====================

FACEPP_API_KEY = os.getenv("FACEPP_API_KEY", "").strip()
FACEPP_API_SECRET = os.getenv("FACEPP_API_SECRET", "").strip()

FACEPP_DETECT_URL = "https://api-us.faceplusplus.com/facepp/v3/detect"
FACEPP_TIMEOUT = 10  # seconds
FACEPP_RETRY_COUNT = 2

# ==================== IMAGE CONSTRAINTS ====================

MIN_IMAGE_SIZE = (224, 224)
MAX_IMAGE_SIZE = (1920, 1920)
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2MB (Face++ limit)
IMAGE_RESIZE_THRESHOLD = 800_000  # Resize if larger than this
IMAGE_RESIZE_WIDTH = 800  # Resize to this width
IMAGE_RESIZE_QUALITY = 90  # JPEG quality

# ==================== ANALYSIS THRESHOLDS ====================

# Shine detection thresholds
SHINE_HIGH_THRESHOLD = 0.15
SHINE_LOW_THRESHOLD = 0.05

# Texture analysis thresholds
TEXTURE_HIGH_THRESHOLD = 180
TEXTURE_MID_THRESHOLD = 150

# Saturation thresholds
SATURATION_DRY_THRESHOLD = 45

# Confidence thresholds
MIN_CONFIDENCE = 0.60
CONFIDENCE_BOOST_MULTIPLIER = 1.6
CONFIDENCE_MAX_CAP = 0.95

# ==================== FACE SHAPE THRESHOLDS ====================

# Height to width ratio thresholds
FACE_LONG_RATIO = 1.65
FACE_ROUND_RATIO = 1.3
FACE_ROUND_WIDTH_DIFF = 25

# Face shape width ratios
FACE_SQUARE_JAW_RATIO = 0.95
FACE_SQUARE_FOREHEAD_RATIO = 0.95
FACE_HEART_FOREHEAD_RATIO = 1.08
FACE_HEART_JAW_RATIO = 0.85
FACE_DIAMOND_JAW_MULT = 1.12
FACE_DIAMOND_FOREHEAD_MULT = 1.10

# ==================== LOGGING ====================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ==================== API CONFIGURATION ====================

API_TITLE = "AI Face & Skin Analyzer - Face++ Edition"
API_VERSION = "7.0"
API_DESCRIPTION = "Production-grade face and skin analysis using Face++ API"

# CORS settings
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://localhost:5000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]

# ==================== SUPPORTED VALUES ====================

SUPPORTED_SKIN_TYPES = ["Oily", "Dry", "Normal", "Combination"]
SUPPORTED_FACE_SHAPES = ["Oval", "Round", "Square", "Heart", "Long", "Diamond"]
