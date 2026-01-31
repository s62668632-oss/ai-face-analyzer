import requests
import json
import sys
import base64
from PIL import Image
import io

def test_connection():
    """Test backend connectivity and analyze endpoint"""
    
    backend_url = "http://localhost:8000"
    
    print("=" * 60)
    print("FACE ANALYZER - CONNECTION DIAGNOSTICS")
    print("=" * 60)
    
    # Test 1: Backend availability
    print("\n[TEST 1] Checking if backend server is running...")
    try:
        response = requests.get(f"{backend_url}/", timeout=5)
        print(f"✓ Backend is running: {response.status_code}")
    except Exception as e:
        print(f"✗ Backend connection failed: {e}")
        return
    
    # Test 2: Docs endpoint
    print("\n[TEST 2] Checking API documentation endpoint...")
    try:
        response = requests.get(f"{backend_url}/docs", timeout=5)
        print(f"✓ API docs available: {response.status_code}")
    except Exception as e:
        print(f"✗ Docs endpoint failed: {e}")
    
    # Test 3: Create a small test image (224x224)
    print("\n[TEST 3] Creating test image...")
    try:
        # Create a simple RGB image
        img = Image.new('RGB', (224, 224), color=(100, 150, 200))
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=80)
        img_byte_arr.seek(0)
        img_base64 = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')
        print(f"✓ Test image created (224x224, size: {len(img_base64)} bytes)")
    except Exception as e:
        print(f"✗ Image creation failed: {e}")
        return
    
    # Test 4: Test analyze endpoint
    print("\n[TEST 4] Testing /analyze endpoint...")
    try:
        payload = {
            "image": f"data:image/jpeg;base64,{img_base64}",
            "enable_stability": False
        }
        
        response = requests.post(
            f"{backend_url}/analyze",
            json=payload,
            timeout=30,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        data = response.json()
        print(f"\n✓ Response received:")
        print(json.dumps(data, indent=2))
        
        if data.get("success"):
            print("\n✓✓✓ ANALYSIS SUCCESSFUL ✓✓✓")
            if "skin_analysis" in data:
                print(f"  Skin Type: {data['skin_analysis'].get('skin_type', 'N/A')}")
            if "face_detection" in data:
                print(f"  Face Detected: {data['face_detection'].get('detected', 'N/A')}")
        else:
            print(f"\n✗ Analysis failed: {data.get('error', 'Unknown error')}")
            print(f"Errors: {data.get('errors', [])}")
            print(f"Warnings: {data.get('warnings', [])}")
            
    except requests.exceptions.JSONDecodeError as e:
        print(f"✗ JSON Decode Error: {e}")
        print(f"Response text: {response.text[:500]}")
    except requests.exceptions.Timeout:
        print(f"✗ Request Timeout (30 seconds exceeded)")
    except Exception as e:
        print(f"✗ Request failed: {e}")
    
    # Test 5: Check CORS configuration
    print("\n[TEST 5] Checking CORS configuration...")
    try:
        response = requests.options(
            f"{backend_url}/analyze",
            timeout=5,
            headers={"Origin": "http://localhost:3000"}
        )
        cors_origin = response.headers.get('Access-Control-Allow-Origin', 'Not set')
        cors_methods = response.headers.get('Access-Control-Allow-Methods', 'Not set')
        print(f"✓ CORS Origin: {cors_origin}")
        print(f"✓ CORS Methods: {cors_methods}")
    except Exception as e:
        print(f"⚠ CORS check failed: {e}")
    
    # Test 6: Check frontend configuration
    print("\n[TEST 6] Frontend configuration check...")
    try:
        with open("frontend/config.js", "r") as f:
            config_content = f.read()
            if "BACKEND_URL" in config_content:
                print("✓ Frontend has BACKEND_URL configured")
                if "localhost:8000" in config_content:
                    print("✓ Backend URL is set to localhost:8000")
            else:
                print("⚠ BACKEND_URL not found in config")
    except Exception as e:
        print(f"⚠ Could not read config: {e}")
    
    print("\n" + "=" * 60)
    print("DIAGNOSTICS COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    test_connection()
