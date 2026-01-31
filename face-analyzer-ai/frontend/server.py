#!/usr/bin/env python3
"""
Simple HTTP server for frontend development
Serves the frontend on http://localhost:5500
"""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 5500
FRONTEND_DIR = Path(__file__).parent

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)
    
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")

if __name__ == "__main__":
    os.chdir(FRONTEND_DIR)
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"✓ Frontend Server Running")
        print(f"🌐 http://localhost:{PORT}")
        print(f"📁 Serving: {FRONTEND_DIR}")
        print(f"\nPress Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✓ Server stopped")
