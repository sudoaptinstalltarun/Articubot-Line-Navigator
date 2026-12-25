# Articubot Line Navigator

**Repository**: [https://github.com/sudoaptinstalltarun/Articubot-Line-Navigator](https://github.com/sudoaptinstalltarun/Articubot-Line-Navigator)

This repository contains a ROS2-based robot project featuring Articubot One, integrated with SLAM, navigation, and advanced line following capabilities.

## Overview

The project includes:
- Robot description and simulation in Gazebo
- RViz visualization
- SLAM (Simultaneous Localization and Mapping)
- Nav2 navigation stack
- Custom line following nodes with Nav2 integration

## Prerequisites

- Ubuntu 20.04 or 22.04
- ROS2 Humble or Galactic
- Gazebo
- Python 3.8+

### Install ROS2 Dependencies

```bash
sudo apt update
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-slam-toolbox ros-humble-twist-mux
```

### Install Python Dependencies

```bash
pip install opencv-python numpy
```

## Installation

### 1. Create a ROS 2 Workspace

Create the workspace and source directory if they do not already exist.

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

### 2. Clone the Repository

```bash
git clone https://github.com/sudoaptinstalltarun/Articubot-Line-Navigator.git
```

### 3. Install Dependencies

Source ROS 2 Humble and install the required dependencies using rosdep.

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

### 4. Build the Workspace

```bash
colcon build --symlink-install
```

### 5. Source the Workspace

```bash
source ~/ros2_ws/install/setup.bash
```

### 6. Verify Installation

Confirm that ROS 2 can discover both packages.

```bash
ros2 pkg list | grep -E '^(articubot_one|line_follower_pkg)$'
```



> **Note:** Source the workspace in every new terminal before running ROS 2 commands.
```
## Usage

### 1. Spawn Robot in Gazebo

Launch the robot in Gazebo simulation:

```bash
ros2 launch articubot_one launch_sim.launch.py
```

This will:
- Start Gazebo with the robot
- Launch robot state publisher
- Start controllers

### 2. RViz Visualization

Open RViz to visualize the robot:

```bash
ros2 launch articubot_one launch_sim.launch.py rviz:=true
```

Or separately:
```bash
ros2 run rviz2 rviz2 -d src/articubot_one/config/main.rviz
```

### 3. SLAM (Mapping)

To create a map using SLAM:

```bash
ros2 launch articubot_one online_async_launch.py
```

This launches:
- SLAM Toolbox for mapping
- Teleoperation for manual control

Control the robot using keyboard:
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Save the map:
```bash
mkdir -p ~/maps
ros2 run nav2_map_server map_saver_cli -f ~/maps/my_map```

### 4. Navigation Setup

For navigation with a pre-built map:

```bash
ros2 launch articubot_one navigation_launch.py
```

This starts:
- Map server with your saved map
- AMCL for localization
- Nav2 stack (planner, controller, etc.)

### 5. Line Following Integration

The line follower integrates with Nav2 for goal-based navigation along lines.

#### Basic Line Following

Run the guided line follower:
```bash
ros2 run line_follower_pkg guided_follower
```

#### Nav2-Integrated Line Following

For navigation that switches to line following when goals are set:

```bash
ros2 run line_follower_pkg goal_follower
```

This node:
- Acts as a Nav2 action server
- Receives navigation goals from RViz
- Follows red lines to reach the goal

## Complete Workflow

1. **Simulation Setup**:
   ```bash
   ros2 launch articubot_one launch_sim.launch.py
   ```

2. **Mapping** (if needed):
   ```bash
   ros2 launch articubot_one online_async_launch.py
   # Drive around and save map
   ```

3. **Navigation**:
   ```bash
   ros2 launch articubot_one navigation_launch.py
   ```

4. **Line Following**:
   ```bash
   ros2 run line_follower_pkg goal_follower
   ```

5. **RViz Control**:
   - Open RViz
   - Set navigation goals
   - Robot will follow lines to reach goals

## Configuration

### Robot Description
- URDF files in `description/`
- XACRO macros for modular robot building

### Navigation Parameters
- Nav2 config: `config/nav2_params.yaml`
- Twist mux: `config/twist_mux.yaml`

### Line Following
- HSV color thresholds in code
- PID gains adjustable in nodes

## Troubleshooting

### Robot Not Moving
- Check twist_mux priorities
- Ensure controllers are running
- Verify cmd_vel topics

### Navigation Not Working
- Confirm map is loaded
- Check AMCL localization
- Verify goal topics

### Line Following Issues
- Adjust camera calibration
- Tune HSV thresholds for lighting
- Check image topics

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test
4. Submit a pull request

## License

Apache License 2.0

## Acknowledgments

Based on Articulated Robotics' ROS2 robot template.
