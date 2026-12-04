from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    """Main onboard launch file for NIDAR SAR Drone.

    Launches:
    - MAVROS (ArduPilot FC over UART /dev/ttyAMA0:921600)
    - nidar_lidar (RPLidar C1M1 R2 over USB /dev/rplidar)
    - EKF robot_localization (fuses IMU + Odom)
    - slam_toolbox (async continuous 2D mapping)
    - nidar_camera (IMX500 detector + video publisher)
    - nidar_perception (aruco_detector + person_fusion)
    - nidar_navigation (mission_manager)
    """
    mavros_launch = os.path.join(
        get_package_share_directory("mavros"), "launch", "apm.launch"
    )

    ekf_config = os.path.join(
        get_package_share_directory("nidar_bringup"), "config", "ekf.yaml"
    )

    slam_config = os.path.join(
        get_package_share_directory("nidar_slam"), "config", "slam_toolbox.yaml"
    )

    return LaunchDescription([
        # Launch Arguments
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        DeclareLaunchArgument("fcu_url", default_value="/dev/ttyAMA0:921600"),
        DeclareLaunchArgument("lidar_serial_port", default_value="/dev/rplidar"),
        DeclareLaunchArgument("lidar_baudrate", default_value="460800"),

        # 1. MAVROS (ArduPilot) - FC via UART (/dev/ttyAMA0)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(mavros_launch),
            launch_arguments={
                "fcu_url": LaunchConfiguration("fcu_url"),
                "gcs_url": "udp://@",
            }.items(),
        ),

        # 2. LiDAR node (RPLidar C1M1 R2 over USB /dev/rplidar)
        Node(
            package="nidar_lidar",
            executable="lidar_node",
            name="lidar_node",
            parameters=[{
                "serial_port": LaunchConfiguration("lidar_serial_port"),
                "baudrate": LaunchConfiguration("lidar_baudrate"),
                "frame_id": "laser",
                "scan_mode": "D360",  # C1M1 R2 default
                "angle_compensate": True,
                "ignore_outliers": False,
                "max_range": 12.0,
                "min_range": 0.1,
            }],
            output="screen",
        ),

        # 3. EKF (robot_localization) - fuse IMU + odometry
        Node(
            package="robot_localization",
            executable="ekf_node",
            name="ekf_filter_node",
            parameters=[ekf_config],
            output="screen",
        ),

        # 4. SLAM (slam_toolbox async continuous 2D mapping)
        Node(
            package="slam_toolbox",
            executable="async_slam_toolbox_node",
            name="slam_toolbox",
            parameters=[slam_config],
            output="screen",
        ),

        # 5. Camera (IMX500 human detection publisher)
        Node(
            package="nidar_camera",
            executable="imx500_detector",
            name="imx500_detector",
            output="screen",
        ),

        # 6. Frame publisher for video stream to GCS
        Node(
            package="nidar_camera",
            executable="imx500_video_publisher",
            name="imx500_video_publisher",
            parameters=[{"width": 640, "height": 480, "fps": 20.0}],
            output="screen",
        ),

        # 7. ArUco landing pad detector
        Node(
            package="nidar_perception",
            executable="aruco_detector",
            name="aruco_detector",
            parameters=[{"marker_size": 0.3, "marker_id": 0}],
            output="screen",
        ),

        # 8. Person detection + distance fusion
        Node(
            package="nidar_perception",
            executable="person_fusion",
            name="person_fusion",
            output="screen",
        ),

        # 9. Offboard control / mission state machine
        Node(
            package="nidar_navigation",
            executable="mission_manager",
            name="mission_manager",
            output="screen",
        ),
    ])
