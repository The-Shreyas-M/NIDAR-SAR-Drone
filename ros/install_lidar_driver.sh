#!/bin/bash
# install_lidar_driver.sh - Install sllidar_ros2 driver for RPLidar C1M1 R2
# Usage on Pi: sudo bash install_lidar_driver.sh
# Tested on: Raspberry Pi 5, Ubuntu Server 26.04, aarch64

set -euo pipefail

ROS_VERSION=lyrical
ROS_WS="${ROS_WS:-/home/user/nidar_ws}"
INSTALL_DIR="${ROS_WS}/install"

echo "=========================================="
echo "RPLidar C1M1 R2 Driver Installation"
echo "=========================================="
echo ""

# Check we're running on Raspberry Pi / aarch64
if [[ $(uname -m) != "aarch64" ]]; then
    echo "❌ Error: This script is for Raspberry Pi (aarch64)."
    echo "   Current architecture: $(uname -m)"
    exit 1
fi

# Check ROS source
if [[ ! -f "/opt/ros/${ROS_VERSION}/setup.bash" ]]; then
    echo "❌ Error: ROS ${ROS_VERSION} not found at /opt/ros/${ROS_VERSION}"
    exit 1
fi

echo "✓ Architecture: $(uname -m)"
echo "✓ Found ROS ${ROS_VERSION}"
echo ""

# Source ROS
source /opt/ros/${ROS_VERSION}/setup.bash

# Check we're in a ROS workspace
if [[ ! -d "${ROS_WS}/src" ]]; then
    echo "❌ Error: ROS workspace source not found at ${ROS_WS}/src"
    exit 1
fi

cd "${ROS_WS}"

# Create agent task log directory
mkdir -p /tmp/nidar_lidar_$(date +%Y%m%d%H%M%S)

# Step 1: Clone sllidar_ros2 (branch with C1/R2 support)
echo "Step 1/5: Cloning sllidar_ros2..."
if [[ -d "src/sllidar_ros2" ]]; then
    echo "  → sllidar_ros2 already exists, pulling latest..."
    cd src/sllidar_ros2
    git fetch origin
    git checkout origin/master 2>/dev/null || git checkout main 2>/dev/null
    git pull
    cd "${ROS_WS}"
else
    git clone --depth 1 https://github.com/RoboSense-LiDAR/sllidar_ros2 src/sllidar_ros2
fi

if [[ ! -d "src/sllidar_ros2" ]]; then
    echo "❌ Failed to clone sllidar_ros2"
    exit 1
fi

echo "✓ sllidar_ros2 cloned"
echo ""

# Step 2: Check for existing rplidar node as reference
echo "Step 2/5: Checking ROS 2 package setup..."

# Try to detect rplidar_ros2 or sllidar_ros2 package
if ros2 pkg prefix rplidar_ros2 &>/dev/null || ros2 pkg prefix sllidar_ros2 &>/dev/null; then
    echo "✓ Found existing lidar package in workspace"
else
    echo "  → No existing lidar package. Proceeding with fresh install..."
fi

cd "${ROS_WS}/src/sllidar_ros2"
echo "  → sllidar_ros2 location: $(pwd)"
echo "  → Node executables:"
ls -1 | while read f; do
    if [[ -x "$f" ]]; then
        echo "     • $f"
    fi
done
cd "${ROS_WS}"
echo ""

# Step 3: Build with colcon (verbose logging)
echo "Step 3/5: Building sllidar_ros2 with colcon..."
echo "  This may take 5-10 minutes on Pi 5..."
rm -rf build/sllidar_ros2 install/sllidar_ros2

source /opt/ros/${ROS_VERSION}/setup.bash

if colcon build --packages-select sllidar_ros2 --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ 2>&1 | tee /tmp/nidar_lidar_build.log; then
    echo ""
    echo "✓ sllidar_ros2 build successful"
else
    echo ""
    echo "❌ Build failed. Check /tmp/nidar_lidar_build.log for details:"
    tail -100 /tmp/nidar_lidar_build.log
    exit 1
fi

echo ""

# Step 4: Verify installation
echo "Step 4/5: Verifying installation..."

cd "${ROS_WS}"
source install/setup.bash

if ros2 pkg prefix rplidar_ros2 &>/dev/null; then
    RPLIDAR_PREFIX=$(ros2 pkg prefix rplidar_ros2)
    echo "✓ rplidar_ros2 package found at $RPLIDAR_PREFIX"

    # Find the node
    if [[ -f "$RPLIDAR_PREFIX/rplidar_ros2_node" ]]; then
        echo "  ✓ Node executable: $RPLIDAR_PREFIX/rplidar_ros2_node"
        if rplidar_ros2_node --help &>/dev/null; then
            echo "  ✓ Node is functional (help available)"
        fi
    else
        echo "  ⚠ Node executable not found at expected location"
    fi
elif ros2 pkg prefix sllidar_ros2 &>/dev/null; then
    RPLIDAR_PREFIX=$(ros2 pkg prefix sllidar_ros2)
    echo "✓ sllidar_ros2 package found at $RPLIDAR_PREFIX"

    # Find the node
    if [[ -f "$RPLIDAR_PREFIX/sllidar_ros2_node" ]]; then
        echo "  ✓ Node executable: $RPLIDAR_PREFIX/sllidar_ros2_node"
        if sllidar_ros2_node --help &>/dev/null; then
            echo "  ✓ Node is functional (help available)"
        fi
    else
        echo "  ⚠ Node executable not found at expected location"
    fi
else
    echo "⚠ Warning: Could not verify package installation"
    echo "  Packages found: $(ros2 pkg list | grep -i rplidar || echo 'none')"
fi

echo ""

# Step 5: Create module version registry
echo "Step 5/5: Creating version registry..."

mkdir -p "${ROS_WS}/share/nidar_lidar/versions"
VERSION_FILE="${ROS_WS}/share/nidar_lidar/versions/sllidar_ros2.txt"
echo "sllidar_ros2" > "$VERSION_FILE"

# Save git commit hash
if [[ -d "src/sllidar_ros2/.git" ]]; then
    cd src/sllidar_ros2
    COMMIT_HASH=$(git rev-parse HEAD 2>/dev/null || echo "unknown")
    BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "unknown")
    TAG=$(git describe --tags --always 2>/dev/null || echo "none")
    cd "${ROS_WS}"
    echo "Commit: $COMMIT_HASH" >> "$VERSION_FILE"
    echo "Branch: $BRANCH" >> "$VERSION_FILE"
    echo "Tag: $TAG" >> "$VERSION_FILE"
fi

echo ""
echo "=========================================="
echo "✓ Driver installation complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Plug RPLidar C1M1 R2 into Pi USB port"
echo "  2. Run: sudo udevadm control --reload-rules && sudo udevadm trigger"
echo "  3. Verify: ls -l /dev/rplidar"
echo "  4. Install udev rules (if not already): sudo cp pi/udev/99-rplidar.rules /etc/udev/rules.d/"
echo "  5. Test without ROS: cat /dev/rplidar | head -c 256 | od -c"
echo "  6. Build nidar_lidar package: cd ~/nidar_ws && source /opt/ros/${ROS_VERSION}/setup.bash && colcon build --packages-select nidar_lidar --symlink-install"
echo "  7. Launch stack: ros2 launch nidar_bringup onboard.launch.py"
echo ""
echo "Install logs saved to: /tmp/nidar_lidar_*/"
echo ""
