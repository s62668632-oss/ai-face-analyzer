"""
Face shape detection engine using Face++ landmarks
"""

import logging
import math
from typing import Dict, Optional, Tuple
import config

logger = logging.getLogger(__name__)


def detect_face_shape(landmarks: Dict) -> str:
    """
    Detect face shape from Face++ 106 landmarks
    
    Args:
        landmarks: Face++ landmark dictionary
        
    Returns:
        str: Face shape ("Oval", "Round", "Square", "Heart", "Long", "Diamond")
    """
    
    def get_point(landmark_dict: Dict, key: str) -> Optional[Tuple[float, float]]:
        """Extract (x, y) coordinates from landmark by exact key"""
        if key in landmark_dict:
            return (landmark_dict[key]['x'], landmark_dict[key]['y'])
        return None
    
    def get_point_like(landmark_dict: Dict, prefix: str) -> Optional[Tuple[float, float]]:
        """Extract (x, y) coordinates from landmark by prefix matching"""
        for k, v in landmark_dict.items():
            if k.startswith(prefix):
                return (v['x'], v['y'])
        return None
    
    def dist(p1: Optional[Tuple[float, float]], p2: Optional[Tuple[float, float]]) -> float:
        """Calculate Euclidean distance between two points"""
        if p1 is None or p2 is None:
            return 0.0
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    try:
        # Extract key landmark points
        chin = get_point(landmarks, 'contour_chin')
        
        # Jawline width (at jaw angle)
        jaw_left = get_point_like(landmarks, 'contour_left9')
        jaw_right = get_point_like(landmarks, 'contour_right9')
        
        # Cheekbone width (widest part of face)
        cheek_left = get_point_like(landmarks, 'contour_left1')
        cheek_right = get_point_like(landmarks, 'contour_right1')
        
        # Forehead width (eyebrow outer points)
        forehead_left = get_point_like(landmarks, 'left_eyebrow_left_corner')
        forehead_right = get_point_like(landmarks, 'right_eyebrow_right_corner')
        
        # Face height (top of forehead to chin)
        # Use left_eye_top instead of non-existent left_eyebrow_upper_midpoint
        eyebrow_top = get_point(landmarks, 'left_eye_top')
        
        logger.debug(f"Landmark points extracted - chin: {chin is not None}, jaw: {jaw_left is not None and jaw_right is not None}")
        
        # Check for critical landmarks, but don't early-return Oval
        if not all([chin, jaw_left, jaw_right, cheek_left, cheek_right, forehead_left, forehead_right]):
            logger.warning("Missing some critical landmarks — using available landmarks")
        
        # Ensure eye_top is available for height calculation
        if eyebrow_top is None:
            logger.warning("left_eye_top not found, using chin as fallback for height")
            eyebrow_top = chin
        
        # Calculate measurements
        jaw_width = dist(jaw_left, jaw_right)
        cheekbone_width = dist(cheek_left, cheek_right)
        forehead_width = dist(forehead_left, forehead_right)
        face_height = abs(chin[1] - eyebrow_top[1]) if chin and eyebrow_top else 0
        
        # Avoid division by zero
        if cheekbone_width == 0:
            logger.warning("Cheekbone width is 0, defaulting to Oval")
            return "Oval"
        
        # Calculate ratios
        ratio_hw = face_height / cheekbone_width if cheekbone_width > 0 else 1.0
        jaw_ratio = jaw_width / cheekbone_width if cheekbone_width > 0 else 1.0
        forehead_ratio = forehead_width / cheekbone_width if cheekbone_width > 0 else 1.0
        
        logger.debug(f"Face shape ratios - HW: {ratio_hw:.2f}, Jaw: {jaw_ratio:.2f}, Forehead: {forehead_ratio:.2f}")
        
        # Classification logic - more tolerant + more separative
        if ratio_hw > config.FACE_LONG_RATIO:
            logger.info(f"✅ Face shape detected: Long (ratio_hw={ratio_hw:.2f})")
            return "Long"
        
        if jaw_ratio > config.FACE_SQUARE_JAW_RATIO and forehead_ratio > config.FACE_SQUARE_FOREHEAD_RATIO:
            logger.info(f"✅ Face shape detected: Square (jaw={jaw_ratio:.2f}, forehead={forehead_ratio:.2f})")
            return "Square"
        
        if forehead_ratio > config.FACE_HEART_FOREHEAD_RATIO and jaw_ratio < config.FACE_HEART_JAW_RATIO:
            logger.info(f"✅ Face shape detected: Heart (forehead={forehead_ratio:.2f}, jaw={jaw_ratio:.2f})")
            return "Heart"
        
        if cheekbone_width > jaw_width * config.FACE_DIAMOND_JAW_MULT and cheekbone_width > forehead_width * config.FACE_DIAMOND_FOREHEAD_MULT:
            logger.info(f"✅ Face shape detected: Diamond (cheek={cheekbone_width:.0f}, jaw={jaw_width:.0f})")
            return "Diamond"
        
        if ratio_hw < config.FACE_ROUND_RATIO and abs(jaw_width - cheekbone_width) < config.FACE_ROUND_WIDTH_DIFF:
            logger.info(f"✅ Face shape detected: Round (ratio_hw={ratio_hw:.2f})")
            return "Round"
        
        logger.info(f"✅ Face shape detected: Oval (default)")
        return "Oval"
        
    except Exception as e:
        logger.error(f"Face shape calculation error: {e}", exc_info=True)
        return "Oval"


def detect_face_shape_from_bbox(bbox: Tuple[int, int, int, int]) -> str:
    """
    Fallback face shape estimation from bounding box only
    
    Args:
        bbox: Bounding box (x, y, width, height)
        
    Returns:
        str: Estimated face shape
    """
    try:
        x, y, w, h = bbox
        aspect_ratio = h / w if w > 0 else 1.0
        
        if aspect_ratio > 1.5:
            return "Long"
        elif aspect_ratio < 1.15:
            return "Round"
        else:
            return "Oval"
    except Exception as e:
        logger.error(f"Bbox face shape detection error: {e}")
        return "Oval"
