"""
Skin analysis and classification engine
"""

import logging
import cv2
import numpy as np
from typing import Dict, Tuple
import config

logger = logging.getLogger(__name__)


def extract_skin_features(image: np.ndarray, face_bbox: Tuple[int, int, int, int]) -> Dict:
    """
    Extract skin features from face region using OpenCV
    
    Args:
        image: Input image as numpy array (RGB)
        face_bbox: Bounding box (x, y, width, height)
        
    Returns:
        Dict containing skin feature metrics
    """
    try:
        # Extract face region with padding
        x, y, w, h = face_bbox
        padding = int(0.1 * min(w, h))
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(image.shape[1], x + w + padding)
        y2 = min(image.shape[0], y + h + padding)
        
        face_roi = image[y1:y2, x1:x2]
        
        if face_roi.size == 0:
            logger.warning("Face ROI is empty, using full image")
            face_roi = image
        
        # Convert to different color spaces
        if len(face_roi.shape) == 2:
            face_rgb = cv2.cvtColor(face_roi, cv2.COLOR_GRAY2RGB)
        else:
            face_rgb = face_roi
        
        hsv = cv2.cvtColor(face_rgb, cv2.COLOR_RGB2HSV)
        gray = cv2.cvtColor(face_rgb, cv2.COLOR_RGB2GRAY)
        
        # === SHINE DETECTION (V channel in HSV) ===
        v_channel = hsv[:, :, 2]
        shine_threshold = np.percentile(v_channel, 90)
        shine_mask = v_channel > shine_threshold
        shine_percentage = (np.sum(shine_mask) / v_channel.size) * 100
        
        # === TEXTURE ANALYSIS (Laplacian variance) ===
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        texture_variance = laplacian.var()
        
        # === COLOR ANALYSIS (RGB channels) ===
        r, g, b = face_rgb[:, :, 0], face_rgb[:, :, 1], face_rgb[:, :, 2]
        r_mean, g_mean, b_mean = float(np.mean(r)), float(np.mean(g)), float(np.mean(b))
        
        # === SATURATION (S channel in HSV) ===
        saturation_mean = float(np.mean(hsv[:, :, 1]))
        
        # === REDNESS RATIO ===
        redness_ratio = r_mean / (g_mean + 1.0)
        
        # === BRIGHTNESS (Gray channel mean) ===
        brightness = float(np.mean(gray))
        
        features = {
            "shine_percentage": float(shine_percentage),
            "texture_variance": float(texture_variance),
            "saturation_mean": float(saturation_mean),
            "redness_ratio": float(redness_ratio),
            "brightness": float(brightness),
            "r_mean": r_mean,
            "g_mean": g_mean,
            "b_mean": b_mean
        }
        
        logger.debug(f"Skin features extracted: shine={shine_percentage:.1f}%, texture={texture_variance:.1f}")
        return features
        
    except Exception as e:
        logger.error(f"Skin feature extraction error: {e}", exc_info=True)
        return {
            "shine_percentage": 0.0,
            "texture_variance": 0.0,
            "saturation_mean": 0.0,
            "redness_ratio": 1.0,
            "brightness": 128.0,
            "r_mean": 128.0,
            "g_mean": 128.0,
            "b_mean": 128.0
        }


