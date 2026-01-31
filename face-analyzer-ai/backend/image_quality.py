"""
Image Quality Gate - Pre-Analysis Validation
==============================================

Validates image quality before expensive Face++ API calls.
Checks: blur, brightness, face size, face centering, contrast.

This prevents wasted API calls and improves accuracy by:
- Rejecting blurry images
- Rejecting too dark/bright images
- Rejecting faces that are too small/large
- Rejecting off-center faces

Author: AI/ML Engineering Team
Version: 1.0
"""

import logging
import cv2
import numpy as np
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class ImageQualityGate:
    """
    Validates image quality and face suitability before analysis
    """
    
    # Quality thresholds
    MIN_BLUR_SCORE = 50.0          # Laplacian variance (lower = more blur)
    MAX_BLUR_SCORE = 10000.0       # Prevent false positives on solid images
    MIN_BRIGHTNESS = 30            # 0-255 scale (too dark)
    MAX_BRIGHTNESS = 225           # Too bright
    MIN_CONTRAST = 20              # Std dev of pixel values
    MIN_FACE_SIZE_PCT = 10         # Face should be at least 10% of image
    MAX_FACE_SIZE_PCT = 80         # Face should be at most 80% of image
    MAX_FACE_OFFSET_PCT = 20       # Face can be 20% off-center
    
    @staticmethod
    def check_blur(image: np.ndarray) -> Tuple[float, bool, str]:
        """
        Detect blur using Laplacian variance method
        
        Args:
            image: Input image (BGR or RGB)
            
        Returns:
            Tuple of (blur_score, is_good, message)
            - blur_score: Higher = sharper (50+ is good)
            - is_good: True if image is sharp enough
            - message: Description of result
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.shape[2] == 3 else image
            else:
                gray = image
            
            # Calculate Laplacian variance
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            blur_score = laplacian.var()
            
            # Evaluate
            if blur_score < ImageQualityGate.MIN_BLUR_SCORE:
                is_good = False
                message = f"Image too blurry (score: {blur_score:.1f}, need: {ImageQualityGate.MIN_BLUR_SCORE})"
            elif blur_score > ImageQualityGate.MAX_BLUR_SCORE:
                is_good = False
                message = f"Image quality suspicious (extremely sharp, score: {blur_score:.1f})"
            else:
                is_good = True
                message = f"Image sharpness good (score: {blur_score:.1f})"
            
            logger.debug(f"Blur check: {message}")
            return blur_score, is_good, message
            
        except Exception as e:
            logger.error(f"Blur detection error: {e}")
            return 0, False, f"Blur check failed: {str(e)}"
    
    @staticmethod
    def check_brightness(image: np.ndarray) -> Tuple[float, bool, str]:
        """
        Check if image brightness is in acceptable range
        
        Args:
            image: Input image (BGR or RGB)
            
        Returns:
            Tuple of (brightness_score, is_good, message)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Calculate mean brightness
            brightness = gray.mean()
            
            # Evaluate
            if brightness < ImageQualityGate.MIN_BRIGHTNESS:
                is_good = False
                message = f"Image too dark (brightness: {brightness:.0f}, need: {ImageQualityGate.MIN_BRIGHTNESS}+)"
            elif brightness > ImageQualityGate.MAX_BRIGHTNESS:
                is_good = False
                message = f"Image too bright (brightness: {brightness:.0f}, need: {ImageQualityGate.MAX_BRIGHTNESS})"
            else:
                is_good = True
                message = f"Image brightness good (brightness: {brightness:.0f})"
            
            logger.debug(f"Brightness check: {message}")
            return brightness, is_good, message
            
        except Exception as e:
            logger.error(f"Brightness detection error: {e}")
            return 0, False, f"Brightness check failed: {str(e)}"
    
    @staticmethod
    def check_contrast(image: np.ndarray) -> Tuple[float, bool, str]:
        """
        Check if image has sufficient contrast
        
        Args:
            image: Input image (BGR or RGB)
            
        Returns:
            Tuple of (contrast_score, is_good, message)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Calculate contrast (standard deviation)
            contrast = gray.std()
            
            # Evaluate
            if contrast < ImageQualityGate.MIN_CONTRAST:
                is_good = False
                message = f"Image low contrast (contrast: {contrast:.1f}, need: {ImageQualityGate.MIN_CONTRAST}+)"
            else:
                is_good = True
                message = f"Image contrast good (contrast: {contrast:.1f})"
            
            logger.debug(f"Contrast check: {message}")
            return contrast, is_good, message
            
        except Exception as e:
            logger.error(f"Contrast detection error: {e}")
            return 0, False, f"Contrast check failed: {str(e)}"
    
    @staticmethod
    def check_face_bbox(image: np.ndarray, face_bbox: Tuple[int, int, int, int]) -> Tuple[Dict, bool, str]:
        """
        Check if face bounding box is suitable for analysis
        
        Args:
            image: Input image
            face_bbox: Tuple of (x, y, w, h)
            
        Returns:
            Tuple of (metrics_dict, is_good, message)
        """
        try:
            image_h, image_w = image.shape[:2]
            x, y, w, h = face_bbox
            
            # Calculate metrics
            face_area_pct = (w * h) / (image_w * image_h) * 100
            
            # Calculate face center
            face_center_x = x + w / 2
            face_center_y = y + h / 2
            image_center_x = image_w / 2
            image_center_y = image_h / 2
            
            # Offset from center (as percentage of image)
            offset_x_pct = abs(face_center_x - image_center_x) / image_w * 100
            offset_y_pct = abs(face_center_y - image_center_y) / image_h * 100
            max_offset_pct = max(offset_x_pct, offset_y_pct)
            
            metrics = {
                "face_area_pct": face_area_pct,
                "offset_x_pct": offset_x_pct,
                "offset_y_pct": offset_y_pct,
                "max_offset_pct": max_offset_pct,
                "face_position": f"({x}, {y})",
                "face_size": f"{w}x{h}",
                "image_size": f"{image_w}x{image_h}"
            }
            
            # Evaluate
            issues = []
            
            if face_area_pct < ImageQualityGate.MIN_FACE_SIZE_PCT:
                issues.append(f"Face too small ({face_area_pct:.1f}% of image, need {ImageQualityGate.MIN_FACE_SIZE_PCT}%+)")
            
            if face_area_pct > ImageQualityGate.MAX_FACE_SIZE_PCT:
                issues.append(f"Face too large ({face_area_pct:.1f}% of image, need <{ImageQualityGate.MAX_FACE_SIZE_PCT}%)")
            
            if max_offset_pct > ImageQualityGate.MAX_FACE_OFFSET_PCT:
                issues.append(f"Face off-center (offset: {max_offset_pct:.1f}%, max: {ImageQualityGate.MAX_FACE_OFFSET_PCT}%)")
            
            if issues:
                is_good = False
                message = " | ".join(issues)
            else:
                is_good = True
                message = f"Face position good ({face_area_pct:.1f}% area, {max_offset_pct:.1f}% offset)"
            
            logger.debug(f"Face bbox check: {message}")
            return metrics, is_good, message
            
        except Exception as e:
            logger.error(f"Face bbox detection error: {e}")
            return {}, False, f"Face bbox check failed: {str(e)}"
    
    @staticmethod
    def validate_image(image: np.ndarray) -> Dict:
        """
        Run all image quality checks
        
        Args:
            image: Input image (BGR)
            
        Returns:
            Dict with all quality check results
        """
        results = {
            "passed": True,
            "quality_score": 100,
            "checks": {},
            "issues": []
        }
        
        # Blur check
        blur_score, blur_ok, blur_msg = ImageQualityGate.check_blur(image)
        results["checks"]["blur"] = {
            "score": blur_score,
            "passed": blur_ok,
            "message": blur_msg
        }
        if not blur_ok:
            results["issues"].append(blur_msg)
            results["quality_score"] -= 30
            results["passed"] = False
        
        # Brightness check
        brightness, bright_ok, bright_msg = ImageQualityGate.check_brightness(image)
        results["checks"]["brightness"] = {
            "score": brightness,
            "passed": bright_ok,
            "message": bright_msg
        }
        if not bright_ok:
            results["issues"].append(bright_msg)
            results["quality_score"] -= 25
            results["passed"] = False
        
        # Contrast check
        contrast, contrast_ok, contrast_msg = ImageQualityGate.check_contrast(image)
        results["checks"]["contrast"] = {
            "score": contrast,
            "passed": contrast_ok,
            "message": contrast_msg
        }
        if not contrast_ok:
            results["issues"].append(contrast_msg)
            results["quality_score"] -= 20
            results["passed"] = False
        
        logger.info(f"Image quality validation: {'✅ PASSED' if results['passed'] else '❌ FAILED'}")
        return results
    
    @staticmethod
    def validate_face_detection(image: np.ndarray, face_bbox: Optional[Tuple[int, int, int, int]]) -> Dict:
        """
        Validate that face detection is suitable
        
        Args:
            image: Input image
            face_bbox: Face bounding box or None
            
        Returns:
            Dict with face detection validation results
        """
        results = {
            "passed": True,
            "quality_score": 100,
            "checks": {},
            "issues": []
        }
        
        if face_bbox is None:
            results["passed"] = False
            results["quality_score"] = 0
            results["issues"].append("No face detected in image")
            return results
        
        # Face bbox check
        metrics, bbox_ok, bbox_msg = ImageQualityGate.check_face_bbox(image, face_bbox)
        results["checks"]["face_bbox"] = {
            "metrics": metrics,
            "passed": bbox_ok,
            "message": bbox_msg
        }
        
        if not bbox_ok:
            results["issues"].append(bbox_msg)
            results["quality_score"] -= 40
            results["passed"] = False
        
        logger.info(f"Face detection validation: {'✅ PASSED' if results['passed'] else '❌ FAILED'}")
        return results


def validate_input_image(image: np.ndarray) -> Dict:
    """
    Convenience function to validate input image quality
    
    Args:
        image: Input image
        
    Returns:
        Validation results
    """
    return ImageQualityGate.validate_image(image)


def validate_face_input(image: np.ndarray, face_bbox: Optional[Tuple[int, int, int, int]]) -> Dict:
    """
    Convenience function to validate face detection
    
    Args:
        image: Input image
        face_bbox: Face bounding box
        
    Returns:
        Validation results
    """
    return ImageQualityGate.validate_face_detection(image, face_bbox)
