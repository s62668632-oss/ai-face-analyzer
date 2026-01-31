"""
Image utilities for base64 decoding and resizing
"""

import base64
import io
from PIL import Image
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)


def decode_base64_image(base64_string: str):
    """
    Decode base64 string to PIL Image and raw bytes
    
    Args:
        base64_string: Base64 encoded image (with or without data URI prefix)
        
    Returns:
        Tuple[PIL.Image, bytes]: Decoded image and raw bytes
        
    Raises:
        HTTPException: If image data is invalid or corrupted
    """
    try:
        # Remove data URI prefix if present
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        # Decode base64 with validation
        image_bytes = base64.b64decode(base64_string, validate=True)

        # Open and convert to RGB
        image = Image.open(io.BytesIO(image_bytes))
        image = image.convert("RGB")

        logger.debug(f"Image decoded: {image.size}, {len(image_bytes)} bytes")
        return image, image_bytes

    except Exception as e:
        logger.error(f"Base64 decode error: {e}")
        raise HTTPException(status_code=400, detail="Invalid or corrupted image data")


def resize_image_if_needed(image_bytes: bytes, threshold: int = 800_000, target_width: int = 800, quality: int = 90) -> bytes:
    """
    Resize image if larger than threshold for better API reliability
    
    Args:
        image_bytes: Raw image bytes
        threshold: Size threshold for resizing (bytes)
        target_width: Target width in pixels
        quality: JPEG quality (1-100)
        
    Returns:
        bytes: Processed image bytes (resized or original)
    """
    if len(image_bytes) <= threshold:
        return image_bytes
    
    try:
        img = Image.open(io.BytesIO(image_bytes))
        
        # Calculate new height maintaining aspect ratio
        aspect_ratio = img.height / img.width
        new_height = int(target_width * aspect_ratio)
        
        # Resize
        img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
        
        # Save to bytes
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        
        resized_bytes = buf.getvalue()
        logger.info(f"📦 Image resized: {len(image_bytes)} → {len(resized_bytes)} bytes")
        
        return resized_bytes
        
    except Exception as e:
        logger.warning(f"Image resize failed, using original: {e}")
        return image_bytes
