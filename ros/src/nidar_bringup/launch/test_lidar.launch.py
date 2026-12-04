from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    """Simple launch file for lidar verification (standalone, no full drone stack)."""
    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        DeclareLaunchArgument("lidar_serial_port", default_value="/dev/rplidar"),
        DeclareLaunchArgument("lidar_baudrate", default_value="460800"),

        Node(
            package="nidar_lidar",
            executable="lidar_node",
            name="lidar_node",
            parameters=[
                {
                    "serial_port": LaunchConfiguration("lidar_serial_port"),
                    "baudrate": LaunchConfiguration("lidar_baudrate"),
                    "frame_id": "laser",
                    "scan_mode": "D360",  # C1M1 R2 default
                    "angle_compensate": True,
                }
            ],
            output="screen",
        ),

        # Optional: diagnostic updaters for external monitoring
        # See robot_localization or custom node for full diagnostics
    ])
