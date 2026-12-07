"""Launch script for NIDAR simulation with Gazebo + ros_gz + RPLidar.

Usage:
    ros2 launch ros2_gz_robots simulation.launch.py

    This launches:
    - Gazebo server with NIDAR test world
    - Gazebo client for visualization
    - ros_gz bridge (Gazebo /scan → ROS 2 /scan)
    - nidar_lidar lidar_node (reads from bridge)
    - RViz2 (optional, use_rviz:=true)
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import Node


def generate_launch_description():
    # Paths
    pkg_share = get_package_share_directory("ros2_gz_robots")
    world_file = os.path.join(pkg_share, "worlds", "nidar_test.sdf")
    model_path = os.path.join(pkg_share, "models")
    rviz_config = os.path.join(get_package_share_directory("nidar_bringup"), "config", "rviz")
    bridge_config = os.path.join(pkg_share, "config", "rplidar_bridge.yaml")

    # Build GAZEBO_MODEL_PATH
    existing_gazebo_path = os.environ.get("GAZEBO_MODEL_PATH", "")
    if existing_gazebo_path:
        gazebo_model_path = f"{model_path}:{existing_gazebo_path}"
    else:
        gazebo_model_path = model_path

    # Launch arguments
    rviz_arg = DeclareLaunchArgument(
        "use_rviz",
        default_value="true",
        description="Start RViz for visualization",
    )

    # Set GAZEBO_MODEL_PATH so Gazebo can find rplidar_c1m1_r2 model
    set_gazebo_env = SetEnvironmentVariable(
        name="GAZEBO_MODEL_PATH",
        value=gazebo_model_path,
    )

    # 1. Gazebo server with world file
    gz_server = Node(
        package="ros_gz",
        executable="gzserver",
        arguments=["--world", world_file],
        output="screen",
        env={"GAZEBO_MODEL_PATH": gazebo_model_path},
    )

    # 2. Gazebo client for visualization
    gz_client = Node(
        package="ros_gz",
        executable="gzclient",
        output="screen",
    )

    # 3. ros_gz bridge for LiDAR (Gazebo /rplidar_c1m1_r2/scan → ROS 2 /scan)
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "--ros-args",
            "-p",
            f"config_file:={bridge_config}",
        ],
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    # 4. RPLidar C1M1 R2 lidar_node
    # In simulation mode, the node will try to open /dev/rplidar (won't work),
    # but ros_gz bridge provides /scan data which the node will publish
    lidar_node = Node(
        package="nidar_lidar",
        executable="lidar_node",
        name="lidar_node",
        parameters=[
            {
                "serial_port": "/dev/rplidar",
                "baudrate": 460800,
                "frame_id": "laser",
                "scan_mode": "D360",
                "angle_compensate": True,
                "ignore_outliers": False,
                "max_range": 12.0,
                "min_range": 0.1,
                "lidar_auto_reconnect": False,
            }
        ],
        output="screen",
    )

    # 5. RViz (optional)
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", rviz_config],
        condition=IfCondition(LaunchConfiguration("use_rviz")),
        output="screen",
    )

    return LaunchDescription([
        rviz_arg,
        set_gazebo_env,
        gz_server,
        gz_client,
        bridge,
        lidar_node,
        rviz,
    ])