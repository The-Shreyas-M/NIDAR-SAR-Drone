"""Launch script for NIDAR simulation with Gazebo Fortress (gz-sim10) + ros_gz + RPLidar.

Usage:
    ros2 launch ros2_gz_robots simulation.launch.py

    This launches:
    - Gazebo Fortress server with NIDAR test world
    - Gazebo client for visualization (optional, use_client:=true)
    - ros_gz bridge (Gazebo /scan → ROS 2 /scan)
    - RViz2 (optional, use_rviz:=true)

Environment:
    GZ_SIM_RESOURCE_PATH - Gazebo model path (auto-set from package models/)
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import Node


def generate_launch_description():
    # Paths
    pkg_share = get_package_share_directory("ros2_gz_robots")
    world_file = os.path.join(pkg_share, "worlds", "nidar_test.sdf")
    model_path = os.path.join(pkg_share, "models")
    rviz_config = os.path.join(get_package_share_directory("nidar_bringup"), "config", "rviz")
    bridge_config = os.path.join(pkg_share, "config", "rplidar_bridge.yaml")

    # Build Gazebo model path
    existing_gazebo_path = os.environ.get("GAZEBO_MODEL_PATH", "")
    if existing_gazebo_path:
        gazebo_model_path = f"{model_path}:{existing_gazebo_path}"
    else:
        gazebo_model_path = model_path

    # Also set GZ_SIM_RESOURCE_PATH for Gazebo Fortress
    existing_gz_path = os.environ.get("GZ_SIM_RESOURCE_PATH", "")
    if existing_gz_path:
        gz_sim_model_path = f"{model_path}:{existing_gz_path}"
    else:
        gz_sim_model_path = model_path

    # Launch arguments
    client_arg = DeclareLaunchArgument(
        "use_client",
        default_value="true",
        description="Start Gazebo client for visualization",
    )
    rviz_arg = DeclareLaunchArgument(
        "use_rviz",
        default_value="false",
        description="Start RViz for visualization",
    )

    # Set environment variables for Gazebo Fortress
    set_gz_sim_env = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=gz_sim_model_path,
    )

    set_gazebo_env = SetEnvironmentVariable(
        name="GAZEBO_MODEL_PATH",
        value=gazebo_model_path,
    )

    # 1. Gazebo Fortress server with world file
    # Uses direct binary launcher for Gazebo Jet (gz-sim10)
    gz_sim_bin = "/opt/ros/lyrical/opt/gz_sim_vendor/libexec/gz/sim10/gz-sim-main"
    gz_server = ExecuteProcess(
        cmd=[gz_sim_bin, "-s", world_file],
        output="screen",
        env={"GZ_SIM_RESOURCE_PATH": gz_sim_model_path, "GAZEBO_MODEL_PATH": gazebo_model_path},
    )

    # 2. Gazebo client for visualization (optional)
    gz_gui = ExecuteProcess(
        cmd=["gz", "sim", "--gui"],
        output="screen",
        condition=IfCondition(LaunchConfiguration("use_client")),
        env={"GZ_SIM_RESOURCE_PATH": gz_sim_model_path, "GAZEBO_MODEL_PATH": gazebo_model_path},
    )

    # 3. ros_gz bridge for LiDAR (Gazebo /scan → ROS 2 /scan)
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

    return LaunchDescription([
        client_arg,
        rviz_arg,
        set_gazebo_env,
        set_gz_sim_env,
        gz_server,
        gz_gui,
        bridge,
    ])