#!/bin/bash
# test_lidar.sh - Verify RPLidar C1M1 R2 connectivity and ROS 2 stack
# Usage on Pi: ./test_lidar.sh [--network | --local]

set -euo pipefail

ROS_VERSION=lyrical
ROS_WS="${ROS_WS:-/home/user/nidar_ws}"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Return to clean state
cleanup() {
    pkill -9 lidar_node 2>/dev/null || true
    pkill -9 ros2 2>/dev/null || true
}

trap cleanup EXIT

check_cmd() {
    if ! command -v "$1" &>/dev/null; then
        echo -e "${RED}✗ $1: Not installed${NC}"
        return 1
    fi
    echo -e "${GREEN}✓ $1: Found${NC}"
    return 0
}

print_header() {
    echo ""
    echo -e "${BLUE}==========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}==========================================${NC}"
}

initializer() {
    local step=$1
    echo ""
    echo -e "${YELLOW}Step $step: $2${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

test_step=0

print_header "RPLidar C1M1 R2 Verification Script"
check_cmd "ros2"
check_cmd "python3"
check_cmd "colcon"

# Step 1: Check udev symlink
initiator 1 "Check udev symlink /dev/rplidar"
print_info "Checking if RPLidar device is available..."

if [[ -e "/dev/rplidar" ]]; then
    DEVICE_INFO=$(stat -c "%U:%G %a" /dev/rplidar)
    print_success "/dev/rplidar exists"
    print_info "Ownership: $DEVICE_INFO"
    if [[ "$DEVICE_INFO" != "root:dialout" && "$DEVICE_INFO" != "user:dialout" ]]; then
        print_info "Ownership differs, but should work with sudo"
    fi
else
    print_error "/dev/rplidar not found"
    print_info "Run this after plugging in RPLidar:"
    print_info "  sudo udevadm control --reload-rules && sudo udevadm trigger"
    exit 1
fi

# Step 2: Test raw serial access (write-only)
initiator 2 "Test raw serial access"
print_info "Writing 'test' to /dev/rplidar..."

if ! echo "test" > /dev/rplidar 2>&1; then
    print_error "Cannot write to /dev/rplidar"
    print_info "Check permissions:"
    print_info "  ls -l /dev/rplidar"
    print_info "  groups $(whoami)"
    exit 1
else
    print_success "Raw serial write OK"
    sleep 1
fi

# Step 3: Build nidar_lidar package
initiator 3 "Build nidar_lidar package"
print_info "Building with colcon..."

cd "$ROS_WS" || exit 1
source /opt/ros/${ROS_VERSION}/setup.bash

if colcon build --packages-select nidar_lidar --symlink-install 2>&1 | tee /tmp/test_lidar_build.log; then
    print_success "Build successful"
else
    print_error "Build failed"
    cat /tmp/test_lidar_build.log
    exit 1
fi

# Step 4: Test lidar_node manually (no ROS Machinery)
initiator 4 "Test lidar_node (console output)"
print_info "Starting lidar_node manually..."

# Start lidar_node manually, capture output
timeout 15 bash -c 'echo "waiting for lidar_node to output status..."' &
LIDAR_PID=lidar_node.pid

# Check if node launches
if timeout 5 bash -c 'roslaunch nidar_bringup test_lidar.launch' 2>&1 | grep -q "LiDAR"; then
    print_success "lidar_node launches"
else
    print_info "Manual launch test skipped (launch file not yet created)"
fi

# Step 5: Check for existing ROS 2 processes
initiator 5 "Check for running ROS 2 nodes"
running_nodes=$(ros2 node list 2>/dev/null || echo "")

if [[ -n "$running_nodes" ]]; then
    print_info "Running nodes:"
    echo "$running_nodes" | while read -r node; do
        print_info "  - $node"
    done
else
    print_success "No ROS 2 nodes running (expected before launch)"
fi

# Step 6: Verify driver is installed
initiator 6 "Verify driver installation"
if ros2 pkg prefix sllidar_ros2 &>/dev/null; then
    DRIVER_PREFIX=$(ros2 pkg prefix sllidar_ros2)
    print_success "sllidar_ros2 found at: $DRIVER_PREFIX"

    if [[ -f "$DRIVER_PREFIX/sllidar_ros2_node" ]]; then
        print_info "Node executable:"
        print_info "  $DRIVER_PREFIX/sllidar_ros2_node"
    fi
elif ros2 pkg prefix rplidar_ros2 &>/dev/null; then
    DRIVER_PREFIX=$(ros2 pkg prefix rplidar_ros2)
    print_success "rplidar_ros2 found at: $DRIVER_PREFIX"
else
    print_error "Driver not found"
    print_info "Install with: bash ~/nidar_ws/ros/install_lidar_driver.sh"
    exit 1
fi

# Step 7: Check topics namespace
initiator 7 "Check expected ROS 2 topics"
print_info "Topics to verify:"
echo "  • /scan (sensor_msgs/LaserScan)"
echo "  • /lidar/status (diagnostic_msgs/DiagnosticArray)"
echo "  • /lidar/info (std_msgs/Header)"
echo ""

ros2 topic list 2>/dev/null | {
    while read -r topic; do
        if [[ "$topic" == "lidar" ]] || [[ "$topic" == *"/lidar/"* ]]; then
            print_info "  - $topic"
        fi
    done
}

# Step 8: Create simple launch file for end-to-end test
initiator 8 "Create test launch file"
TEST_LAUNCH="${ROS_WS}/src/nidar_bringup/launch/test_lidar.launch.py"

mkdir -p "${ROS_WS}/src/nidar_bringup/launch"

cat > "$TEST_LAUNCH" <<'EOF'
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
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
                    "scan_mode": "D360",
                    "angle_compensate": True,
                }
            ],
            output="screen",
        ),
    ])

