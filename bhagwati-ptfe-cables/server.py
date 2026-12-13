#!/usr/bin/env python3
"""
Bhagwati PTFE Cables - Local Development Server
Provides static file serving and /api/enquiries endpoint.
Zero external dependencies (uses standard library http.server).
"""

import http.server
import socketserver
import json
import os
import sys
import webbrowser
from datetime import datetime

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(DIRECTORY, "enquiries.json")

class BhagwatiHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_POST(self):
        if self.path == "/api/enquiries":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            
            try:
                enquiry = json.loads(post_data.decode("utf-8"))
                enquiry["server_received_at"] = datetime.now().isoformat()
                enquiry["client_ip"] = self.client_address[0]
                
                # Load existing or initialize
                enquiries = []
                if os.path.exists(DATA_FILE):
                    try:
                        with open(DATA_FILE, "r", encoding="utf-8") as f:
                            enquiries = json.load(f)
                    except Exception:
                        enquiries = []
                
                enquiries.append(enquiry)
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(enquiries, f, indent=2, ensure_ascii=False)
                
                print(f"[NEW ENQUIRY] From {enquiry.get('name')} ({enquiry.get('company')}) - Product: {enquiry.get('product')}")
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                response = {"status": "success", "message": "Enquiry recorded successfully"}
                self.wfile.write(json.dumps(response).encode("utf-8"))
            except Exception as e:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                response = {"status": "error", "message": str(e)}
                self.wfile.write(json.dumps(response).encode("utf-8"))
        else:
            self.send_error(404, "Endpoint not found")

    def do_GET(self):
        if self.path == "/api/enquiries":
            enquiries = []
            if os.path.exists(DATA_FILE):
                try:
                    with open(DATA_FILE, "r", encoding="utf-8") as f:
                        enquiries = json.load(f)
                except Exception:
                    enquiries = []
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(enquiries, indent=2).encode("utf-8"))
        else:
            super().do_GET()

def run_server():
    os.chdir(DIRECTORY)
    with socketserver.TCPServer(("", PORT), BhagwatiHandler) as httpd:
        url = f"http://localhost:{PORT}"
        print("=" * 60)
        print(f" Bhagwati PTFE Cables Server is running at: {url}")
        print(f" Local directory: {DIRECTORY}")
        print(f" Enquiries will be saved to: {DATA_FILE}")
        print(" Press Ctrl+C to stop.")
        print("=" * 60)
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()
