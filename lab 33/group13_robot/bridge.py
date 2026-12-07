import math
import time

import rclpy
import serial
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool, Float64MultiArray, String

from .control import Controller, distances, wheel_pwm


class Bridge(Node):
    def __init__(self):
        super().__init__('motor_bridge')
        self.controller = Controller()
        self.port = self.declare_parameter('port', '/dev/ttyACM0').value
        self.diameter = self.declare_parameter('wheel_diameter_m', 0.0).value
        self.ticks = self.declare_parameter('ticks_per_wheel_rev', 0).value
        if not math.isfinite(self.diameter) or self.diameter <= 0 or self.ticks <= 0:
            raise ValueError('Set positive wheel_diameter_m and ticks_per_wheel_rev.')
        self.track = self.declare_parameter('track_width_m', 0.0).value
        self.full_speed = self.declare_parameter('full_pwm_speed_mps', 0.0).value
        if not all(math.isfinite(v) and v > 0 for v in (self.track, self.full_speed)):
            raise ValueError('Set positive track_width_m and full_pwm_speed_mps.')
        self.link = serial.Serial(self.port, 115200, timeout=0, write_timeout=0.05)
        self.buffer = bytearray()
        self.discard = False
        self.encoders = self.create_publisher(Float64MultiArray, 'wheel_distance_m', 10)
        self.status = self.create_publisher(String, 'robot_state', 10)
        self.create_subscription(String, 'mode_request', self.mode_request, 10)
        self.create_subscription(Bool, 'obstacle', self.obstacle, 10)
        self.create_subscription(Twist, 'cmd_vel', self.teleop_callback, 1)
        self.create_subscription(Twist, 'autonomy_cmd_vel', self.autonomy_callback, 1)
        self.create_timer(0.05, self.cycle)

    def teleop_callback(self, msg):
        self.drive_request('teleop', msg)

    def autonomy_callback(self, msg):
        self.drive_request('autonomy', msg)

    def drive_request(self, source, msg):
        pwm = wheel_pwm(msg.linear.x, msg.angular.z, self.track, self.full_speed)
        self.controller.command(source, pwm, time.monotonic())

    def send(self):
        left, right = self.controller.output(time.monotonic())
        packet = f'M {left} {right}\n'.encode('ascii')
        if self.link.write(packet) != len(packet):
            raise IOError('incomplete serial write')

    def mode_request(self, msg):
        self.controller.event(msg.data)
        self.send()

    def obstacle(self, msg):
        self.controller.sense(msg.data)
        self.send()

    def cycle(self):
        self.send()
        self.status.publish(String(data=self.controller.state))
        for byte in self.link.read(512):
            if byte == 10:
                if not self.discard:
                    try:
                        values = distances(self.buffer.decode('ascii'), self.diameter, self.ticks)
                        self.encoders.publish(Float64MultiArray(data=values))
                    except ValueError:
                        pass
                self.buffer.clear()
                self.discard = False
            elif len(self.buffer) < 64:
                self.buffer.append(byte)
            else:
                self.discard = True


def main():
    rclpy.init()
    node = None
    try:
        node = Bridge()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            try:
                node.link.write(b'M 0 0\n')
            finally:
                node.link.close()
                node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
