// ==================== CONFIGURATION ====================
// Get backend URL from environment or use default
const BACKEND_URL = window.BACKEND_URL || 
  (new URL(window.location.href).hostname === 'localhost' ? 'http://localhost:8000' : '/api');

// API Configuration
const API_CONFIG = {
  TIMEOUT: 30000,        // 30 seconds
  MAX_RETRIES: 3,
  RETRY_DELAY: 1000,     // 1 second
  ENDPOINT: '/analyze'
};

// Validation helpers
function validateImageData(imageData) {
  if (!imageData) throw new Error("No image data");
  if (imageData.length < 100) throw new Error("Image too small");
  if (!imageData.startsWith("data:image")) throw new Error("Invalid image format");
  return true;
}

function validateVideoReady(video) {
  if (!video.videoWidth || !video.videoHeight) {
    throw new Error("Camera not ready. Please wait for camera to load.");
  }
  return true;
}

// Fetch with timeout and retry
async function fetchWithRetry(url, options = {}) {
  let lastError;
  
  for (let attempt = 1; attempt <= API_CONFIG.MAX_RETRIES; attempt++) {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);
      
      const response = await fetch(url, {
        ...options,
        signal: controller.signal
      });
      
      clearTimeout(timeoutId);
      
      if (!response.ok) {
        throw new Error(`Server error (${response.status}): ${response.statusText}`);
      }
      
      return response;
    } catch (error) {
      lastError = error;
      
      if (error.name === 'AbortError') {
        lastError = new Error(`Request timeout after ${API_CONFIG.TIMEOUT}ms`);
      }
      
      if (attempt < API_CONFIG.MAX_RETRIES) {
        const delay = API_CONFIG.RETRY_DELAY * attempt;
        console.warn(`Retry ${attempt}/${API_CONFIG.MAX_RETRIES} after ${delay}ms:`, lastError.message);
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }
  }
  
  throw lastError;
}

// ==================== OLD CODE (COMMENTED OUT) ====================
// const video = document.getElementById("video");
// const canvas = document.getElementById("canvas");
// const ctx = canvas.getContext("2d");
// const result = document.getElementById("result");
// const analyzeBtn = document.getElementById("analyze");

// navigator.mediaDevices.getUserMedia({ video: true })
// .then(stream => video.srcObject = stream);

// function getFaceShape(landmarks) {
//   const jaw = distance(landmarks[234], landmarks[454]);
//   const height = distance(landmarks[10], landmarks[152]);
//   const ratio = jaw / height;

//   if (ratio > 0.75) return "Round";
//   if (ratio < 0.6) return "Long";
//   return "Oval";
// }

// function distance(a, b) {
//   return Math.hypot(a.x - b.x, a.y - b.y);
// }

// const faceMesh = new FaceMesh({
//   locateFile: f => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${f}`
// });

// faceMesh.setOptions({ maxNumFaces: 1 });

// let faceShape = "Unknown";

// faceMesh.onResults(res => {
//   if (res.multiFaceLandmarks.length) {
//     faceShape = getFaceShape(res.multiFaceLandmarks[0]);
//   }
// });

// const camera = new Camera(video, {
//   onFrame: async () => {
//     await faceMesh.send({ image: video });
//   }
// });
// camera.start();

// analyzeBtn.onclick = async () => {
//   try {
//     if (!video.videoWidth || !video.videoHeight) {
//       alert("Video not ready. Please wait for camera to load.");
//       return;
//     }

//     canvas.width = video.videoWidth;
//     canvas.height = video.videoHeight;
//     ctx.drawImage(video, 0, 0);
    
//     const imageData = canvas.toDataURL("image/jpeg");
//     if (!imageData || imageData.length < 100) {
//       alert("Failed to capture image. Please try again.");
//       return;
//     }

//     result.innerHTML = "⏳ Analyzing...";

//     const response = await fetch("http://localhost:8000/analyze", {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({ 
//         image: imageData,
//         face_shape: faceShape
//       })
//     });

//     console.log("Response status:", response.status);
//     const responseText = await response.text();
//     console.log("Response text:", responseText);
    
//     if (!response.ok) {
//       result.innerHTML = `❌ Server Error (${response.status}): ${responseText}`;
//       return;
//     }

//     let data;
//     try {
//       data = JSON.parse(responseText);
//     } catch (e) {
//       result.innerHTML = `❌ Invalid response: ${responseText}`;
//       console.error("Parse error:", e);
//       return;
//     }
    
//     console.log("Parsed response:", data);
    
