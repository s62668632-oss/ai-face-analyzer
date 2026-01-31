/**
 * Frontend Configuration
 * Set backend URL and other API settings
 */

// Detect environment and set backend URL
function getBackendUrl() {
  const hostname = window.location.hostname;
  const protocol = window.location.protocol;
  
  console.log('Detected protocol:', protocol, 'hostname:', hostname);
  
  // Local file or localhost - default to localhost:8000
  if (!hostname || hostname === 'localhost' || hostname === '127.0.0.1' || protocol === 'file:') {
    return 'http://localhost:8000';
  }
  
  // Production - adjust based on your deployment
  if (protocol === 'https:') {
    return `https://${hostname}:8000`;
  }
  
  return `http://${hostname}:8000`;
}

// Set global configuration
window.BACKEND_URL = window.BACKEND_URL || getBackendUrl();

console.log('✓ Backend URL configured:', window.BACKEND_URL);
