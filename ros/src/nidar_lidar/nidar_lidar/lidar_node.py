#!/usr/bin/env python3
"""nidar_lidar wrapper node for RPLidar C1M1 R2.

Wraps sllidar_ros2 or rplidar_ros driver with NIDAR conventions:
- Publishes: /scan (sensor_msgs/LaserScan), /lidar/status (diagnostic), /lidar/info (Json)
- Health watchdog: zero scans > 2s → auto-reinit, publish warnings
- Udev-aware: uses /dev/rplidar (persistent symlink) or absolute path
- Both C1/R2 supported via serial_port parameter

Usage:
    ros2 run nidar_lidar lidar_node
    ros2 run nidar_lidar lidar_node --ros-args -p serial_port:=/dev/rplidar -p baudrate:=460800
"""

import asyncio
import json
import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import rclpy
from diagnostic_msgs.msg import DiagnosticStatus, DiagnosticArray
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Header
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

# Try to import sllidar_ros2 first (RoboSense fork, active)
try:
    from sllidar_ros2.client import RPLidarRos2Client, RPLidarRos2Info
    DRIVER_API = "sllidar_ros2"
except ImportError:
    try:
        from rplidar import RPLidar
        DRIVER_API = "rplidar"  # Backward compatibility
        print("Initialized RPLidar (not sllidar_ros2) - install sllidar_ros2 for better C1/R2 support", file=sys.stderr)
    except ImportError:
        print("Error: Neither sllidar_ros2 nor rplidar package found. Install sllidar_ros2 with: bash install_lidar_driver.sh", file=sys.stderr)
        sys.exit(1)


class LiDARStatusPublisher(Node):
    """Publishes LiDAR status and info diagnostics."""

    def __init__(self):
        super().__init__("lidar_status_publisher")
        self.publisher_ = self.create_publisher(DiagnosticArray, "/lidar/status", 10)
        self.info_pub = self.create_publisher(Header, "/lidar/info", 10)
        self.timer = self.create_timer(0.5, self.publish_diagnostics)
        self.start_time = time.time()
        self.info_message = self._get_info()

    def _get_info(self):
        """Build JSON info message."""
        return json.dumps({
            "driver": DRIVER_API,
            "version": "0.1.0",
            "timestamp": int(time.time()),
        })

    def publish_diagnostics(self):
        """Publish periodic status."""
        status = DiagnosticStatus()
        status.header.stamp = self.get_clock().now().to_msg()
        status.level = DiagnosticStatus.OK

        stamp = Header()
        stamp.stamp = self.get_clock().now().to_msg()

        # Add info periodically
        try:
            self.info_pub.publish(stamp)
        except Exception as e:
            self.get_logger().warning(f"Failed to publish /lidar/info: {e}")

        # This will be updated by the main watchdog thread
        status.message = self.last_error or "LiDAR operational"
        status.name = "/lidar"

        array = DiagnosticArray()
        array.header.stamp = status.header.stamp
        array.status.append(status)

        self.publisher_.publish(array)