//     if (data.success) {
//       const skin_type = data.skin_analysis.skin_type;
//       const confidence = (data.skin_analysis.confidence * 100).toFixed(1);
//       const routine = data.recommendations[skin_type] ? 
//         `${data.recommendations[skin_type].morning[0]}` : 'N/A';
      
//       result.innerHTML = `
//         <h3>✅ Analysis Complete</h3>
//         <p><b>Face Shape:</b> ${faceShape}</p>
//         <p><b>Skin Type:</b> ${skin_type}</p>
//         <p><b>Confidence:</b> ${confidence}%</p>
//         <p><b>Recommendation:</b> ${routine}</p>
//       `;
//     } else {
//       result.innerHTML = `❌ Analysis failed: ${data.error || 'Unknown error'}`;
//     }
//   } catch (error) {
//     result.innerHTML = `❌ Error: ${error.message}`;
//     console.error("Fetch error:", error);
//   }
// };





// new part
const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const result = document.getElementById("result");
const analyzeBtn = document.getElementById("analyze");

// Initialize camera with fallback constraints
async function initializeCamera() {
  try {
    // Try with ideal constraints first
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: "user"
        } 
      });
    } catch (err) {
      console.warn("Ideal constraints failed, trying basic constraints...", err);
      // Fallback to basic video without size constraints
      stream = await navigator.mediaDevices.getUserMedia({ 
        video: { facingMode: "user" }
      });
    }

    video.srcObject = stream;
    
    // Wait for video metadata to load
    await new Promise((resolve) => {
      video.onloadedmetadata = () => {
        console.log("Camera ready:", video.videoWidth, "x", video.videoHeight);
        result.innerHTML = '<div class="status ready">✅ Camera ready! Click "Analyze Face" to start</div>';
        resolve();
      };
    });

    // After video is ready, initialize MediaPipe
    initializeMediaPipe();

  } catch (err) {
    console.error("Camera initialization error:", err);
    const errorMsg = err.name === "NotAllowedError" 
      ? "❌ Camera access denied. Please allow camera permissions in your browser." 
      : err.name === "NotFoundError"
      ? "❌ No camera found on this device."
      : `❌ Camera error: ${err.message}`;
    
    result.innerHTML = `<div class="status error">${errorMsg}</div>`;
  }
}

