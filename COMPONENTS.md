# Robot Car Components

## Compute
- NVIDIA Orin Nano (8GB) - Main SBC, runs ROS2, vision, planning
- ESP32 (ESP-WROOM-32) - Secondary MCU for real-time motor control (optional)

## Chassis & Drive
- Mecanum Wheel Chassis Car Kit - Aluminum frame, TT motors, omnidirectional movement
- 4x TT Motors (included with chassis)
- 4x Mecanum Wheels (included with chassis)

## Motor Control
- 4x L298N Dual H-Bridge Motor Drivers (4-pack, only need 2 for 4 motors)

## Power
- Zeee 2S 5200mAh LiPo Battery - 7.4V 80C, XT60 connector

## Sensors & Camera
- Arducam IMX477 Pi HQ Camera - 12MP, 1/2.3" sensor, 6mm CS lens, CSI interface

## Manipulator (NOT YET PURCHASED)
- LewanSoul 6DOF Robotic Arm Kit - 5 servos + mechanical claw (candidate)
- Alternative options being considered - see CLAUDE.md

## Wiring
- 120pcs Dupont Jumper Wires - M/F, M/M, F/F assortment

## Spare Chassis (not currently used)
- LewanSoul 4WD Smart Chassis Car Kit - TT motors, 66mm wheels

## Notes
- Mecanum chassis doesn't fit Orin internally - plan to top-mount SBC
- Need 2x L298N to drive all 4 Mecanum motors independently
- Camera designed for Pi but compatible with Jetson via CSI
- ESP32 can handle motor PWM and communicate with Orin over serial/WiFi
