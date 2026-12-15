"""
NOVA AUV Teleop
  W/S  : forward / backward
  A/D  : strafe left / strafe right
  Q/E  : turn left / turn right (yaw)
  Y/H  : up / down
  Space: stop
"""
import sys
import tty
import termios
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

SPEED_DEFAULT = 1.0
SPEED_STEP    = 0.1
SPEED_MIN     = 0.1
SPEED_MAX     = 5.0

BANNER = """
━━━━━━━━━━━━━━━━━━━━━━━━━━
  NOVA AUV Teleop
━━━━━━━━━━━━━━━━━━━━━━━━━━
  W        : Forward
  S        : Backward
  A        : Strafe left
  D        : Strafe right
  Q        : Turn left (yaw)
  E        : Turn right (yaw)
  Y        : Up
  H        : Down
  T        : Speed up
  G        : Slow down
  Space    : Stop
  Ctrl+C   : Quit
━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    key = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key


class TeleopNode(Node):
    def __init__(self):
        super().__init__('nova_teleop')
        self._pub = self.create_publisher(Twist, '/cmd_vel', 10)
        print(BANNER)

    def run(self):
        settings = termios.tcgetattr(sys.stdin)
        speed = SPEED_DEFAULT
        print(f'  Speed: {speed:.1f} m/s')
        try:
            while rclpy.ok():
                key = get_key(settings).lower()
                if key == '\x03':
                    break

                twist = Twist()
                action = ''

                if key == 't':
                    speed = min(speed + SPEED_STEP, SPEED_MAX)
                    action = f'Speed up → {speed:.1f}'
                elif key == 'g':
                    speed = max(speed - SPEED_STEP, SPEED_MIN)
                    action = f'Slow down → {speed:.1f}'
                elif key == 'w':
                    twist.linear.x  =  speed; action = 'Forward'
                elif key == 's':
                    twist.linear.x  = -speed; action = 'Backward'
                elif key == 'a':
                    twist.linear.y  =  speed; action = 'Strafe left'
                elif key == 'd':
                    twist.linear.y  = -speed; action = 'Strafe right'
                elif key == 'y':
                    twist.linear.z  =  speed; action = 'Up'
                elif key == 'h':
                    twist.linear.z  = -speed; action = 'Down'
                elif key == 'q':
                    twist.angular.z =  speed; action = 'Turn left'
                elif key == 'e':
                    twist.angular.z = -speed; action = 'Turn right'
                elif key == ' ':
                    action = 'Stop'

                print(f'\r  {action:<25} [speed: {speed:.1f}]', end='', flush=True)
                self._pub.publish(twist)
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
            self._pub.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = TeleopNode()
    node.run()
    rclpy.shutdown()
