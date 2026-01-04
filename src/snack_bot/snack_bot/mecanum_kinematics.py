"""
Mecanum Wheel Kinematics for Snack Bot

Wheel layout (top view):
    Front
  [0]   [1]     (front-left, front-right)
    \\   /      (roller angles)
    /   \\
  [2]   [3]     (rear-left, rear-right)
    Back

Each wheel has rollers at 45 degrees, allowing omnidirectional movement.
"""

import math
from dataclasses import dataclass


@dataclass
class RobotDimensions:
    """Robot physical dimensions in meters."""
    wheel_radius: float = 0.033  # 66mm mecanum wheels / 2
    wheel_base: float = 0.15     # distance between left and right wheels
    track_width: float = 0.15    # distance between front and rear wheels

    @property
    def lx_ly_sum(self) -> float:
        """Sum of half wheel_base and half track_width, used in kinematics."""
        return (self.wheel_base / 2) + (self.track_width / 2)


@dataclass
class WheelSpeeds:
    """Angular velocities for each wheel in rad/s."""
    front_left: float = 0.0
    front_right: float = 0.0
    rear_left: float = 0.0
    rear_right: float = 0.0

    def to_list(self) -> list:
        return [self.front_left, self.front_right, self.rear_left, self.rear_right]

    def clamp(self, max_speed: float) -> 'WheelSpeeds':
        """Clamp all wheel speeds to max_speed while preserving ratios."""
        speeds = self.to_list()
        max_actual = max(abs(s) for s in speeds)
        if max_actual > max_speed and max_actual > 0:
            scale = max_speed / max_actual
            return WheelSpeeds(
                front_left=self.front_left * scale,
                front_right=self.front_right * scale,
                rear_left=self.rear_left * scale,
                rear_right=self.rear_right * scale,
            )
        return self


@dataclass
class Velocity:
    """Robot velocity in body frame."""
    vx: float = 0.0   # forward velocity (m/s)
    vy: float = 0.0   # lateral velocity (m/s), positive = left
    wz: float = 0.0   # angular velocity (rad/s), positive = counter-clockwise


def inverse_kinematics(vel: Velocity, dims: RobotDimensions = RobotDimensions()) -> WheelSpeeds:
    """
    Convert robot velocity to wheel speeds.

    Mecanum inverse kinematics:
    ω_fl = (1/r) * (vx - vy - (lx+ly)*wz)
    ω_fr = (1/r) * (vx + vy + (lx+ly)*wz)
    ω_rl = (1/r) * (vx + vy - (lx+ly)*wz)
    ω_rr = (1/r) * (vx - vy + (lx+ly)*wz)

    Args:
        vel: Desired robot velocity
        dims: Robot dimensions

    Returns:
        WheelSpeeds for each motor
    """
    r = dims.wheel_radius
    k = dims.lx_ly_sum

    return WheelSpeeds(
        front_left  = (vel.vx - vel.vy - k * vel.wz) / r,
        front_right = (vel.vx + vel.vy + k * vel.wz) / r,
        rear_left   = (vel.vx + vel.vy - k * vel.wz) / r,
        rear_right  = (vel.vx - vel.vy + k * vel.wz) / r,
    )


def forward_kinematics(wheels: WheelSpeeds, dims: RobotDimensions = RobotDimensions()) -> Velocity:
    """
    Convert wheel speeds to robot velocity.

    Args:
        wheels: Current wheel angular velocities
        dims: Robot dimensions

    Returns:
        Robot velocity in body frame
    """
    r = dims.wheel_radius
    k = dims.lx_ly_sum

    # Average the contributions from all wheels
    vx = (r / 4) * (wheels.front_left + wheels.front_right + wheels.rear_left + wheels.rear_right)
    vy = (r / 4) * (-wheels.front_left + wheels.front_right + wheels.rear_left - wheels.rear_right)
    wz = (r / (4 * k)) * (-wheels.front_left + wheels.front_right - wheels.rear_left + wheels.rear_right)

    return Velocity(vx=vx, vy=vy, wz=wz)


def wheel_speeds_to_pwm(wheels: WheelSpeeds, max_wheel_speed: float = 10.0) -> list:
    """
    Convert wheel speeds to PWM duty cycles (-100 to 100).

    Args:
        wheels: Wheel angular velocities in rad/s
        max_wheel_speed: Maximum wheel speed in rad/s (at 100% PWM)

    Returns:
        List of 4 PWM values [-100, 100] for [FL, FR, RL, RR]
    """
    clamped = wheels.clamp(max_wheel_speed)
    scale = 100.0 / max_wheel_speed

    return [
        int(clamped.front_left * scale),
        int(clamped.front_right * scale),
        int(clamped.rear_left * scale),
        int(clamped.rear_right * scale),
    ]


# Quick test
if __name__ == '__main__':
    # Test: drive forward
    vel = Velocity(vx=0.5, vy=0.0, wz=0.0)
    wheels = inverse_kinematics(vel)
    print(f"Forward 0.5 m/s: {wheels}")
    print(f"PWM: {wheel_speeds_to_pwm(wheels)}")

    # Test: strafe left
    vel = Velocity(vx=0.0, vy=0.5, wz=0.0)
    wheels = inverse_kinematics(vel)
    print(f"Strafe left 0.5 m/s: {wheels}")
    print(f"PWM: {wheel_speeds_to_pwm(wheels)}")

    # Test: rotate
    vel = Velocity(vx=0.0, vy=0.0, wz=1.0)
    wheels = inverse_kinematics(vel)
    print(f"Rotate 1.0 rad/s: {wheels}")
    print(f"PWM: {wheel_speeds_to_pwm(wheels)}")
