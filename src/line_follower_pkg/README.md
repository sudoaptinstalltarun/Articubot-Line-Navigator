# Line Follower Package

This ROS2 package provides line following nodes for robotic navigation, integrated with Nav2.

## Dependencies

### ROS2 Packages
- rclpy
- sensor_msgs
- geometry_msgs
- cv_bridge
- nav2_msgs
- nav_msgs

### Python Packages
- opencv-python
- numpy

## Installation

1. Ensure ROS2 is installed and sourced.
2. Clone or copy this package to your ROS2 workspace src directory.
3. Install Python dependencies:
   ```bash
   pip install opencv-python numpy
   ```
4. Build the package:
   ```bash
   colcon build --packages-select line_follower_pkg
   ```
5. Source the workspace:
   ```bash
   source install/setup.bash
   ```

## Usage

### Goal Red Line Follower
This node acts as a Nav2 action server for `navigate_to_pose`, following red lines when goals are received.

Run:
```bash
ros2 run line_follower_pkg goal_follower
```

### Guided Line Follower
Advanced line follower with sign recognition (red, green, blue).

Run:
```bash
ros2 run line_follower_pkg guided_follower
```

Ensure camera topics and Nav2 are properly configured.