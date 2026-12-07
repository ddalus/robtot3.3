import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool, String


def keyboard():
    rclpy.init()
    node = Node('robot_keyboard')
    mode = node.create_publisher(String, 'mode_request', 10)
    obstacle = node.create_publisher(Bool, 'obstacle', 10)
    drive = node.create_publisher(Twist, 'cmd_vel', 1)
    modes = {'x': 'estop', 'r': 'reset', 't': 'teleop', 'a': 'autonomy'}
    velocities = {'w': (0.10, 0.0), 's': (-0.10, 0.0), 'j': (0.0, 1.0),
                  'l': (0.0, -1.0), ' ': (0.0, 0.0)}
    print('x E-Stop | r reset | t teleop | a autonomy | o obstacle | c clear')
    print('w/s forward/back | j/l turn | space stop teleop | q E-Stop and quit')
    previous = termios.tcgetattr(sys.stdin)
    try:
        tty.setcbreak(sys.stdin)
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0)
            if not select.select([sys.stdin], [], [], 0.05)[0]:
                continue
            key = sys.stdin.read(1)
            if key in ('', 'q'):
                break
            if key in modes:
                mode.publish(String(data=modes[key]))
            elif key in ('o', 'c'):
                obstacle.publish(Bool(data=key == 'o'))
            elif key in velocities:
                msg = Twist()
                msg.linear.x, msg.angular.z = velocities[key]
                drive.publish(msg)
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, previous)
        if rclpy.ok():
            mode.publish(String(data='estop'))
            rclpy.spin_once(node, timeout_sec=0.1)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


def spin_demo():
    rclpy.init()
    node = Node('spin_demo')
    pub = node.create_publisher(Twist, 'autonomy_cmd_vel', 1)
    def publish_spin():
        msg = Twist()
        msg.angular.z = 1.0
        pub.publish(msg)

    node.create_timer(0.10, publish_spin)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
