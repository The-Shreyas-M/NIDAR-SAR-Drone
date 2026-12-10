#!/bin/bash
# Run Gazebo simulation with NIDAR test world
#
# Usage:
#   ./run_gazebo.sh [--gui] [--world <world_file>]
#
# Options:
#   --gui      Run with GUI client (default: server only)
#   --world    Specify world file (default: nidar_test.sdf)
#
# The script automatically sets up all required environment variables
# for Gazebo Fortress (gz-sim 10).

set -e

# Default values
RUN_GUI=false
WORLD_FILE=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --gui)
            RUN_GUI=true
            shift
            ;;
        --world)
            WORLD_FILE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Set GZ_CONFIG_PATH to find YAML configuration files
export GZ_CONFIG_PATH=/opt/ros/lyrical/opt/gz_sim_vendor/share/gz
export IGN_CONFIG_PATH=$GZ_CONFIG_PATH

# Set GZ_MODEL_PATH for custom models
export GZ_MODEL_PATH="/home/shreyas/projects/NIDAR-SAR-Drone/ros/src/ros2_gz_robots/models"
export GAZEBO_MODEL_PATH="$GZ_MODEL_PATH"
export GZ_SIM_RESOURCE_PATH="$GZ_MODEL_PATH"

# Build comprehensive LD_LIBRARY_PATH for all vendor libraries
# Order matters for symbol resolution
for vendor in gz_common_vendor gz_math_vendor gz_utils_vendor gz_transport_vendor gz_msgs_vendor gz_fuel_tools_vendor gz_plugin_vendor gz_rendering_vendor gz_physics_vendor gz_sensors_vendor gz_gui_vendor sdformat_vendor gz_sim_vendor; do
    vendor_path="/opt/ros/lyrical/opt/${vendor}/lib"
    if [ -d "$vendor_path" ]; then
        export LD_LIBRARY_PATH="$vendor_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    fi
done

# Add other vendor paths
for extra in gz_tools_vendor gz_ogre_next_vendor gz_dartsim_vendor gz_camellia_vendor gz_server_vendor gz_client_vendor gz_world_vendor gz_resource_vendor gz_testing_vendor gz_signal_vendor; do
    extra_path="/opt/ros/lyrical/opt/${extra}/lib"
    if [ -d "$extra_path" ]; then
        export LD_LIBRARY_PATH="$extra_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    fi
done

# Add ROS 2 lib paths
export LD_LIBRARY_PATH="/opt/ros/lyrical/lib/x86_64-linux-gnu:/opt/ros/lyrical/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# Add gz tools to PATH
export PATH="/opt/ros/lyrical/opt/gz_tools_vendor/bin:$PATH"

# Source ROS 2
source /opt/ros/lyrical/setup.bash

# Set default world file if not specified
if [ -z "$WORLD_FILE" ]; then
    WORLD_FILE="/home/shreyas/projects/NIDAR-SAR-Drone/ros/src/ros2_gz_robots/worlds/nidar_test.sdf"
fi

# Create model path cache file
mkdir -p ~/.cache/gz
echo "$GZ_MODEL_PATH" > ~/.cache/gz/model.path

echo "Starting Gazebo Fortress simulation..."
echo "World: $WORLD_FILE"
echo "Model path: $GZ_MODEL_PATH"
echo ""

# Run Gazebo using the direct binary launcher
# The gz wrapper requires YAML config files that may have issues
GZ_SIM_BIN="/opt/ros/lyrical/opt/gz_sim_vendor/libexec/gz/sim10/gz-sim-main"
GZ_GUI_BIN="/opt/ros/lyrical/opt/gz_sim_vendor/libexec/gz/sim10/gz-sim-gui-client"

if [ "$RUN_GUI" = true ]; then
    # Check if GUI binary exists, fall back to gz client
    if [ -x "$GZ_GUI_BIN" ]; then
        "$GZ_SIM_BIN" -s "$WORLD_FILE" &
        sleep 2
        "$GZ_GUI_BIN" &
    else
        # Use gz client if available via ROS
        ros2 run ros_gz_sim gzclient &
        "$GZ_SIM_BIN" -s "$WORLD_FILE" &
    fi
else
    "$GZ_SIM_BIN" -s "$WORLD_FILE"
fi