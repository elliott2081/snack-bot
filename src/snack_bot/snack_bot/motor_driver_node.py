"""
Motor Driver Node for Snack Bot

Subscribes to /cmd_vel (geometry_msgs/Twist) and drives 4 mecanum wheels
via 2x L298N motor drivers connected to Jetson Orin Nano GPIO.

L298N Wiring (each board controls 2 motors):
  Board 1: Front Left (FL) and Front Right (FR)
  Board 2: Rear Left (RL) and Rear Right (RR)

Each motor needs 3 pins:
  - IN1, IN2: Direction control
  - ENA/ENB: PWM speed control

TODO: Update GPIO pins based on actual wiring!
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

from .mecanum_kinematics import (
    Velocity,
    WheelSpeeds,
    RobotDimensions,
    inverse_kinematics,
    wheel_speeds_to_pwm,
)

# Try to import Jetson GPIO, fall back to mock for development
try:
    import Jetson.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    print("WARNING: Jetson.GPIO not available, running in simulation mode")


# GPIO Pin Configuration (BCM numbering)
# TODO: Update these based on your actual wiring!
MOTOR_PINS = {
    'FL': {'in1': 7, 'in2': 11, 'pwm': 13},   # Front Left
    'FR': {'in1': 15, 'in2': 16, 'pwm': 18},  # Front Right
    'RL': {'in1': 29, 'in2': 31, 'pwm': 32},  # Rear Left
    'RR': {'in1': 33, 'in2': 35, 'pwm': 37},  # Rear Right
}

PWM_FREQUENCY = 1000  # Hz


class MotorDriverNode(Node):
    def __init__(self):
        super().__init__('motor_driver')

        # Robot dimensions (adjust to match your chassis)
        self.dims = RobotDimensions(
            wheel_radius=0.033,  # 66mm wheels
            wheel_base=0.15,     # Measure your chassis!
            track_width=0.15,
        )

        # Parameters
        self.declare_parameter('max_linear_speed', 1.0)   # m/s
        self.declare_parameter('max_angular_speed', 2.0)  # rad/s
        self.declare_parameter('max_wheel_speed', 10.0)   # rad/s

        self.max_linear = self.get_parameter('max_linear_speed').value
        self.max_angular = self.get_parameter('max_angular_speed').value
        self.max_wheel = self.get_parameter('max_wheel_speed').value

        # Initialize GPIO
        self.pwm_channels = {}
        if GPIO_AVAILABLE:
            self._setup_gpio()
        else:
            self.get_logger().warn('GPIO not available - running in simulation mode')

        # Subscribe to velocity commands
        self.cmd_vel_sub = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10
        )

        # Safety: stop motors if no commands received
        self.timeout_timer = self.create_timer(0.5, self.check_timeout)
        self.last_cmd_time = self.get_clock().now()

        self.get_logger().info('Motor driver node started')

    def _setup_gpio(self):
        """Initialize GPIO pins for motor control."""
        GPIO.setmode(GPIO.BOARD)
        GPIO.setwarnings(False)

        for motor_name, pins in MOTOR_PINS.items():
            # Direction pins
            GPIO.setup(pins['in1'], GPIO.OUT)
            GPIO.setup(pins['in2'], GPIO.OUT)
            GPIO.output(pins['in1'], GPIO.LOW)
            GPIO.output(pins['in2'], GPIO.LOW)

            # PWM pin
            GPIO.setup(pins['pwm'], GPIO.OUT)
            pwm = GPIO.PWM(pins['pwm'], PWM_FREQUENCY)
            pwm.start(0)
            self.pwm_channels[motor_name] = pwm

        self.get_logger().info('GPIO initialized')

    def cmd_vel_callback(self, msg: Twist):
        """Handle incoming velocity commands."""
        self.last_cmd_time = self.get_clock().now()

        # Extract velocities from Twist message
        vel = Velocity(
            vx=msg.linear.x,
            vy=msg.linear.y,
            wz=msg.angular.z
        )

        # Clamp to max speeds
        vel.vx = max(-self.max_linear, min(self.max_linear, vel.vx))
        vel.vy = max(-self.max_linear, min(self.max_linear, vel.vy))
        vel.wz = max(-self.max_angular, min(self.max_angular, vel.wz))

        # Calculate wheel speeds
        wheel_speeds = inverse_kinematics(vel, self.dims)
        pwm_values = wheel_speeds_to_pwm(wheel_speeds, self.max_wheel)

        # Apply to motors
        self.set_motors(pwm_values)

        self.get_logger().debug(
            f'cmd_vel: vx={vel.vx:.2f}, vy={vel.vy:.2f}, wz={vel.wz:.2f} -> '
            f'PWM: {pwm_values}'
        )

    def set_motors(self, pwm_values: list):
        """
        Set motor speeds.

        Args:
            pwm_values: List of 4 PWM values [-100, 100] for [FL, FR, RL, RR]
        """
        motor_names = ['FL', 'FR', 'RL', 'RR']

        for i, (name, pwm) in enumerate(zip(motor_names, pwm_values)):
            if GPIO_AVAILABLE:
                pins = MOTOR_PINS[name]

                # Set direction
                if pwm > 0:
                    GPIO.output(pins['in1'], GPIO.HIGH)
                    GPIO.output(pins['in2'], GPIO.LOW)
                elif pwm < 0:
                    GPIO.output(pins['in1'], GPIO.LOW)
                    GPIO.output(pins['in2'], GPIO.HIGH)
                else:
                    GPIO.output(pins['in1'], GPIO.LOW)
                    GPIO.output(pins['in2'], GPIO.LOW)

                # Set speed (PWM duty cycle)
                self.pwm_channels[name].ChangeDutyCycle(abs(pwm))
            else:
                # Simulation mode - just log
                pass

    def stop_motors(self):
        """Stop all motors."""
        self.set_motors([0, 0, 0, 0])
        self.get_logger().debug('Motors stopped')

    def check_timeout(self):
        """Stop motors if no command received recently."""
        elapsed = (self.get_clock().now() - self.last_cmd_time).nanoseconds / 1e9
        if elapsed > 0.5:
            self.stop_motors()

    def destroy_node(self):
        """Clean up GPIO on shutdown."""
        self.stop_motors()
        if GPIO_AVAILABLE:
            for pwm in self.pwm_channels.values():
                pwm.stop()
            GPIO.cleanup()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = MotorDriverNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
