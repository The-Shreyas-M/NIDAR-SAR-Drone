from setuptools import find_packages, setup

package_name = "nidar_lidar"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    entry_points={
        "console_scripts": [
            "lidar_node = nidar_lidar.lidar_node:main",
        ],
    },
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="user",
    maintainer_email="user@localhost",
    description="RPLidar C1M1 R2 wrapper for NIDAR SAR drone maze mapping",
    license="Apache-2.0",
)