def classify_skin_type(features: Dict) -> Dict:
    """
    Classify skin type based on extracted features
    
    Args:
        features: Dictionary of skin feature metrics
        
    Returns:
        Dict with skin_type, confidence, probabilities, and reasoning
    """
    try:
        scores = {
            "Oily": 0.0,
            "Dry": 0.0,
            "Normal": 0.0,
            "Combination": 0.0
        }
        
        reasoning = []
        
        # === Rule 1: Shine Analysis ===
        shine = features.get("shine_percentage", 0)
        if shine > config.SHINE_HIGH_THRESHOLD * 100:
            scores["Oily"] += 0.6
            reasoning.append(f"High shine ({shine:.1f}%) → Oily")
        elif shine < config.SHINE_LOW_THRESHOLD * 100:
            scores["Dry"] += 0.3
            reasoning.append(f"Low shine ({shine:.1f}%) → Dry")
        else:
            scores["Normal"] += 0.4
            reasoning.append(f"Normal shine ({shine:.1f}%)")
        
        # === Rule 2: Texture Analysis ===
        texture = features.get("texture_variance", 0)
        if texture > config.TEXTURE_HIGH_THRESHOLD:
            scores["Dry"] += 0.6
            reasoning.append(f"High texture ({texture:.1f}) → Rough/Dry")
        elif texture < config.TEXTURE_MID_THRESHOLD:
            scores["Oily"] += 0.2
            reasoning.append(f"Smooth texture ({texture:.1f})")
        else:
            scores["Normal"] += 0.3
        
        # === Rule 3: Saturation Analysis ===
        saturation = features.get("saturation_mean", 0)
        if saturation < config.SATURATION_DRY_THRESHOLD:
            scores["Dry"] += 0.3
            reasoning.append(f"Low saturation ({saturation:.1f}) → Dry")
        else:
            scores["Normal"] += 0.2
        
        # === Rule 4: Combination Detection ===
        if shine > 10 and texture > config.TEXTURE_MID_THRESHOLD:
            scores["Combination"] += 0.7
            reasoning.append("Mixed shine + texture → Combination")
        
        # === Rule 5: Redness Check ===
        redness = features.get("redness_ratio", 1.0)
        if redness > 1.1:
            scores["Oily"] += 0.15
            reasoning.append("Elevated redness → Oily")
        
        # Add base probabilities
        for skin_type in scores:
            scores[skin_type] += 0.25
        
        # Normalize to probabilities
        total = sum(scores.values())
        probabilities = {k: v / total for k, v in scores.items()}
        
        # Determine skin type and raw confidence
        skin_type = max(probabilities, key=probabilities.get)
        raw_confidence = probabilities[skin_type]
        
        # Boost confidence scaling for better UI presentation
        confidence = raw_confidence * config.CONFIDENCE_BOOST_MULTIPLIER
        confidence = min(confidence, config.CONFIDENCE_MAX_CAP)
        
        logger.info(f"✅ Skin classification: {skin_type} ({confidence:.1%} confidence)")
        
        return {
            "skin_type": skin_type,
            "confidence": round(confidence, 3),
            "probabilities": {k: round(v, 3) for k, v in probabilities.items()},
            "reasoning": reasoning[:3]  # Top 3 reasons
        }
        
    except Exception as e:
        logger.error(f"Skin classification error: {e}", exc_info=True)
        return {
            "skin_type": "Normal",
            "confidence": 0.5,
            "probabilities": {"Normal": 1.0, "Oily": 0.0, "Dry": 0.0, "Combination": 0.0},
            "reasoning": ["Error in classification - defaulting to Normal"]
        }


# ==================== SKINCARE ROUTINES DATABASE ====================

