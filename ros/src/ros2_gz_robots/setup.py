from setuptools import setup
from os.path import join

package_name = "ros2_gz_robots"

setup(
    name=package_name,
    version="1.0.0",
    packages=[package_name],
    install_requires=["setuptools"],
    zip_safe=True,
    author="Shreyas Mhatre",
    maintainer_email="shreyas@example.com",
    description="Simulated RPLidar C1M1 R2 for NIDAR drone — runs on any machine with Ubuntu 26.04 + ROS 2 Lyrical, simulates LiDAR in Gazebo, matches exact datasheet specs",
    license="MIT",
    test_require=["launch-testing-ros"],
    entry_points={
        "console_scripts": [
            "rplidar_bridge=ros2_gz_robots.launch.rplidar_bridge:main",
        ],
    },
)
