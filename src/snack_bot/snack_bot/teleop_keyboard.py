"""
Keyboard Teleop for Snack Bot (Mecanum Drive)

Controls:
  Moving:           Strafe:
    w                 q   e
  a   d
    s                 z   c

  w/s : forward/backward
  a/d : rotate left/right
  q/e : strafe diagonal forward-left/forward-right
  z/c : strafe diagonal backward-left/backward-right

  Space : stop
  Shift : boost (2x speed)
  Escape : quit

Publishes to /cmd_vel (geometry_msgs/Twist)
"""

import sys
import termios
import tty
import select

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


# Key bindings: (linear_x, linear_y, angular_z)
KEY_BINDINGS = {
    'w': (1.0, 0.0, 0.0),   # Forward
    's': (-1.0, 0.0, 0.0),  # Backward
    'a': (0.0, 0.0, 1.0),   # Rotate left
    'd': (0.0, 0.0, -1.0),  # Rotate right
    'q': (1.0, 1.0, 0.0),   # Forward + strafe left
    'e': (1.0, -1.0, 0.0),  # Forward + strafe right
    'z': (-1.0, 1.0, 0.0),  # Backward + strafe left
    'c': (-1.0, -1.0, 0.0), # Backward + strafe right
    # Pure strafe (if you want)
    'j': (0.0, 1.0, 0.0),   # Strafe left
    'l': (0.0, -1.0, 0.0),  # Strafe right
}

HELP_TEXT = """
Snack Bot Teleop - Mecanum Drive
---------------------------------
Movement:       Strafe:
   w              q   e
 a   d
   s              z   c

w/s: forward/backward    a/d: rotate
q/e/z/c: diagonal strafe
j/l: pure strafe left/right

Space: STOP    Escape: quit
Hold Shift for 2x speed
---------------------------------
"""


class TeleopKeyboard(Node):
    def __init__(self):
        super().__init__('teleop_keyboard')

        # Parameters
        self.declare_parameter('linear_speed', 0.5)   # m/s
        self.declare_parameter('angular_speed', 1.0)  # rad/s
        self.declare_parameter('boost_multiplier', 2.0)

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        self.boost = self.get_parameter('boost_multiplier').value

        # Publisher
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # Publish rate
        self.timer = self.create_timer(0.1, self.publish_cmd)  # 10 Hz

        # Current command
        self.target_vx = 0.0
        self.target_vy = 0.0
        self.target_wz = 0.0

        self.get_logger().info('Teleop keyboard started')
        print(HELP_TEXT)

    def publish_cmd(self):
        """Publish current velocity command."""
        msg = Twist()
        msg.linear.x = self.target_vx
        msg.linear.y = self.target_vy
        msg.angular.z = self.target_wz
        self.cmd_vel_pub.publish(msg)

    def process_key(self, key: str, shift_pressed: bool = False):
        """Process a key press and update velocity targets."""
        multiplier = self.boost if shift_pressed else 1.0

        if key == ' ':
            # Stop
            self.target_vx = 0.0
            self.target_vy = 0.0
            self.target_wz = 0.0
            print("STOP")
        elif key.lower() in KEY_BINDINGS:
            vx, vy, wz = KEY_BINDINGS[key.lower()]
            self.target_vx = vx * self.linear_speed * multiplier
            self.target_vy = vy * self.linear_speed * multiplier
            self.target_wz = wz * self.angular_speed * multiplier
            print(f"vx={self.target_vx:.2f} vy={self.target_vy:.2f} wz={self.target_wz:.2f}", end='\r')


def get_key(timeout=0.1):
    """Get a single keypress from terminal."""
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)
        if rlist:
            key = sys.stdin.read(1)
            return key
        return None
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)


def main(args=None):
    rclpy.init(args=args)
    node = TeleopKeyboard()

    try:
        while rclpy.ok():
            key = get_key(0.1)
            if key:
                if key == '\x1b':  # Escape
                    print("\nExiting...")
                    break
                elif key == '\x03':  # Ctrl+C
                    break
                else:
                    # Check for shift (uppercase letter)
                    shift = key.isupper()
                    node.process_key(key, shift)

            rclpy.spin_once(node, timeout_sec=0)

    except KeyboardInterrupt:
        pass
    finally:
        # Stop motors on exit
        node.target_vx = 0.0
        node.target_vy = 0.0
        node.target_wz = 0.0
        node.publish_cmd()

        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
