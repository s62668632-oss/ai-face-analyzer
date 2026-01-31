"""
Face++ API client for face detection and landmark extraction
"""

import requests
import logging
from typing import Optional, Dict
from image_utils import resize_image_if_needed
import config

logger = logging.getLogger(__name__)


class FacePlusPlusClient:
    """
    Client for Face++ API integration
    Provides high-accuracy face detection with 106 facial landmarks
    """
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Face++ client
        
        Args:
            api_key: Face++ API key
            api_secret: Face++ API secret
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.detect_url = config.FACEPP_DETECT_URL
        self.enabled = bool(api_key and api_secret)
        
        if self.enabled:
            logger.info(f"✅ Face++ API client initialized")
            logger.info(f"   API Key: {api_key[:10]}...")
            logger.info(f"   API Secret: {api_secret[:10]}...")
        else:
            logger.warning("⚠️  Face++ API disabled - credentials not found")
    
    def detect_face(self, image_bytes: bytes) -> Optional[Dict]:
        """
        Detect face using Face++ API
        
        Args:
            image_bytes: Raw image bytes
            
        Returns:
            Dict containing face detection data with landmarks, or None if detection failed
            
        Structure:
            {
                'face_rectangle': {'top': y, 'left': x, 'width': w, 'height': h},
                'landmark': {...},  # 106 landmarks
                'attributes': {...}  # age, gender, beauty, emotion
            }
        """
        if not self.enabled:
            logger.warning("Face++ API is disabled")
            return None
        
        # Validate file size
        if len(image_bytes) > config.MAX_FILE_SIZE:
            logger.warning(f"Image too large: {len(image_bytes)} bytes > {config.MAX_FILE_SIZE}")
            return None
        
        # Resize if needed for better reliability
        image_bytes = resize_image_if_needed(
            image_bytes,
            threshold=config.IMAGE_RESIZE_THRESHOLD,
            target_width=config.IMAGE_RESIZE_WIDTH,
            quality=config.IMAGE_RESIZE_QUALITY
        )
        
        try:
            # Prepare request parameters
            data = {
                'api_key': self.api_key,
                'api_secret': self.api_secret,
                'return_landmark': '1',  # Return 106 landmarks
                'return_attributes': 'gender,age,beauty,emotion',
            }
            
            files = {
                'image_file': ('image.jpg', image_bytes, 'image/jpeg')
            }
            
            logger.debug(f"Sending request to Face++ API...")
            
            # Send API request
            response = requests.post(
                self.detect_url,
                data=data,
                files=files,
                timeout=config.FACEPP_TIMEOUT
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Check for API errors
                if 'error_message' in result:
                    logger.error(f"Face++ API error: {result['error_message']}")
                    return None
                
                faces = result.get('faces', [])
                
                if faces:
                    logger.info(f"✅ Face++ detected {len(faces)} face(s)")
                    # Return largest face
                    return max(faces, key=lambda f: f['face_rectangle']['width'] * f['face_rectangle']['height'])
                else:
                    logger.warning("⚠️  Face++ detected no faces")
                    return None
            else:
                logger.error(f"❌ Face++ API HTTP {response.status_code}: {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("❌ Face++ API request timeout")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Face++ API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Face++ API unexpected error: {e}")
            return None


# Initialize client from config
facepp_client = FacePlusPlusClient(config.FACEPP_API_KEY, config.FACEPP_API_SECRET)
