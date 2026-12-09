#!/usr/bin/env python3
"""
Web-based Gazebo Simulation Viewer
Provides a web interface to view NIDAR simulation in Chrome
"""

import http.server
import socketserver
import json
import os
import subprocess

PORT = 8080

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

class GazeboDataGetter:
    """Fetch data from Gazebo simulation"""

    @staticmethod
    def get_topics():
        """Get list of Gazebo topics"""
        try:
            result = subprocess.run(
                ['gz', 'topic', '-l'],
                capture_output=True, text=True, timeout=5
            )
            return result.stdout.strip().split('\n') if result.stdout else []
        except:
            return []

    @staticmethod
    def get_world_info():
        """Get world information"""
        return {
            "name": "nidar_map",
            "models": [
                {"name": "ground_plane", "type": "ground"},
                {"name": "sun", "type": "light"},
                {"name": "rplidar_c1m1_r2", "type": "sensor"}
            ],
            "physics": "ode",
            "gravity": [0, 0, -9.81]
        }

    @staticmethod
    def get_lidar_config():
        """Get LiDAR configuration"""
        return {
            "name": "rplidar_c1m1_r2",
            "rays": 1081,
            "range": {"min": 0.05, "max": 12.0},
            "frequency": 10.0,
            "resolution": 0.33
        }


class SimulationHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Serve the flight-control viewer
        if self.path == '/view-in-chrome.html' or self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open('view-in-chrome.html', 'r') as f:
                self.wfile.write(f.read().encode())
        elif self.path == '/api/world':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            data = GazeboDataGetter.get_world_info()
            self.wfile.write(json.dumps(data).encode())
        elif self.path == '/api/lidar':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            data = GazeboDataGetter.get_lidar_config()
            self.wfile.write(json.dumps(data).encode())
        elif self.path == '/api/topics':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            data = {"topics": GazeboDataGetter.get_topics()}
            self.wfile.write(json.dumps(data).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Suppress logging

def run_server():
    with ReusableTCPServer(("", PORT), SimulationHandler) as httpd:
        print(f"Web Simulation Server running at http://localhost:{PORT}")
        print("Access from Windows Chrome at: http://<SERVER-IP>:8080")
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()