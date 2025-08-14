#!/usr/bin/env python3
"""
Simple HTTP Server for StudyMate AI Website
"""

import http.server
import socketserver
import webbrowser
import os
import sys
from pathlib import Path

class StudyMateHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP request handler for StudyMate website."""
    
    def end_headers(self):
        # Add CORS headers for local development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        # Serve index.html for root path
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()
    
    def log_message(self, format, *args):
        # Custom logging format
        print(f"[StudyMate Server] {format % args}")

def find_free_port(start_port=8000, max_attempts=10):
    """Find a free port starting from start_port."""
    import socket
    
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    
    raise RuntimeError(f"Could not find a free port in range {start_port}-{start_port + max_attempts}")

def main():
    """Main function to start the StudyMate server."""
    
    # Check if required files exist
    required_files = ['index.html', 'styles.css', 'script.js']
    missing_files = [f for f in required_files if not Path(f).exists()]
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease ensure all files are in the current directory.")
        sys.exit(1)
    
    try:
        # Find a free port
        port = find_free_port()
        
        # Create server
        with socketserver.TCPServer(("", port), StudyMateHTTPRequestHandler) as httpd:
            print("=" * 60)
            print("🎓 StudyMate AI - Local Development Server")
            print("=" * 60)
            print(f"📍 Server running at: http://localhost:{port}")
            print(f"📁 Serving files from: {os.getcwd()}")
            print("🌐 Opening browser automatically...")
            print("⚡ Press Ctrl+C to stop the server")
            print("=" * 60)
            
            # Open browser automatically
            webbrowser.open(f'http://localhost:{port}')
            
            # Start serving
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n\n🛑 Server stopped by user")
                print("👋 Thank you for using StudyMate AI!")
                
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