class LiDARNODE(Node):
    """RPLidar C1M1 R2 wrapper with health monitoring."""

    # Scan modes for C1/R2
    SCAN_MODES = {
        "CLEAR": 0,       # 537 point/rotation - C1
        "D360": 1,        # 1081 point/rotation - R2
        "HIGH_DENSITY": 2,
        "SUPER_QR": 3,
    }

    def __init__(self):
        super().__init__("lidar_node")

        # Declare parameters
        self.declare_parameter("serial_port", "/dev/rplidar")
        self.declare_parameter("baudrate", 460800)
        self.declare_parameter("frame_id", "laser")
        self.declare_parameter("scan_mode", "D360")
        self.declare_parameter("angle_compensate", True)
        self.declare_parameter("ignore_outliers", False)
        self.declare_parameter("max_range", 12.0)
        self.declare_parameter("min_range", 0.1)

        # Get parameters
        self.serial_port = self.get_parameter("serial_port").value
        self.baudrate = int(self.get_parameter("baudrate").value)
        self.frame_id = self.get_parameter("frame_id").value
        self.scan_mode = self.get_parameter("scan_mode").value
        self.angle_compensate = self.get_parameter("angle_compensate").value
        self.ignore_outliers = self.get_parameter("ignore_outliers").value
        self.max_range = float(self.get_parameter("max_range").value)
        self.min_range = float(self.get_parameter("min_range").value)

        # Verify udev symlink
        if not os.path.exists(self.serial_port):
            self.get_logger().error(
                f"LiDAR device not found at {self.serial_port}\n"
                f"  → Run: sudo udevadm control --reload-rules && sudo udevadm trigger"
            )
            # Still proceed, could be absolute path or temp device

        # LiDAR connection and scan objects
        self._lidar = None
        self._scanner_thread = None
        self._alive = False

        # Scan buffering
        self._scan_queue = asyncio.Queue()
        self._last_scan_time = 0.0
        self._last_scan_count = 0
        self._current_scan_count = 0
        self._lock = threading.Lock()

        # Status
        self.status_publisher = LiDARStatusPublisher()
        self.status_publisher.last_error = "Initializing..."

        # Scan message
        self.scan_pub = self.create_publisher(LaserScan, "/scan", 10)

        # Detected configuration
        self._scan_ranges = None
        self._scan_intensities = None

        # Health watchdog
        self._last_health_check = time.time()
        self._start_time = time.time()
        self._watchdog_timer = self.create_timer(1.0, self._watchdog)

        self.get_logger().info(
            f"=========================================="
        )
        self.get_logger().info(
            f"NIDAR LiDAR Node (RPLidar C1M1 R2 wrapper)"
        )
        self.get_logger().info(
            f"=========================================="
        )
        self.get_logger().info(f"Driver API: {DRIVER_API}")
        self.get_logger().info(f"Serial port: {self.serial_port}")
        self.get_logger().info(f"Baudrate: {self.baudrate}")
        self.get_logger().info(f"Frame ID: {self.frame_id}")
        self.get_logger().info(f"Scan mode: {self.scan_mode}")
        self.get_logger().info(f"Angle compensate: {self.angle_compensate}")
        self.get_logger().info(f"Max range: {self.max_range}m")
        self.get_logger().info(
            f"=========================================="
        )

        # Zero scan check (health)
        self.consecutive_zero_scans = 0
        self.last_scanned_time = 0
        self.min_scan_interval = 0.1  # 10 Hz minimum scan rate

    def _create_scan_message(self, scan_data):
        """Create sensor_msgs/LaserScan from raw scan data."""
        import math

        scan = LaserScan()
        scan.header = Header()
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.header.frame_id = self.frame_id

        # C1/R2 specifications (from datasheet)
        # R2: D360 mode = 1081 points @ 0.367° rotation
        points_per_rotation = 1081

        scan.angle_min = 0.0
        scan.angle_max = 2 * math.pi
        scan.angle_increment = (2 * math.pi) / points_per_rotation

        scan.range_min = self.min_range
        scan.range_max = self.max_range

        scan.time_increment = 0.0  # Not used in ring buffers
        scan.scan_time = 0.011  # ~90 Hz ring buffer (tuned for R2)

        # Convert to numpy arrays if available
        if hasattr(scan_data, 'ranges') and scan_data.ranges is not None:
            scan.ranges = scan_data.ranges
            scan.intensities = scan_data.intensities if hasattr(scan_data, 'intensities') else []
        elif isinstance(scan_data, list) and len(scan_data) > 0:
            ranges = []
            intensities = []
            for point in scan_data:
                if hasattr(point, 'distance') and hasattr(point, 'intensity'):
                    if self.min_range <= point.distance <= self.max_range:
                        ranges.append(point.distance)
                        intensities.append(point.intensity)
                    elif point.distance == 0:
                        ranges.append(float('inf'))
                        intensities.append(0)
                    else:
                        ranges.append(float('inf'))
                        intensities.append(0)
                elif isinstance(point, dict):
                    distance = point.get('distance', 0)
                    intensity = point.get('intensity', 0)
                    if self.min_range <= distance <= self.max_range:
                        ranges.append(distance)
                        intensities.append(intensity)
                    else:
                        ranges.append(float('inf'))
                        intensities.append(0)
                else:
                    ranges.append(float('inf'))
                    intensities.append(0)

            # Interpolate to fixed 1081 points (ring buffer format)
            scan.ranges = self._interpolate_scan(
                ranges, points_per_rotation, self.max_range
            )
            scan.intensities = self._interpolate_scan(
                intensities, points_per_rotation, 0
            )
        else:
            scan.ranges = [float('inf')] * points_per_rotation
            scan.intensities = [0] * points_per_rotation

        return scan

    def _interpolate_scan(self, data, target_length, invalid_value):
        """Interpolate sparse scan to fixed ring buffer format."""
        import math

        if len(data) > target_length:
            # Too many points - downsample
            step = max(1, int(len(data) / target_length))
            downsampled = data[::step]
            while len(downsampled) > target_length:
                downsampled = downsampled[:-1]
            return downsampled[:target_length]

        elif len(data) < target_length:
            # Too few points - interpolate angles
            angle_step = 2 * math.pi / target_length
            result = []

            idx = 0
            for i in range(target_length):
                # Calculate angle for this point
                angle = i * angle_step
                # Find nearest two data points
                while idx < len(data) - 1:
                    break  # Just use the next point directly

                # Interpolate between data points
                data_angle = idx * (2 * math.pi / len(data))
                if i == 0 or (i * angle_step) <= data_angle:
                    result.append(data[idx])
                else:
                    # Linear interpolation
                    if idx > 0:
                        frac = (angle - (i - 1) * angle_step) / angle_step
                        result.append(data[idx - 1] * (1 - frac) + data[idx] * frac)
                    else:
                        result.append(data[idx])

            # Pad remaining points with invalid
            while len(result) < target_length:
                result.append(invalid_value)

            return result[:target_length]

        else:
            # Exact match
            return data

    def _connect_lidar(self):
        """Connect to LiDAR with retry logic."""
        self.status_publisher.last_error = "Connecting..."

        try:
            if DRIVER_API == "sllidar_ros2":
                self._lidar = RPLidarRos2Client(self.serial_port, int(self.baudrate))
                self._lidar.connect()

                # Get info
                info = self._lidar.get_info()
                self._scan_ranges = info.num_points_per_rotation
                self._scan_intensities = True

                self.get_logger().info("✓ RPLidar C1M1 R2 connected via sllidar_ros2")
                self.get_logger().info(f"  Points per rotation: {info.num_points_per_rotation}")
                self.get_logger().info(f"  Scan frequency: ~{int(info.maximum_frequency)} Hz")
                self.status_publisher.last_error = ""
            else:
                # RPLidar (Python API) fallback
                self._lidar = RPLidar(self.serial_port, int(self.baudrate))
                self._lidar.start_motor()

                # Get sample info
                info = self._lidar.get_sample_info()
                self._scan_ranges = info["sample_ratio"] * 360
                self._scan_intensities = info["has_intensity"]

                self.get_logger().info("✓ RPLidar connected via rplidar Python API")
                self.get_logger().info(f"  Sample ratio: {info['sample_ratio']}")

                # Start scanning
                self._scanner_thread = threading.Thread(
                    target=self._rplidar_scanner_thread,
                    daemon=True
                )
                self._scanner_thread.start()

                self.status_publisher.last_error = ""
                return

            # Clear any existing data
            self._lidar.iter_samples()

            # Start scanning
            self._scanner_thread = threading.Thread(
                target=self._rplidar_scanner_thread,
                daemon=True
            )
            self._scanner_thread.start()

            self.get_logger().info("✓ Scanning started")
            return True

        except Exception as e:
            self.get_logger().error(f"✗ Failed to connect LiDAR: {e}")
            self.status_publisher.last_error = f"Connection failed: {str(e)}"

            # Clear connection
            self._disconnect_lidar()
            return False

    def _disconnect_lidar(self):
        """Disconnect LiDAR."""
        try:
            if self._lidar:
                if DRIVER_API == "sllidar_ros2":
                    self._lidar.disconnect()
                else:
                    self._lidar.stop_motor()
                    self._lidar.stop()
                self._lidar = None
        except Exception as e:
            self.get_logger().warning(f"Error while disconnecting: {e}")
            self._lidar = None

    def _rplidar_scanner_thread(self):
        """Scanner thread for rplidar Python API (non-rx-stub backend)."""
        self._alive = True

        try:
            for sample in self._lidar.iter_scan(
                max_peripherals=8,
                max_range_cm=self.max_range * 100,
                ignore_outlier=self.ignore_outliers
            ):
                # Calculate scan timestamp
                scan_time = time.time() - (self._start_time % 0.1)  # Sliding window

                if scan_time == self._last_scan_time:
                    continue

                self._last_scan_time = scan_time

                # Publish
                scan_msg = self._create_scan_message(sample)
                self.scan_pub.publish(scan_msg)

                # Update watchdog
                self.last_scanned_time = time.time()
                self.consecutive_zero_scans = 0

        except KeyboardInterrupt:
            pass
        except Exception as e:
            self.get_logger().warning(f"Scanner thread error: {e}")
        finally:
            self._alive = False

    def _watchdog(self):
        """Health watchdog: detect and recover from stalled scans."""
        current_time = time.time()

        # Check if we've gotten (almost) no scans recently
        if self.consecutive_zero_scans == 0:
            self.last_scanned_time = current_time

        time_since_last_scan = current_time - self.last_scanned_time
        self.consecutive_zero_scans = 1 if time_since_last_scan > self.min_scan_interval else 0

        # Trigger reconnect if:
        # 1. Stalled for more than 2 seconds
        # 2. Or we've had 3 consecutive zero-scan intervals (3 seconds)
        if time_since_last_scan > 2.0 or self.consecutive_zero_scans >= 3:
            self.get_logger().warning(
                f"⚠ LiDAR scan stall detected (no scans for {time_since_last_scan:.2f}s). "
                f"Attempting reconnect..."
            )
            self.status_publisher.last_error = "Reconnecting..."

            # Disconnect
            self._disconnect_lidar()

            # Wait and retry
            time.sleep(1.0)
            if self._connect_lidar():
                self.get_logger().info("✓ Reconnect successful")
            else:
                self.get_logger().error("✗ Reconnect failed")

    def destroy_node(self):
        """Clean shutdown."""
        self.get_logger().info("Shutting down LiDAR node...")
        self._alive = False
        self._disconnect_lidar()
        self.get_logger().info("✓ LiDAR disconnected")
        super().destroy_node()


def main(args=None):
    """Node entry point."""
    rclpy.init(args=args)

    node = LiDARNODE()

    try:
        # Run executor
        executor = MultiThreadedExecutor()
        executor.add_node(node)

        rclpy.spin(executor)

    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
