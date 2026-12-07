"""Wheel commands are signed Arduino PWM values, ordered left then right."""
import math

COMMAND_TIMEOUT = 0.30


class Controller:
    def __init__(self):
        self.state = 'estop'
        self.mode = None
        self.obstacle = False
        self.drive = (0, 0)
        self.last = float('-inf')

    def stop(self, state):
        self.state = state
        self.drive = (0, 0)
        self.last = float('-inf')

    def event(self, event):
        if event == 'estop':
            self.mode = None
            self.stop('estop')
        elif self.state == 'estop':
            if event == 'reset':
                self.stop('idle')
        elif event in ('teleop', 'autonomy'):
            self.mode = event
            self.stop('obstacle_stop' if self.obstacle else event)

    def sense(self, blocked):
        if self.obstacle == blocked:
            return
        self.obstacle = blocked
        if self.mode is not None:
            self.stop('obstacle_stop' if blocked else self.mode)

    def command(self, source, pair, now):
        if source == self.state:
            if len(pair) == 2 and all(-255 <= v <= 255 for v in pair):
                self.drive = tuple(pair)
                self.last = now
            else:
                self.stop(self.state)

    def output(self, now):
        return self.drive if now - self.last < COMMAND_TIMEOUT else (0, 0)


def distances(line, diameter, ticks_per_rev):
    fields = line.split()
    if len(fields) != 3 or fields[0] != 'E':
        raise ValueError('expected E left_ticks right_ticks')
    meters_per_tick = math.pi * diameter / ticks_per_rev
    left_m = int(fields[1]) * meters_per_tick
    right_m = int(fields[2]) * meters_per_tick
    return [left_m, right_m]


def wheel_pwm(linear, angular, track_width, full_speed):
    """Approximate signed PWM from linear (m/s) and angular (rad/s) speed."""
    offset = angular * track_width / 2
    left = linear - offset
    right = linear + offset
    if not math.isfinite(left) or not math.isfinite(right):
        return (0, 0)
    scale = max(full_speed, abs(left), abs(right))
    return round(left / scale * 255), round(right / scale * 255)
