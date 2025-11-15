"""
Script untuk serve frontend dengan Python HTTP Server
"""
import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

PORT = 8000
FRONTEND_DIR = Path(__file__).parent / 'frontend'

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

def main():
    """Main function to serve frontend"""
    os.chdir(FRONTEND_DIR)
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        url = f"http://localhost:{PORT}"
        print("=" * 60)
        print("FRONTEND SERVER")
        print("=" * 60)
        print(f"\n🌐 Frontend berjalan di: {url}")
        print(f"📁 Directory: {FRONTEND_DIR}")
        print("\nTekan Ctrl+C untuk menghentikan server\n")
        print("=" * 60)
        
        # Open browser automatically
        try:
            webbrowser.open(url)
        except:
            pass
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer dihentikan.")
            httpd.shutdown()

if __name__ == '__main__':
    main()

