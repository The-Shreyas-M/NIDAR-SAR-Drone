from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """ros_gz bridge node for RPLidar C1M1 R2 simulation.

    This launch file bridges Gazebo's native /scan topic (out of
    gzserver) → ROS 2 /scan (sensor_msgs/msg/LaserScan).
    """
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "--ros-args",
            "-p",
            "config_file:=ros2_gz_robots/config/rplidar_bridge.yaml",
        ],
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    return LaunchDescription([bridge])
