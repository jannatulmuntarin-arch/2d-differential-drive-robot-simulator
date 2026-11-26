# 2D Differential Drive Robot Simulator

A 2D robotics simulator built with Python and Pygame. It models a
differential-drive robot and allows users to control its movement,
observe its trajectory, and interact with obstacles.

## Features

- 2D simulation environment with coordinate grid
- Differential-drive robot model
- Keyboard-based movement and rotation
- Differential-drive kinematics
- Real-time wheel speed and velocity telemetry
- Robot position and heading display
- Trajectory visualization
- Obstacle placement and collision detection
- Robot boundary protection
- Pause and resume functionality
- Simulation reset
- Adjustable movement speed
- Distance, collision, and time statistics
- Toggleable trajectory and obstacle visibility

## Controls

| Key | Action |
|---|---|
| W | Move forward |
| S | Move backward |
| A | Turn left |
| D | Turn right |
| SPACE | Pause / Resume |
| R | Reset simulation |
| C | Clear trajectory |
| T | Toggle trajectory |
| O | Toggle obstacle visibility |
| + / - | Increase / Decrease speed |

## Installation

1. Install Python.
2. Clone this repository.
3. Open the project directory in a terminal.
4. Install the required dependency:

```bash
python -m pip install -r requirements.txt