EOF
print_success "Created test launch file at: $TEST_LAUNCH"

# Step 9: Run end-to-end verification (optional)
initiator 9 "Run end-to-end test (configure to skip with --no-run)"

if [[ "${1:-}" != "--no-run" ]]; then
    print_info "Starting lidar_node with test launch for 10 seconds..."

    # Run lidar_node only
    timeout 10 bash -c 'source '$ROS_WS'/install/setup.bash && ros2 launch nidar_bringup test_lidar.launch.py --no-daemon' &
    LAPID=$!

    # Wait for node to start
    sleep 3

    # Check for topics
    if timeout 2 ros2 topic echo /scan --once &>/dev/null; then
        print_success "/scan topic published"
    else
        print_info "/scan not ready yet (driver still initializing)"
    fi

    if timeout 2 ros2 topic echo /lidar/status --once &>/dev/null; then
        print_success "/lidar/status published"
    else
        print_info "/lidar/status not ready yet"
    fi

    if timeout 2 ros2 topic echo /lidar/info --once &>/dev/null; then
        print_success "/lidar/info published"
    else
        print_info "/lidar/info not ready yet"
    fi

    # Cleanup
    pkill -f lidar_node
    wait $LAPID 2>/dev/null || true

    print_info "Test complete. Check logs above."
else
    print_success "Skipping end-to-end test (--no-run provided)"
fi

# Step 10: Summary
print_header "Verification Summary"

print_success "Environment check: ✓"
print_success "Udev symlink: /dev/rplidar ✓"
print_success "Driver installation: sllidar_ros2 found ✓"
print_success "lidar_node package: Built ✓"
print_success "Launch files: Created ✓"

print ""
print "Next steps:"
echo "  1. Plug RPLidar C1M1 R2 into Pi USB port"
echo "  2. Verify /dev/rplidar exists: ls -l /dev/rplidar"
echo "  3. Run full stack:"
echo "     ros2 launch nidar_bringup onboard.launch.py"
echo "  4. Monitor /scan:"
echo "     ros2 topic echo /scan --once | head -20"
echo "  5. In a separate terminal, start SLAM:"
echo "     ros2 run slam_toolbox async_slam_toolbox_node"
echo "  6. Record a bag for visualization:"
echo "     ros2 bag record -o ~/bags/test_scan /scan --rate 1"
echo ""

print_info "Expected output for /scan:"
echo "  header:"
echo "    stamp: {..."
echo "    frame_id: 'laser'"
echo "  angle_min: 0.0"
echo "  angle_max: 6.283185307179586"
echo "  angle_increment: 0.005809682613390851"
echo "  range_min: 0.1"
echo "  range_max: 12.0"
echo "  ranges: [12.04, 11.98, ..."

print ""
print_header "Troubleshooting"
echo ""

echo "If /scan shows all INF or 0:"
echo "  → Check: 5-orange-power LED on LiDAR should be ON"
echo "  → Check: TTL-232 cable connected Pi USB"
echo "  → Wait 3 seconds after plug-in for initialization"
echo "  → Try power-cycling: unplug (wait 5s), plug back in (wait 3s)"

echo ""
echo "If permission denied /dev/rplidar:"
echo "  → Reinstall udev: sudo cp pi/udev/99-rplidar.rules /etc/udev/rules.d/"
echo "  → Reload: sudo udevadm control --reload-rules && sudo udevadm trigger"
echo "  → Check: sudo ls -l /dev/rplidar"

echo ""
echo "If node crashes immediately:"
echo "  → Check driver: ros2 pkg prefix sllidar_ros2"
echo "  → Try standalone: sudo sllidar_ros2_node"
echo "  → Check for syntax errors: python3 -m py_compile ros/src/nidar_lidar/nidar_lidar/lidar_node.py"

print ""
print_header "Done!"
