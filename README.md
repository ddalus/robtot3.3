# robtot3.3

Open pi with ros2 terminal:

```bash
mkdir -p ~/ros2_ws/src
git clone https://github.com/ddalus/robtot3.3.git ~/robtot3.3
ln -s "$HOME/robtot3.3/lab 33" ~/ros2_ws/src/group13_robot
cd ~/ros2_ws
rosdep install --from-paths src/group13_robot --ignore-src -r -y
colcon build --packages-select group13_robot
```

can updated and rebuild with:

```bash
git -C ~/robtot3.3 pull --ff-only
cd ~/ros2_ws
colcon build --packages-select group13_robot
```

in term 1, enter wheel measurments

```bash
source ~/ros2_ws/install/setup.bash

read -rp "Wheel diameter (m): " DIAMETER
read -rp "Encoder ticks per full wheel turn: " TICKS
read -rp "Distance between left and right wheel centers (m): " TRACK
read -rp "Estimated wheel speed at full PWM (m/s): " SPEED

ros2 run group13_robot motor_bridge --ros-args \
  -p port:=/dev/ttyACM0 \
  -p wheel_diameter_m:="$DIAMETER" \
  -p ticks_per_wheel_rev:="$TICKS" \
  -p track_width_m:="$TRACK" \
  -p full_pwm_speed_mps:="$SPEED"
```

Open 3 diff terminals:

| 1 | `ros2 run group13_robot keyboard` | makes it drive and swap modes |
| 2 | `ros2 run group13_robot spin_demo` | send autonomous spin commands |
| 3 | `ros2 topic echo /wheel_distance_m` | left and right travel in meters |



| `r` | reset e stop  |
| `t` | select Teleop |
| `w` / `s` | foward or back |
| `j` / `l` | left or right |
| `Space` | stop in Teleop |
| `a` | select Autonomy and spin if spin_demo is running |
| `o` / `c` | simulate an obstacle or clear it |
| `x` | latch e stop from any state |
| `q` | request e stop and quit the keyboard node |


wheel_diameter_m = meas across tire use meters
track_width_m = measure side to side, from middle of left to middle of right tires tread


I think 
0.065
120
0.15
0.3
