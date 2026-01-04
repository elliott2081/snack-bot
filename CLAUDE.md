# Snack Bot Project Context

## Project Overview
Building a robot car on NVIDIA Orin Nano that will eventually:
1. Drive around (Mecanum wheels = omnidirectional)
2. Have a 6DOF arm to fetch things
3. Bring snacks to Dave and toys to Robin (the dog)

## Hardware Platform
- **SBC**: NVIDIA Orin Nano 8GB (JetPack R36.4, Ubuntu 22.04)
- **Chassis**: Mecanum wheel kit with 4x TT motors
- **Motor Drivers**: 4x L298N (need 2 for 4 motors, have spares)
- **Camera**: Arducam IMX477 (12MP, CSI interface)
- **Arm**: Hiwonder xArm ESP32 (~$190 from hiwonder.com) - NOT YET PURCHASED
- **Battery**: 7.4V 5200mAh LiPo
- **Optional MCU**: ESP32 for real-time motor control

See COMPONENTS.md for full parts list.

## Software Installed
- [x] Ubuntu 22.04 (via JetPack)
- [x] CUDA 12.6 (`nvcc` in PATH via ~/.bashrc)
- [x] ROS2 Humble Desktop (sourced in ~/.bashrc)
- [x] ROS2 Navigation2 + SLAM Toolbox
- [x] VS Code
- [x] Docker
- [x] colcon build tools
- [x] PyTorch 2.9.1 (CPU version - see note about Jetson CUDA wheel)

## Workspace Setup
- Location: `~/ros2_ws`
- Package: `snack_bot` (Python, ament_python build type)
- Nodes implemented:
  - `motor_test` - Hello world stub
  - `motor_driver` - Subscribes to /cmd_vel, drives L298N via GPIO
  - `teleop_keyboard` - WASD + strafe control for mecanum
- Launch files:
  - `drive.launch.py` - Starts motor_driver, optionally teleop
- Supporting modules:
  - `mecanum_kinematics.py` - Forward/inverse kinematics for mecanum drive

## Architecture Decisions
1. **Top-mount SBC** - Chassis doesn't fit Orin internally, mount on top for airflow and port access
2. **ROS2 Humble** - LTS version, good Jetson support
3. **Python nodes** - Easier to iterate, performance not critical for high-level logic
4. **Possible ESP32 motor controller** - Could offload real-time PWM to ESP32, communicate via serial/WiFi

## Mecanum Drive Notes
Mecanum wheels require independent control of all 4 motors to achieve omnidirectional movement:
- All forward = drive forward
- All backward = drive backward
- Left side forward + right side backward = rotate
- Diagonal patterns = strafe left/right

Will need to implement Mecanum kinematics in the motor control node.

## Next Steps
1. [ ] Wire up motors to 2x L298N
2. [ ] Connect L298N to Orin GPIO - UPDATE GPIO PINS in motor_driver_node.py!
3. [x] Write motor driver node (subscribe to /cmd_vel, output PWM)
4. [ ] Test basic movement
5. [ ] Set up camera (CSI interface, may need Jetson-specific config)
6. [x] Add teleop (keyboard control) - teleop_keyboard node ready
7. [ ] Computer vision / object detection
8. [x] Navigation / SLAM - Nav2 + slam_toolbox installed
9. [ ] Arm control
10. [ ] Profit (snacks + dog toys)

## Useful Commands
```bash
# Source ROS2
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash

# Build workspace
cd ~/ros2_ws && colcon build

# Run motor driver (needs GPIO wired!)
ros2 run snack_bot motor_driver

# Run teleop keyboard (manual control)
ros2 run snack_bot teleop_keyboard

# Launch both together
ros2 launch snack_bot drive.launch.py teleop:=true

# List topics
ros2 topic list

# Echo cmd_vel
ros2 topic echo /cmd_vel

# Publish test velocity (forward)
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"

# Publish test velocity (strafe left)
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.0, y: 0.5}, angular: {z: 0.0}}"

# Test mecanum kinematics standalone
python3 ~/ros2_ws/src/snack_bot/snack_bot/mecanum_kinematics.py
```

## User Preferences
- Dave uses bash on this machine (also has fish on other machines)
- Alias `dgrc` = `claude --dangerously-skip-permissions`
- Passwordless sudo configured for dave user
- Prefers practical solutions over over-engineering

## Arm Decision

**Chosen: Hiwonder xArm ESP32** - $189.99 from [hiwonder.com](https://www.hiwonder.com/products/xarm-esp32)
- ESP32 controller with Wi-Fi/Bluetooth (open-source, MicroPython)
- 25kg torque base servo, can grab 500g+
- Serial bus servos (easier wiring than PWM)
- Arm's ESP32 connects to Orin via Wi-Fi

Why not others:
- LewanSoul 6DOF (~$136): Plastic gears, basic PWM servos
- Hiwonder xArm 1S (~$200): Proprietary controller, ESP32 version is cheaper
- Yahboom DOFBOT ($339): Way over budget

## Storage Situation

**Current:** Booting from 1TB NVMe SSD (nvme0n1p1) - migration complete!
**Old SD card:** 238GB mmcblk0 - still mounted as backup at /media/dave/, can be removed

## Mobile Connectivity

For demos on the road: use phone as Wi-Fi hotspot. Orin and arm ESP32 both connect to it.
No SIM/LTE needed - M.2 slot already used by NVMe SSD anyway.

## Session Notes
- Initial setup completed 2026-01-03
- Orin Nano is ARM64 (aarch64), same as Dave's Asahi Linux MacBook
- Previous robot experience: PiCar (kit with documentation)
- This build is from individual parts, no kit documentation
