"""
Multi-Frame Analyzer - Frontend Integration Examples
=====================================================

This file provides code examples for integrating multi-frame averaging
into web, mobile, and desktop applications.
"""

# ==================== JAVASCRIPT / WEB ====================

js_web_example = """
// Modern JavaScript Web Application

class FaceAnalyzerWithMultiFrame {
  constructor(apiUrl = 'http://localhost:8000') {
    this.apiUrl = apiUrl;
  }

  /**
   * Capture N frames from video stream
   * @param {HTMLVideoElement} videoElement - Video stream element
   * @param {number} frameCount - Number of frames to capture (default: 5)
   * @param {number} duration - Duration in seconds (default: 1.0)
   */
  async captureFrames(videoElement, frameCount = 5, duration = 1.0) {
    const frames = [];
    const interval = (duration * 1000) / frameCount;

    for (let i = 0; i < frameCount; i++) {
      const canvas = document.createElement('canvas');
      canvas.width = videoElement.videoWidth;
      canvas.height = videoElement.videoHeight;
      
      const ctx = canvas.getContext('2d');
      ctx.drawImage(videoElement, 0, 0);
      
      // Convert to base64
      const base64 = canvas.toDataURL('image/jpeg', 0.9).split(',')[1];
      frames.push(base64);
      
      // Wait before capturing next frame
      if (i < frameCount - 1) {
        await new Promise(resolve => setTimeout(resolve, interval));
      }
    }

    return frames;
  }

  /**
   * Analyze with multi-frame averaging
   */
  async analyzeMultiFrame(frames) {
    try {
      const response = await fetch(`${this.apiUrl}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          multi_frame: true,
          images: frames
        })
      });

      const result = await response.json();
      
      if (result.success) {
        return {
          faceShape: result.face_analysis.face_shape,
          shapeConfidence: result.face_analysis.face_shape_confidence,
          skinType: result.skin_analysis.skin_type,
          skinConfidence: result.skin_analysis.confidence,
          recommendations: result.recommendations,
          frameCount: result.multi_frame_analysis.frame_count,
          metrics: result.metrics
        };
      } else {
        throw new Error(result.error || 'Analysis failed');
      }
    } catch (error) {
      console.error('Analysis error:', error);
      throw error;
    }
  }

  /**
   * Full pipeline: capture -> analyze
   */
  async captureAndAnalyze(videoElement) {
    console.log('Starting multi-frame capture...');
    
    const frames = await this.captureFrames(videoElement, 5, 1.0);
    console.log(`Captured ${frames.length} frames`);
    
    console.log('Analyzing frames...');
    const result = await this.analyzeMultiFrame(frames);
    
    return result;
  }
}

// Usage
const analyzer = new FaceAnalyzerWithMultiFrame();
const video = document.querySelector('video');
const analyzeBtn = document.querySelector('#analyze-btn');

analyzeBtn.addEventListener('click', async () => {
  try {
    const result = await analyzer.captureAndAnalyze(video);
    
    document.querySelector('#face-shape').textContent = result.faceShape;
    document.querySelector('#shape-confidence').textContent = 
      (result.shapeConfidence * 100).toFixed(1) + '%';
    document.querySelector('#skin-type').textContent = result.skinType;
    document.querySelector('#skin-confidence').textContent = 
      (result.skinConfidence * 100).toFixed(1) + '%';
    
    console.log('✅ Analysis complete!', result);
  } catch (error) {
    alert('Error: ' + error.message);
  }
});
"""


# ==================== REACT EXAMPLE ====================

react_example = """
import React, { useRef, useState } from 'react';

const FaceAnalyzerComponent = () => {
  const videoRef = useRef(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);

  const captureFrames = async (frameCount = 5, duration = 1.0) => {
    const frames = [];
    const interval = (duration * 1000) / frameCount;
    const video = videoRef.current;

    for (let i = 0; i < frameCount; i++) {
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0);
      
      const base64 = canvas.toDataURL('image/jpeg', 0.9).split(',')[1];
      frames.push(base64);
      
      if (i < frameCount - 1) {
        await new Promise(resolve => setTimeout(resolve, interval));
      }
    }

    return frames;
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      const frames = await captureFrames(5, 1.0);
      
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          multi_frame: true,
          images: frames
        })
      });

      const data = await response.json();
      
      if (data.success) {
        setResult({
          faceShape: data.face_analysis.face_shape,
          shapeConfidence: (data.face_analysis.face_shape_confidence * 100).toFixed(1),
          skinType: data.skin_analysis.skin_type,
          skinConfidence: (data.skin_analysis.confidence * 100).toFixed(1),
          frameCount: data.multi_frame_analysis.frame_count
        });
      }
    } catch (error) {
      console.error('Error:', error);
      alert('Analysis failed: ' + error.message);
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="analyzer">
      <video ref={videoRef} autoPlay playsInline></video>
      
      <button 
        onClick={handleAnalyze} 
        disabled={analyzing}
        className="analyze-btn"
      >
        {analyzing ? 'Analyzing...' : 'Analyze (5 Frames)'}
      </button>

      {result && (
        <div className="results">
          <h3>Results (Multi-Frame)</h3>
          <p>Face Shape: <strong>{result.faceShape}</strong> ({result.shapeConfidence}%)</p>
          <p>Skin Type: <strong>{result.skinType}</strong> ({result.skinConfidence}%)</p>
          <p>Frames Analyzed: <strong>{result.frameCount}</strong></p>
        </div>
      )}
    </div>
  );
};

export default FaceAnalyzerComponent;
"""