// Initialize MediaPipe after camera is ready
function initializeMediaPipe() {
  try {
    if (!video.srcObject) {
      console.warn("No video stream available for MediaPipe");
      return;
    }

    let faceMesh = new FaceMesh({
      locateFile: f => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${f}`
    });

    faceMesh.setOptions({ 
      maxNumFaces: 1,
      refineLandmarks: false,
      minDetectionConfidence: 0.5,
      minTrackingConfidence: 0.5
    });

    faceMesh.onResults(res => {
      if (res.multiFaceLandmarks && res.multiFaceLandmarks.length > 0) {
        faceShape = getFaceShape(res.multiFaceLandmarks[0]);
      }
    });

    const camera = new Camera(video, {
      onFrame: async () => {
        try {
          await faceMesh.send({ image: video });
        } catch (e) {
          console.error("MediaPipe error:", e);
        }
      }
    });

    camera.start();
    console.log("MediaPipe Face Detection started");
  } catch (e) {
    console.warn("MediaPipe initialization failed:", e);
    console.warn("Face shape detection disabled, using default");
  }
}

// Face shape detection using MediaPipe
function getFaceShape(landmarks) {
  try {
    const jaw = distance(landmarks[234], landmarks[454]);
    const height = distance(landmarks[10], landmarks[152]);
    const ratio = jaw / height;

    if (ratio > 0.8) return "Round";
    if (ratio < 0.55) return "Long";
    if (ratio > 0.72 && ratio < 0.78) return "Square";
    return "Oval";
  } catch (e) {
    return "Oval";
  }
}

function distance(a, b) {
  return Math.hypot(a.x - b.x, a.y - b.y);
}

// Initialize MediaPipe Face Mesh
let faceMesh = null;
let faceShape = "Unknown";

// Start camera initialization
initializeCamera();

// Format probabilities for display
function formatProbabilities(probs) {
  const entries = Object.entries(probs)
    .sort((a, b) => b[1] - a[1])
    .map(([type, prob]) => {
      const percentage = (prob * 100).toFixed(1);
      const isSelected = percentage > 30;
      return `
        <div class="prob-item ${isSelected ? 'selected' : ''}">
          <span class="prob-label">${type}</span>
          <div class="prob-bar-container">
            <div class="prob-bar" style="width: ${percentage}%"></div>
          </div>
          <span class="prob-value">${percentage}%</span>
        </div>
      `;
    });
  
  return `<div class="probabilities">${entries.join('')}</div>`;
}

// Display analysis results
function displayResults(data) {
  const skin = data.skin_analysis || {};
  const face = data.face_analysis || data.face_detection || {};
  const recs = data.recommendations || {};
  const features = data.image_features || data.quality_assessment || {};

  // Normalize recommendation keys from different backend versions
  const recsMorning = recs.morning || recs.morning_routine || [];
  const recsEvening = recs.evening || recs.evening_routine || [];
  const recsTips = recs.tips || recs.personalized_notes || recs.evidence || [];
  const recsDescription = recs.description || recs.disclaimer || '';

  // Safe accessors with fallbacks to avoid "reading 'description' of undefined" errors
  const faceShape = face.face_shape || face?.shape || 'Unknown';
  const shapeDescription = face?.shape_info?.description || 'No description available.';
  const shapeCharacteristics = face?.shape_info?.characteristics || [];
  const shapeStyling = face?.shape_info?.styling_tips || [];

  const skinType = skin.skin_type || (data.skin_analysis && data.skin_analysis.skin_type) || 'Unknown';
  const skinConfidence = (typeof skin.confidence === 'number') ? `${(skin.confidence * 100).toFixed(1)}%` : (skin.confidence || 'N/A');
  const probs = skin.probabilities || {};

  result.innerHTML = `
    <div class="results-container">
      <h2>✨ Analysis Complete</h2>

      <!-- Profile Summary -->
      <div class="result-section">
        <h3>👤 Your Profile</h3>
        <div class="profile-info">
          <div class="info-item">
            <span class="label">Face Shape</span>
            <span class="value highlight">${faceShape}</span>
          </div>
          <div class="info-item">
            <span class="label">Skin Type</span>
            <span class="value highlight">${skinType}</span>
          </div>
          <div class="info-item">
            <span class="label">Confidence</span>
            <span class="value">${skinConfidence}</span>
          </div>
        </div>
      </div>

      <!-- Face Shape Details -->
      <div class="result-section collapsible">
        <h3 onclick="toggleSection(this)">
          🔍 Face Shape Details
          <span class="toggle-icon">▼</span>
        </h3>
        <div class="section-content">
          <p><strong>Description:</strong> ${shapeDescription}</p>
          <p><strong>Characteristics:</strong></p>
          <ul>
            ${(shapeCharacteristics || []).map(c => `<li>${c}</li>`).join('')}
          </ul>
          <p><strong>Styling Tips:</strong></p>
          <ul>
            ${(shapeStyling || []).map(t => `<li>${t}</li>`).join('')}
          </ul>
        </div>
      </div>

      <!-- Skin Analysis -->
      <div class="result-section">
        <h3>🔬 Skin Analysis</h3>
        <p><strong>${skinType} Skin:</strong> ${recsDescription}</p>
        
        <h4 style="margin-top: 15px; margin-bottom: 10px;">Probability Distribution</h4>
        ${formatProbabilities(probs)}

        <div class="analysis-grid" style="margin-top: 15px;">
          <div class="analysis-item">
            <span class="analysis-icon">✨</span>
            <div>
              <div class="analysis-label">Shine Level</div>
              <div class="analysis-value">${skin?.details?.shine_level || skin?.analysis_details?.shine_level || 'N/A'}</div>
            </div>
          </div>
          <div class="analysis-item">
            <span class="analysis-icon">🎨</span>
            <div>
              <div class="analysis-label">Texture</div>
              <div class="analysis-value">${skin?.details?.texture_level || skin?.analysis_details?.texture_level || 'N/A'}</div>
            </div>
          </div>
          <div class="analysis-item">
            <span class="analysis-icon">🌈</span>
            <div>
              <div class="analysis-label">Saturation</div>
              <div class="analysis-value">${skin?.details?.saturation_level || skin?.analysis_details?.saturation_level || 'N/A'}</div>
            </div>
          </div>
          <div class="analysis-item">
            <span class="analysis-icon">💡</span>
            <div>
              <div class="analysis-label">Brightness</div>
              <div class="analysis-value">${skin?.details?.brightness_level || skin?.analysis_details?.brightness_level || 'N/A'}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recommendations -->
      <div class="result-section">
        <h3>💆‍♀️ Skincare Routine</h3>
        
        <h4 style="margin-bottom: 10px;">☀️ Morning Routine</h4>
        <ul class="routine-list">
          ${recsMorning.map(item => `<li>${item}</li>`).join('')}
        </ul>

        <h4 style="margin-top: 20px; margin-bottom: 10px;">🌙 Evening Routine</h4>
        <ul class="routine-list">
          ${recsEvening.map(item => `<li>${item}</li>`).join('')}
        </ul>

        <h4 style="margin-top: 20px; margin-bottom: 10px;">💡 Pro Tips</h4>
        <ul class="routine-list">
          ${recsTips.map(tip => `<li>⭐ ${tip}</li>`).join('')}
        </ul>
      </div>

      <!-- Technical Details (Collapsible) -->
      <div class="result-section collapsible">
        <h3 onclick="toggleSection(this)">
          🔧 Technical Details
          <span class="toggle-icon">▼</span>
        </h3>
        <div class="section-content" style="display: none;">
          <div class="tech-grid">
            <div class="tech-item">
              <div class="tech-label">Brightness</div>
              <div class="tech-value">${features.brightness ? Math.round(features.brightness) : (data.quality_assessment?.brightness ? Math.round(data.quality_assessment.brightness) : 'N/A')}/255</div>
            </div>
            <div class="tech-item">
              <div class="tech-label">Shine Level</div>
              <div class="tech-value">${features.shine_level || features.shine_percentage || 'N/A'}%</div>
            </div>
            <div class="tech-item">
              <div class="tech-label">Texture Score</div>
              <div class="tech-value">${features.texture_score || features.texture_variance || 'N/A'}</div>
            </div>
            <div class="tech-item">
              <div class="tech-label">Saturation</div>
              <div class="tech-value">${features.saturation || features.s_mean || 'N/A'}/255</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  // Scroll to results
  result.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Toggle collapsible sections
function toggleSection(header) {
  const content = header.nextElementSibling;
  const icon = header.querySelector('.toggle-icon');
  
  if (content.style.display === 'none' || !content.style.display) {
    content.style.display = 'block';
    icon.style.transform = 'rotate(180deg)';
  } else {
    content.style.display = 'none';
    icon.style.transform = 'rotate(0deg)';
  }
}

// Main analyze function
analyzeBtn.onclick = async () => {
  try {
    // Validate video is ready
    validateVideoReady(video);

    // Disable button during analysis
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "⏳ Analyzing...";

    // Capture image from video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    
    const imageData = canvas.toDataURL("image/jpeg", 0.8);
    
    // Validate image data
    validateImageData(imageData);

    // Show analyzing status
    result.innerHTML = '<div class="status loading">⏳ Analyzing your face and skin...<br><small>This may take a few seconds</small></div>';

    // Send to backend with retry logic
    console.log(`Sending request to ${BACKEND_URL}${API_CONFIG.ENDPOINT}`);
    const response = await fetchWithRetry(`${BACKEND_URL}${API_CONFIG.ENDPOINT}`, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ 
        image: imageData,
        enable_stability: true
      })
    });

    console.log("Response status:", response.status);
    
    const data = await response.json();
    console.log("Analysis result:", data);
    
    if (data.success) {
      displayResults(data);
    } else {
      throw new Error(data.error || "Analysis failed");
    }

  } catch (error) {
    console.error("Analysis error:", error);
    console.error("Error stack:", error.stack);
    
    let errorMsg = error.message;
    let suggestions = [];
    
    // Specific error handling
    if (error.message.includes('fetch') || error.message.includes('Failed')) {
      suggestions.push("✓ Verify backend is running: `python -m uvicorn backend_production:app --reload`");
      suggestions.push("✓ Check http://localhost:8000/docs is accessible");
      suggestions.push("✓ Try using a local web server instead of file:// protocol");
    } else if (error.message.includes('timeout')) {
      suggestions.push("✓ Backend is slow - try again");
      suggestions.push("✓ Check your internet connection");
    }
    
    result.innerHTML = `
      <div class="status error">
        ❌ ${errorMsg}
        <br><br>
        <strong>Troubleshooting:</strong>
        <ul style="text-align: left; margin: 10px auto; max-width: 400px;">
          ${suggestions.map(s => `<li>${s}</li>`).join('')}
          <li>Check browser console for more details (F12)</li>
          <li>Ensure your face is clearly visible</li>
          <li>Try refreshing the page</li>
        </ul>
      </div>
    `;
  } finally {
    // Re-enable button
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "📸 Analyze Face";
  }
};

// Make toggle function globally available
window.toggleSection = toggleSection;