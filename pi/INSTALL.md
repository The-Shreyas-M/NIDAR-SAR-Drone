# Deploying `pi/` to the drone

`pi/` mirrors what's live on the Pi. Deploy from the repo root over SSH
(`user@rpi`). Never edit the Pi copies by hand — change the repo, redeploy.

```bash
# copy up (filenames = install names, no extensions)
scp pi/bin/* user@rpi:/tmp/
scp pi/systemd/* user@rpi:/tmp/
scp pi/networkmanager/dispatcher.d/90-nidar-ap user@rpi:/tmp/
scp pi/udev/99-rplidar.rules user@rpi:/tmp/

ssh user@rpi
echo <sudo-pw> | sudo -S install -m 0755 /tmp/nidar-portal /usr/local/bin/nidar-portal
echo <sudo-pw> | sudo -S install -m 0755 /tmp/nidar-wifi-fallback /usr/local/bin/nidar-wifi-fallback
echo <sudo-pw> | sudo -S install -m 0755 /tmp/nidar-wifi-watch /usr/local/bin/nidar-wifi-watch
echo <sudo-pw> | sudo -S install -m 0755 /tmp/nidar-ap /usr/local/bin/nidar-ap
echo <sudo-pw> | sudo -S install -m 0644 /tmp/nidar-wifi-fallback.service /etc/systemd/system/nidar-wifi-fallback.service
echo <sudo-pw> | sudo -S install -m 0644 /tmp/nidar-wifi-watch.service /etc/systemd/system/nidar-wifi-watch.service
echo <sudo-pw> | sudo -S install -m 0644 /tmp/nidar-portal.service /etc/systemd/system/nidar-portal.service

# Install udev rules for RPLidar
echo <sudo-pw> | sudo -S install -m 0644 /tmp/99-rplidar.rules /etc/udev/rules.d/
echo <sudo-pw> | sudo -S udevadm control --reload-rules
echo <sudo-pw> | sudo -S udevadm trigger
echo <sudo-pw> | sudo -S systemctl daemon-reload
echo <sudo-pw> | sudo -S systemctl enable --now nidar-wifi-fallback.service nidar-wifi-watch.service nidar-portal.service
```

Verify Wi-Fi services:

```bash
bash -n /usr/local/bin/nidar-wifi-fallback && bash -n /usr/local/bin/nidar-ap \
  && sh -n /etc/NetworkManager/dispatcher.d/90-nidar-ap \
  && python3 -m py_compile /usr/local/bin/nidar-wifi-watch /usr/local/bin/nidar-portal
sudo systemctl is-active nidar-wifi-fallback.service nidar-wifi-watch.service nidar-portal.service
curl -s http://127.0.0.1/api/status | head -c 300; echo
# real proof, not "service started":
sudo reboot   # then: AP must reappear in seconds, http://192.168.50.1/ serves
```

Drift check (repo is source of truth — Pi must match):

```bash
for f in nidar-portal nidar-wifi-fallback nidar-wifi-watch nidar-ap; do
  diff <(cat pi/bin/$f) <(ssh user@rpi "cat /usr/local/bin/$f") && echo "$f OK";
done
```

---

## Install RPLidar C1M1 R2 driver (once, on first boot)

Run on the Pi after `sudo reboot` and fresh Pi OS:

```bash
# Install sllidar_ros2 driver
cd ~/nidar_ws
bash ../../ros/install_lidar_driver.sh

# Verify installation
ls /dev/rplidar  # Should exist after udev rules

# Build nidar_lidar package
source /opt/ros/lyrical/setup.bash
colcon build --packages-select nidar_lidar --symlink-install

# Test driver standalone (no ROS)
# Wait 2-3 seconds for LiDAR to initialize, then check:
cat /dev/rplidar

# Expected output: SCANS, /dev/rplidar responded with data
```

Install lidar node as system service (optional, for auto-start):

```bash
# Build with install
source /opt/ros/lyrical/setup.bash
colcon build --symlink-install --packages-select nidar_lidar

# Copy to system (and add to bashrc ~/.bashrc if not already)
echo <sudo-pw> | sudo -S cp ~/nidar_ws/install/nidar_lidar/lib/nidar_lidar/lidar_node /usr/local/bin/
echo <sudo-pw> | sudo -S chmod +x /usr/local/bin/lidar_node

# Test manual run
sudo lidar_node

# Expected output:
# [INFO] [lidar_node]: ==========================================
# [INFO] [lidar_node]: NIDAR LiDAR Node (RPLidar C1M1 R2 wrapper)
# [INFO] [lidar_node]: ==========================================
# [INFO] [lidar_node]: Driver API: sllidar_ros2
# [INFO] [lidar_node]: Serial port: /dev/rplidar
# [INFO] [lidar_node]: ✓ RPLidar C1M1 R2 connected via sllidar_ros2
# [INFO] [lidar_node]: ✓ Scanning started
```

Troubleshooting LiDAR:

```bash
# 1. Check device exists
ls -l /dev/rplidar

# 2. Check permissions
stat /dev/rplidar

# 3. Test raw serial access (write-only)
echo "test" > /dev/rplidar   # If no error, permissions OK

# 4. Check udev rules installed
sudo udevadm info /sys/class/tty/rplidar

# 5. Debug scan topics
ros2 topic list | grep /scan
ros2 topic echo /scan --once

# 6. Check lidar_node logs
sudo journalctl -u lidar_node -f

# 7. Power-cycle and wait 3 seconds for initialization
```

Common issues:
- **Permission denied**: Reinstall udev rules: `sudo cp /path/to/99-rplidar.rules /etc/udev/rules.d/ && sudo udevadm control --reload-rules`
- **No /scan topic**: LiDAR not connecting — check `/dev/rplidar` raw access, power LED on RPLidar
- **No lidar_node**: Run from workspace: `ros2 run nidar_lidar lidar_node`
- **Wrong baudrate**: Check `lidar_node --ros-args -p baudrate:=460800`