# ==================== PYTHON / MOBILE ====================

python_example = """
import requests
import base64
import time
from typing import List

class FaceAnalyzerClient:
    def __init__(self, api_url: str = 'http://localhost:8000'):
        self.api_url = api_url
    
    def encode_image(self, image_path: str) -> str:
        '''Load image and encode to base64'''
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    
    def analyze_single(self, image_path: str) -> dict:
        '''Single frame analysis'''
        image_base64 = self.encode_image(image_path)
        
        response = requests.post(
            f'{self.api_url}/analyze',
            json={'image': image_base64}
        )
        
        return response.json()
    
    def analyze_multi_frame(self, image_paths: List[str]) -> dict:
        '''Multi-frame analysis with averaging'''
        print(f'[*] Loading {len(image_paths)} frames...')
        
        frames = []
        for idx, path in enumerate(image_paths):
            print(f'    Frame {idx + 1}/{len(image_paths)}: {path}')
            frames.append(self.encode_image(path))
        
        print(f'[*] Sending to server for analysis...')
        
        response = requests.post(
            f'{self.api_url}/analyze',
            json={
                'multi_frame': True,
                'images': frames
            }
        )
        
        result = response.json()
        
        if result.get('success'):
            print('[✓] Analysis successful!')
            self._print_results(result)
        else:
            print(f'[✗] Error: {result.get("error")}')
        
        return result
    
    def _print_results(self, result: dict):
        '''Pretty print results'''
        fa = result['face_analysis']
        sa = result['skin_analysis']
        mfa = result.get('multi_frame_analysis', {})
        
        print(f'\\n{"="*50}')
        print('MULTI-FRAME ANALYSIS RESULTS')
        print(f'{"="*50}')
        
        if mfa.get('enabled'):
            print(f'Frames Analyzed: {mfa.get("frame_count", 0)}')
            print(f'Method: {mfa.get("aggregation_method")}')
            print()
        
        print(f'Face Shape: {fa["face_shape"]} '
              f'({fa.get("face_shape_confidence", 0):.0%} confidence)')
        print(f'Skin Type: {sa["skin_type"]} '
              f'({sa["confidence"]:.0%} confidence)')
        print()
        print(f'Reasoning: {sa.get("reasoning", "N/A")}')
        print(f'{"="*50}\\n')


# Usage
client = FaceAnalyzerClient()

# Single frame
# result = client.analyze_single('photo.jpg')

# Multi-frame (5 photos)
result = client.analyze_multi_frame([
    'frame_1.jpg',
    'frame_2.jpg',
    'frame_3.jpg',
    'frame_4.jpg',
    'frame_5.jpg'
])

print(f'Result: {result["skin_analysis"]["skin_type"]}')
"""


# ==================== FLUTTER / DART ====================

