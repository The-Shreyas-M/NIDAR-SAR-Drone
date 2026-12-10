#!/bin/bash
# Setup script for Gazebo Fortress (Ignition Gazebo) on Ubuntu 26.04
# This script configures the environment variables needed for Gazebo to work

# Source ROS 2 Lyrical if available
if [ -f /opt/ros/lyrical/setup.bash ]; then
    source /opt/ros/lyrical/setup.bash
fi

# Set GZ_CONFIG_PATH to find YAML configuration files
export GZ_CONFIG_PATH=/opt/ros/lyrical/opt/gz_sim_vendor/share/gz
export IGN_CONFIG_PATH=$GZ_CONFIG_PATH

# Set GZ_MODEL_PATH for custom models
export GZ_MODEL_PATH="/home/shreyas/projects/NIDAR-SAR-Drone/ros/src/ros2_gz_robots/models"

# Add gz tools to PATH
export PATH="/opt/ros/lyrical/opt/gz_tools_vendor/bin:$PATH"

# Build comprehensive LD_LIBRARY_PATH for all vendor libraries
# Include ALL vendor library paths for Gazebo Fortress
export LD_LIBRARY_PATH=""

# Add each vendor lib path (order matters for symbol resolution)
# The gz_sim_vendor libraries must come first for proper symbol resolution
for vendor in sdformat_vendor gz_common_vendor gz_math_vendor gz_utils_vendor gz_transport_vendor gz_msgs_vendor gz_msgs_vendor gz_fuel_tools_vendor gz_plugin_vendor gz_rendering_vendor gz_physics_vendor gz_sensors_vendor gz_gui_vendor; do
    vendor_path="/opt/ros/lyrical/opt/${vendor}/lib"
    if [ -d "$vendor_path" ]; then
        export LD_LIBRARY_PATH="$vendor_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    fi
done

# Add gz_sim_vendor libraries (core sim functionality)
gz_sim_lib="/opt/ros/lyrical/opt/gz_sim_vendor/lib"
if [ -d "$gz_sim_lib" ]; then
    export LD_LIBRARY_PATH="$gz_sim_lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi

# Add other vendor libraries
for vendor in gz_tools_vendor gz_ogre_next_vendor gz_dartsim_vendor gz_camellia_vendor gz_server_vendor gz_client_vendor gz_world_vendor gz_resource_vendor gz_testing_vendor gz_signal_vendor; do
    vendor_path="/opt/ros/lyrical/opt/${vendor}_vendor/lib"
    if [ -d "$vendor_path" ]; then
        export LD_LIBRARY_PATH="$vendor_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    fi
done

# Also add gz gui client library path
if [ -f "/opt/ros/lyrical/opt/gz_sim_vendor/libexec/gz/sim10/gz-sim-gui-client" ]; then
    export LD_LIBRARY_PATH="/opt/ros/lyrical/opt/gz_sim_vendor/libexec/gz/sim10${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi

# Add ROS 2 lib paths
export LD_LIBRARY_PATH="/opt/ros/lyrical/lib/x86_64-linux-gnu:/opt/ros/lyrical/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# Create model and world path files for Gazebo
mkdir -p ~/.cache/gz
echo "$GZ_MODEL_PATH" > ~/.cache/gz/model.path

echo "Gazebo Fortress environment configured"
echo "Run 'gz sim -s <world_file>' to start server"
echo "Run 'gz gui' to start GUI client"