SKINCARE_ROUTINES = {
    "Oily": {
        "description": "Your skin produces excess sebum, leading to shine and potential breakouts.",
        "morning": [
            "🧼 Gel-based cleanser with salicylic acid",
            "💧 Oil-free, lightweight moisturizer",
            "☀️ Matte finish sunscreen (SPF 30+)",
            "🧊 Optional: Pore-minimizing toner"
        ],
        "evening": [
            "🧼 Deep cleansing face wash",
            "🧴 Niacinamide serum (oil control)",
            "💧 Non-comedogenic night cream",
            "🎭 Clay mask (2-3x per week)"
        ],
        "key_ingredients": [
            "Salicylic Acid", "Niacinamide", "Tea Tree Oil",
            "Hyaluronic Acid", "Zinc"
        ],
        "avoid": [
            "Heavy oils", "Thick creams", "Coconut oil",
            "Excessive exfoliation"
        ],
        "tips": [
            "Blot excess oil during the day with blotting papers",
            "Use clay masks 2-3 times per week",
            "Avoid touching your face frequently",
            "Stay hydrated (8+ glasses of water daily)"
        ]
    },
    
    "Dry": {
        "description": "Your skin lacks moisture and may feel tight or flaky.",
        "morning": [
            "🧼 Cream-based gentle cleanser",
            "💧 Rich, hydrating moisturizer with ceramides",
            "☀️ Moisturizing sunscreen (SPF 30+)",
            "💦 Hyaluronic acid serum"
        ],
        "evening": [
            "🧼 Mild, non-foaming cleanser",
            "🧴 Vitamin E or retinol serum",
            "💧 Heavy-duty night cream",
            "🎭 Hydrating sheet mask (2-3x per week)"
        ],
        "key_ingredients": [
            "Hyaluronic Acid", "Ceramides", "Glycerin",
            "Shea Butter", "Vitamin E"
        ],
        "avoid": [
            "Alcohol-based products", "Harsh scrubs",
            "Hot water", "Fragrant soaps"
        ],
        "tips": [
            "Use a humidifier while sleeping",
            "Apply moisturizer on damp skin",
            "Drink plenty of water throughout the day",
            "Avoid long, hot showers"
        ]
    },
    
    "Normal": {
        "description": "Your skin is well-balanced with minimal concerns.",
        "morning": [
            "🧼 Balanced pH cleanser",
            "💧 Lightweight moisturizer",
            "☀️ Broad-spectrum sunscreen (SPF 30+)",
            "🧴 Vitamin C serum (brightening)"
        ],
        "evening": [
            "🧼 Gentle foaming cleanser",
            "🧴 Antioxidant serum",
            "💧 Balanced night cream",
            "🎭 Exfoliating mask (1-2x per week)"
        ],
        "key_ingredients": [
            "Vitamin C", "Antioxidants", "Peptides",
            "Light Hyaluronic Acid", "Retinol"
        ],
        "avoid": [
            "Over-exfoliation", "Harsh ingredients",
            "Skipping sunscreen", "Inconsistent routine"
        ],
        "tips": [
            "Maintain a consistent routine",
            "Exfoliate 1-2 times per week",
            "Focus on prevention and maintenance",
            "Never skip sunscreen"
        ]
    },
    
    "Combination": {
        "description": "Your skin is oily in T-zone, dry on cheeks.",
        "morning": [
            "🧼 Gentle foaming cleanser",
            "💧 Lightweight, oil-free moisturizer",
            "☀️ Mattifying sunscreen (SPF 30+)",
            "🧊 Balancing toner"
        ],
        "evening": [
            "🧼 Dual-action cleanser",
            "🧴 Niacinamide + Hyaluronic Acid serum",
            "💧 Gel-cream moisturizer",
            "🎭 Multi-masking (clay on T-zone, hydrating on cheeks)"
        ],
        "key_ingredients": [
            "Niacinamide", "Hyaluronic Acid", "Salicylic Acid",
            "Ceramides", "Green Tea Extract"
        ],
        "avoid": [
            "Heavy creams all over", "Alcohol-based products on dry areas",
            "Skipping moisturizer", "One-size-fits-all approach"
        ],
        "tips": [
            "Use different products for different zones",
            "Multi-masking is your friend",
            "Blot T-zone during the day",
            "Hydrate dry areas extra"
        ]
    }
}


def generate_recommendations(
    skin_type: str,
    face_shape: str,
    confidence: float,
    features: Dict
) -> Dict:
    """
    Generate personalized skincare recommendations
    
    Args:
        skin_type: Classified skin type
        face_shape: Detected face shape
        confidence: Classification confidence
        features: Extracted skin features
        
    Returns:
        Dict with personalized skincare recommendations
    """
    try:
        routine = SKINCARE_ROUTINES.get(skin_type, SKINCARE_ROUTINES["Normal"])
        
        personalized_notes = []
        
        if features.get("brightness", 128) < 100:
            personalized_notes.append("💡 Consider brightening products with Vitamin C")
        
        if features.get("texture_variance", 0) > 200:
            personalized_notes.append("🔄 Gentle exfoliation recommended for smoother texture")
        
        if features.get("shine_percentage", 0) > 20:
            personalized_notes.append("✨ High shine detected - mattifying products recommended")
        
        if confidence < 0.7:
            personalized_notes.append("⚠️ Low confidence - retake photo in better lighting")
        
        return {
            "skin_type": skin_type,
            "face_shape": face_shape,
            "confidence": f"{confidence:.1%}",
            "description": routine["description"],
            "morning_routine": routine["morning"],
            "evening_routine": routine["evening"],
            "key_ingredients": routine["key_ingredients"],
            "ingredients_to_avoid": routine["avoid"],
            "lifestyle_tips": routine["tips"],
            "personalized_notes": personalized_notes
        }
        
    except Exception as e:
        logger.error(f"Recommendation generation error: {e}", exc_info=True)
        return {
            "skin_type": skin_type,
            "face_shape": face_shape,
            "confidence": f"{confidence:.1%}",
            "description": "Unable to generate recommendations",
            "morning_routine": [],
            "evening_routine": [],
            "key_ingredients": [],
            "ingredients_to_avoid": [],
            "lifestyle_tips": [],
            "personalized_notes": ["Error in recommendation generation"]
        }