dart_example = """
import 'dart:io';
import 'package:http/http.dart' as http;
import 'package:image/image.dart' as img;
import 'dart:convert';

class FaceAnalyzer {
  final String apiUrl;
  
  FaceAnalyzer({this.apiUrl = 'http://localhost:8000'});
  
  // Encode image to base64
  String _encodeImage(File imageFile) {
    final bytes = imageFile.readAsBytesSync();
    return base64Encode(bytes);
  }
  
  // Multi-frame analysis
  Future<Map<String, dynamic>> analyzeMultiFrame(
    List<File> imageFiles, {
    Duration delay = const Duration(milliseconds: 200),
  }) async {
    print('[*] Encoding ${imageFiles.length} frames...');
    
    final frames = <String>[];
    for (int i = 0; i < imageFiles.length; i++) {
      frames.add(_encodeImage(imageFiles[i]));
      
      if (i < imageFiles.length - 1) {
        await Future.delayed(delay);
      }
    }
    
    print('[*] Sending to server...');
    
    final response = await http.post(
      Uri.parse('$apiUrl/analyze'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'multi_frame': true,
        'images': frames,
      }),
    );
    
    if (response.statusCode == 200) {
      final result = jsonDecode(response.body);
      print('[✓] Analysis complete');
      return result;
    } else {
      throw Exception('Analysis failed: ${response.statusCode}');
    }
  }
  
  // Print results
  void printResults(Map<String, dynamic> result) {
    final fa = result['face_analysis'] as Map;
    final sa = result['skin_analysis'] as Map;
    
    print('\\n' + '='*50);
    print('FACE ANALYSIS');
    print('='*50);
    print('Face Shape: ${fa['face_shape']} '
          '(${(fa['face_shape_confidence'] as double * 100).toStringAsFixed(1)}%)');
    print('\\n' + '='*50);
    print('SKIN ANALYSIS');
    print('='*50);
    print('Skin Type: ${sa['skin_type']} '
          '(${(sa['confidence'] as double * 100).toStringAsFixed(1)}%)');
    print('='*50 + '\\n');
  }
}

// Usage
void main() async {
  final analyzer = FaceAnalyzer();
  
  final frames = [
    File('frame_1.jpg'),
    File('frame_2.jpg'),
    File('frame_3.jpg'),
    File('frame_4.jpg'),
    File('frame_5.jpg'),
  ];
  
  try {
    final result = await analyzer.analyzeMultiFrame(frames);
    analyzer.printResults(result);
  } catch (e) {
    print('Error: $e');
  }
}
"""


# ==================== SWIFT / IOS ====================

swift_example = """
import Foundation
import AVFoundation

class FaceAnalyzer {
    let apiURL = "http://localhost:8000"
    
    func encodeImage(_ imageData: Data) -> String {
        return imageData.base64EncodedString()
    }
    
    func analyzeMultiFrame(
        images: [UIImage],
        completion: @escaping (Result<AnalysisResult, Error>) -> Void
    ) {
        let frameData = images.compactMap { image -> String? in
            guard let jpegData = image.jpegData(compressionQuality: 0.9) else {
                return nil
            }
            return encodeImage(jpegData)
        }
        
        guard frameData.count == images.count else {
            completion(.failure(NSError(domain: "Encoding failed", code: -1)))
            return
        }
        
        var request = URLRequest(url: URL(string: "\\(apiURL)/analyze")!)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let payload: [String: Any] = [
            "multi_frame": true,
            "images": frameData
        ]
        
        request.httpBody = try? JSONSerialization.data(
            withJSONObject: payload,
            options: .prettyPrinted
        )
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            
            guard let data = data,
                  let json = try? JSONDecoder().decode(
                    AnalysisResponse.self,
                    from: data
                  ) else {
                completion(.failure(NSError(domain: "Decode failed", code: -1)))
                return
            }
            
            let result = AnalysisResult(
                faceShape: json.face_analysis.face_shape,
                skinType: json.skin_analysis.skin_type,
                confidence: json.skin_analysis.confidence
            )
            
            completion(.success(result))
        }.resume()
    }
}

// Models
struct AnalysisResult {
    let faceShape: String
    let skinType: String
    let confidence: Double
}

struct AnalysisResponse: Codable {
    let success: Bool
    let face_analysis: FaceAnalysis
    let skin_analysis: SkinAnalysis
}

struct FaceAnalysis: Codable {
    let face_shape: String
    let face_shape_confidence: Double
}

struct SkinAnalysis: Codable {
    let skin_type: String
    let confidence: Double
}

// Usage
let analyzer = FaceAnalyzer()
analyzer.analyzeMultiFrame(images: [image1, image2, image3, image4, image5]) { result in
    switch result {
    case .success(let data):
        print("✓ \(data.skinType) (\(Int(data.confidence * 100))%)")
    case .failure(let error):
        print("✗ Error: \\(error)")
    }
}
"""


if __name__ == '__main__':
    # Print all examples
    print("="*70)
    print("MULTI-FRAME ANALYZER - INTEGRATION EXAMPLES")
    print("="*70)
    
    examples = {
        'JavaScript/Web': js_web_example,
        'React': react_example,
        'Python': python_example,
        'Flutter/Dart': dart_example,
        'Swift/iOS': swift_example,
    }
    
    for name, code in examples.items():
        print(f"\\n{'='*70}")
        print(f"{name.upper()}")
        print('='*70)
        print(code)
