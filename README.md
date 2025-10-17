# IRS_2025_-group-5-
JOE - MAC - NIMA
# Group 5 Intelligent Warehouse System (ROS2 Humble)
This repository contains the complete ROS2 (Humble) simulation and control system developed by Group 5.

## Packages
| Package | Description |
|:--|:--|
| `hand_solo_arm` | Controls the robotic arm using MoveIt and `/move_action`. Includes pick and place sequences. |
| `hand_solo_virtual_nav` | Handles autonomous navigation using Nav2 with predefined waypoints (pickup, evasion, place, return). |
| `pa_warehouse_status` | Display any messages that you want. |

## Requirements
- **ROS2 Humble** on Ubuntu 22.04  
- **Nav2** and **MoveIt2**  
- Gazebo (Fortress or Garden)
- Python 3.10

## Build Instructions
```bash
cd ~/group5
colcon build
source install/setup.bash
ros2 run package node
