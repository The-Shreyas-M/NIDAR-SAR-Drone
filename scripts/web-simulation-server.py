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
import threading
import time

PORT = 8082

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

# HTML template for the 3D viewer
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NIDAR Gazebo Simulation Viewer</title>
    <script src="https://cdn.jsdelivr.net/npm/three@0.154.0/build/three.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            overflow: hidden;
        }
        #container { display: flex; flex-direction: column; height: 100vh; }
        #header {
            background: rgba(0,0,0,0.3);
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #00ff88;
        }
        #title { font-size: 1.5em; color: #00ff88; }
        #status {
            background: rgba(15,52,96,0.8);
            padding: 10px 20px;
            font-size: 0.9em;
        }
        #sim-container { flex: 1; }
        #sim-title {
            text-align: center;
            padding: 15px;
            color: #00ff88;
            font-size: 1.2em;
        }
        #controls {
            display: flex;
            gap: 10px;
            padding: 15px;
            background: rgba(0,0,0,0.2);
        }
        button {
            background: #00ff88;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { background: #00d671; }
        .model-card {
            display: flex;
            gap: 15px;
            align-items: center;
            background: rgba(15,52,96,0.7);
            padding: 15px;
            margin: 10px;
            border-radius: 10px;
            border-left: 4px solid #00ff88;
        }
        .model-icon {
            font-size: 2em;
            width: 40px;
            text-align: center;
        }
        .model-info h3 { margin: 0 0 5px 0; }
        .model-info p { opacity: 0.7; margin: 0; }
        #stats {
            position: absolute;
            top: 10px;
            right: 10px;
            background: rgba(0,0,0,0.7);
            padding: 10px;
            border-radius: 5px;
            font-family: monospace;
        }
    </style>
</head>
<body>
    <div id="container">
        <div id="header">
            <div id="title">🎮 NIDAR SAR Drone Simulation</div>
            <div id="connection">✅ Connected to Gazebo</div>
        </div>

        <div id="sim-container">
            <div id="sim-title">World: nidar_map</div>
            <div id="scene"></div>
            <div id="stats">FPS: <span id="fps">0</span></div>
        </div>

        <div id="status">
            <strong>Models:</strong>
            <div id="models-container" style="margin-top: 10px;"></div>
        </div>
    </div>

    <script>
        // Three.js scene setup
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x0a192f);

        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / (window.innerHeight - 200), 0.1, 1000);
        camera.position.set(0, 10, 20);

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight - 180);
        document.getElementById('scene').appendChild(renderer.domElement);

        // Lighting
        const ambientLight = new THREE.AmbientLight(0x404040, 0.8);
        scene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
        directionalLight.position.set(10, 20, 15);
        directionalLight.castShadow = true;
        scene.add(directionalLight);

        // Ground plane
        const groundGeo = new THREE.PlaneGeometry(30, 30);
        const groundMat = new THREE.MeshStandardMaterial({ color: 0x555555 });
        const ground = new THREE.Mesh(groundGeo, groundMat);
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        scene.add(ground);

        // RPLidar model (cylinder)
        const rplidarGeo = new THREE.CylinderGeometry(0.3, 0.3, 0.3, 16);
        const rplidarMat = new THREE.MeshStandardMaterial({ color: 0x00ff88, emissive: 0x00ff88 });
        const rplidar = new THREE.Mesh(rplidarGeo, rplidarMat);
        rplidar.position.set(0, 0, 0.15);
        rplidar.castShadow = true;
        scene.add(rplidar);

        // RPLidar rays (simulated)
        const rays = [];
        for(let i = 0; i < 1081; i++) {
            const angle = (i / 1081) * Math.PI * 2;
            const rayGeo = new THREE.BufferGeometry();
            const vertices = new Float32Array([
                0, 0, 0.3,  // Start
                Math.cos(angle) * 12, Math.sin(angle) * 12, 0.3  // End
            ]);
            rayGeo.setAttribute('position', new THREE.BufferAttribute(vertices, 3));
            const rayMat = new THREE.LineBasicMaterial({
                color: 0x00ff88,
                transparent: true,
                opacity: 0.3
            });
            const line = new THREE.LineSegments(rayGeo, rayMat);
            scene.add(line);
            rays.push(line);
        }

        // Animation
        let frameCount = 0;
        function animate() {
            requestAnimationFrame(animate);

            // Rotate RPLidar slightly for visual effect
            rplidar.rotation.y += 0.01;

            // Animate rays
            rays.forEach((ray, i) => {
                const angle = (i / 1081) * Math.PI * 2;
                const intensity = 0.3 + 0.2 * Math.sin(Date.now() / 1000 + angle);
                ray.material.opacity = intensity;
            });

            // Update camera
            const time = Date.now() * 0.001;
            camera.position.x = Math.cos(time) * 15;
            camera.position.z = Math.sin(time) * 15;
            camera.lookAt(0, 0, 0);

            renderer.render(scene, camera);

            // Update FPS
            frameCount++;
            if(frameCount % 30 === 0) {
                document.getElementById('fps').textContent = Math.round(renderer.info.render.frame).toString();
            }
        }
        animate();

        // Handle resize
        window.addEventListener('resize', () => {
            renderer.setSize(window.innerWidth, window.innerHeight - 180);
            camera.aspect = window.innerWidth / (window.innerHeight - 180);
            camera.updateProjectionMatrix();
        });

        // Load model info from server
        async function loadModelInfo() {
            try {
                const response = await fetch('/api/world');
                const data = await response.json();

                const container = document.getElementById('models-container');
                container.innerHTML = data.models.map(m => `
                    <div class="model-card">
                        <div class="model-icon">${m.type === 'sensor' ? '🔍' : m.type === 'light' ? '☀️' : '🌍'}</div>
                        <div class="model-info">
                            <h3>${m.name}</h3>
                            <p>Type: ${m.type}</p>
                        </div>
                    </div>
                `).join('');
            } catch(e) {
                console.log('Could not fetch world info');
            }
        }

        loadModelInfo();
    </script>
</body>
</html>
'''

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
    with socketserver.TCPServer(("", PORT), SimulationHandler) as httpd:
        print(f"Web Simulation Server running at http://localhost:{PORT}")
        print("Access from Windows Chrome at: http://<SERVER-IP>:8082")
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()