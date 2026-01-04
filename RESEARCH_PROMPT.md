# Research Prompt for Snack Bot

Copy/paste this into Claude web UI or VS Code Claude extension (research mode if available):

---

## Prompt

I'm building a robot car on an NVIDIA Orin Nano 8GB running JetPack R36.4 (Ubuntu 22.04) with ROS2 Humble. I need you to research the following topics and provide practical, specific information I can use.

### Hardware Setup

**1. Arducam IMX477 Camera on Jetson Orin Nano**
- How to connect IMX477 (Pi HQ Camera) to Orin Nano via CSI
- Required software/drivers (is it plug-and-play or need config?)
- Any Jetson-specific setup (nvarguscamerasrc, etc.)
- How to access it from ROS2 (which camera node package?)
- Known issues or gotchas

**2. L298N Motor Driver Wiring to Orin Nano**
- GPIO pin mapping for Orin Nano (which pins support PWM?)
- Wiring diagram for 2x L298N controlling 4 TT motors
- Power considerations (can L298N logic run on 3.3V or need level shifter?)
- Python library for Jetson GPIO control in ROS2 context

**3. ESP32 as Motor Controller (alternative architecture)**
- Pros/cons of using ESP32 for real-time motor PWM vs direct Orin GPIO
- Communication options: Serial UART vs WiFi vs micro-ROS
- Example ESP32 firmware that accepts velocity commands
- How to integrate with ROS2 on Orin (rosserial? micro-ros-agent?)

### Software/Libraries

**4. Mecanum Wheel Kinematics**
- Forward kinematics: wheel speeds -> robot velocity
- Inverse kinematics: robot velocity (cmd_vel) -> wheel speeds
- Standard conventions (which wheel is which, rotation directions)
- Any existing ROS2 packages for mecanum drive?

**5. PyTorch on Jetson Orin Nano**
- Best way to install (NVIDIA's wheel vs pip vs container?)
- Which version is compatible with JetPack 6 / CUDA 12.6?
- Any gotchas for ARM64 / Jetson?

### Future Planning

**6. 6DOF Arm Options**
- Is LewanSoul 6DOF a good choice for this project?
- Alternatives in similar price range
- ROS2 control options (moveit2? simple servo control?)
- Power requirements (can run from same 7.4V battery?)

Please provide specific commands, code snippets, pinout numbers, and links where relevant. Focus on what actually works on Jetson/ARM64, not generic x86 instructions.

---

## Context Files

If the Claude instance can access files, point it to:
- `~/ros2_ws/CLAUDE.md` - project context
- `~/ros2_ws/COMPONENTS.md` - parts list

## Notes

- VS Code Claude extension: may not have "research mode" but can still answer these questions
- Web UI Claude: can do web search if you enable it
- Save the research output to `~/ros2_ws/RESEARCH_NOTES.md` for future reference
