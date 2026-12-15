**English** | [Türkçe](README.tr.md)

# NOVA AUV — Underwater Vehicle Simulation Platform

**ROS2 Humble · Gazebo Classic · Ubuntu 22.04**  
**6-DoF · 8 Thrusters · BlueRobotics T200**

---

## Screenshots

| RViz — Robot Model | RViz — TF Tree |
|:-------------------:|:---------------:|
| ![RViz Robot](docs/rviz_robot.png) | ![RViz TF](docs/rviz_tf.png) |

| RViz — TF Frames | Gazebo — Underwater Simulation |
|:---------------------:|:---------------------------:|
| ![TF Frames](docs/rviz_tf_only.png) | ![Gazebo](docs/gazebo_sim.png) |

---

## Contents

- [About the Project](#about-the-project)
- [System Architecture](#system-architecture)
- [TF Tree](#tf-tree)
- [ROS2 Topic Map](#ros2-topic-map)
- [Vehicle Specifications](#vehicle-specifications)
- [Thruster Configuration](#thruster-configuration)
- [Installation](#installation)
- [Usage](#usage)
- [Package Structure](#package-structure)

---

## About the Project

NOVA is an 8-thruster, 6-DoF autonomous underwater vehicle (AUV) platform that runs in a physics simulation based on Gazebo Classic.

**Key features:**
- Quadratic hydrodynamic drag (realistic water resistance model)
- Invertible thruster solution using a 6×8 Thrust Allocation Matrix (TAM)
- PID controllers for depth / heading / surge
- Manual 6-DoF control from the keyboard
- Modular package structure (sensor and autonomy layers can be extended)

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        ROS2 HUMBLE STACK                        │
│                                                                 │
│  ┌────────────┐    ┌──────────────────┐    ┌─────────────────┐ │
│  │  teleop.py │    │  pid_controller  │    │  nova_autonomy  │ │
│  │ (keyboard) │    │ (depth/heading)  │    │  (future phase) │ │
│  └─────┬──────┘    └────────┬─────────┘    └────────┬────────┘ │
│        │                    │                        │          │
│        └────────────────────┴────────────────────────┘          │
│                             │                                   │
│                      /cmd_vel (Twist)                           │
│                             │                                   │
│                    cmd_vel_to_wrench                            │
│                             │                                   │
│                   /control/wrench_cmd                           │
│                      ┌──────┴──────┐                            │
│                      ▼             ▼                            │
│            thruster_allocator  hydrodynamics                   │
│                      │             │                            │
│              /thrusters/commands   │  (drag computation)       │
│                                    ▼                            │
│                             gazebo_bridge                       │
│                                    │                            │
└────────────────────────────────────┼────────────────────────────┘
                                     │
                           /nova/gazebo_ros_force
                                     │
                              ┌──────▼──────┐
                              │   GAZEBO    │
                              │  CLASSIC    │
                              │ underwater  │
                              │   .world    │
                              └─────────────┘
```

---

## TF Tree

```
world
 └── base_link          (robot_state_publisher — from the URDF)
      ├── thruster_1_link    (front right horizontal — +45°)
      ├── thruster_2_link    (front left horizontal  — +135°)
      ├── thruster_3_link    (rear left horizontal   — +45°)
      ├── thruster_4_link    (rear right horizontal  — -45°)
      ├── thruster_5_link    (front right vertical)
      ├── thruster_6_link    (front left vertical)
      ├── thruster_7_link    (rear right vertical)
      └── thruster_8_link    (rear left vertical)
```

> To view the live TF tree: `ros2 run tf2_tools view_frames`

---

## ROS2 Topic Map

```
User / Autonomy node
  └─► /cmd_vel  (Twist)
           │
           ▼
  cmd_vel_to_wrench  (20 N·s/m · linear, 3 N·m·s/rad · angular)
           │
           └─► /control/wrench_cmd  (Wrench)
                    ├──────────────────────────────────────────────┐
                    ▼                                              ▼
          thruster_allocator                               hydrodynamics
          6×8 TAM pseudo-inverse                  ρ·Cd·A·v·|v| drag
                    │                                              │
                    ▼                                              ▼
          /thrusters/commands                   /nova/drag_wrench (diagnostic)
          (8× PWM, 1100-1900 μs)                              +
                                                   /nova/gazebo_ros_force
                                                              │
                    gazebo_bridge ◄────────────────────────────┘
                           │
                           └─► /nova/gazebo_ros_force ──► Gazebo physics engine

Sensors (future phase):
  /pressure/data   (PressureData) ──► pid_controller
  /dvl/data        (DvlData)      ──► pid_controller
  /imu/data        (ImuData)      ──► pid_controller + autonomy

Setpoints:
  /setpoint/depth   (Float64) ──► pid_controller
  /setpoint/heading (Float64) ──► pid_controller
  /setpoint/surge   (Float64) ──► pid_controller
```

---

## Vehicle Specifications

### Mechanical

| Parameter | Value |
|-----------|-------|
| Length (X) | ~0.47 m |
| Width (Y) | 0.625 m |
| Height (Z) | 0.35 m |
| Mass | 15 kg |
| Buoyancy | Neutral (gravity = 0) |

### Inertia Tensor

| Axis | Value |
|-------|-------|
| Ixx (Roll) | 0.466 kg·m² |
| Iyy (Pitch) | 0.801 kg·m² |
| Izz (Yaw) | 0.641 kg·m² |

### Hydrodynamic Drag

Quadratic model: `F_drag = -0.5 · ρ · Cd · A · v · |v|`  
Water density (salt water): **ρ = 1025 kg/m³**

| Axis | Cd × A | Comment |
|-------|--------|-------|
| Surge (X) | 0.0175 m² | Streamlined hull, low drag |
| Sway (Y) | 0.175 m² | Side profile, high drag |
| Heave (Z) | 0.250 m² | Top/bottom profile, highest drag |
| Roll (Rx) | 0.012 | Rotational damping |
| Pitch (Ry) | 0.018 | Rotational damping |
| Yaw (Rz) | 0.018 | Rotational damping |

### PID Controller Parameters

| Controller | Kp | Ki | Kd | Rate |
|-----------|----|----|-----|---------|
| Depth (Z) | 20.0 | 0.1 | 5.0 | 50 Hz |
| Heading (Yaw) | 15.0 | 0.05 | 3.0 | 50 Hz |
| Surge (X) | 10.0 | 0.0 | 2.0 | 50 Hz |

---

## Thruster Configuration

8× **BlueRobotics T200** — Max ±40 N, PWM: 1100–1900 μs

```
Top view (horizontal thrusters):

          ► (Forward)
       T2 ╲       ╱ T1
          ╲     ╱
    ┌──────╲───╱──────┐
    │       ╲ ╱       │
    │        X        │  ← hull center
    │       ╱ ╲       │
    └──────╱───╲──────┘
       T3 ╱       ╲ T4
          ► (Forward, angled 45°)

Side view (vertical thrusters):
  T5 (front right) ↕   T6 (front left) ↕
  T7 (rear right) ↕    T8 (rear left) ↕
```

### Thruster Positions (relative to base_link)

**Horizontal (Surge / Sway / Yaw):**

| Thruster | Position (x, y, z) m | Yaw angle | Role |
|----------|----------------------|-----------|-----|
| T1 | (0.220, −0.150, −0.025) | −135° | Front right |
| T2 | (0.220, +0.150, −0.025) | +135° | Front left |
| T3 | (−0.220, +0.150, −0.025) | +45° | Rear left |
| T4 | (−0.220, −0.150, −0.025) | −45° | Rear right |

**Vertical (Heave / Roll / Pitch):**

| Thruster | Position (x, y, z) m | Pitch angle | Role |
|----------|----------------------|-------------|-----|
| T5 | (0.100, −0.180, +0.035) | +90° | Front right |
| T6 | (0.100, +0.180, +0.035) | +90° | Front left |
| T7 | (−0.100, −0.180, +0.035) | +90° | Rear right |
| T8 | (−0.100, +0.180, +0.035) | +90° | Rear left |

---

## Installation

### Dependencies

```bash
sudo apt install \
  ros-humble-desktop \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-robot-state-publisher \
  ros-humble-xacro \
  ros-humble-gazebo-ros2-control

pip install numpy
```

### Build

```bash
cd ~/novasim_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

---

## Usage

### Full Simulation (Gazebo + RViz + Control)

```bash
ros2 launch nova_bringup simulation.launch.py
```

This opens Gazebo (underwater environment) and RViz (robot model + TF). All control nodes start automatically.

### Manual Control (Teleop)

```bash
# In a separate terminal:
ros2 run nova_control teleop
```

| Key | Motion |
|-----|---------|
| `W` / `S` | Forward / Backward (Surge) |
| `A` / `D` | Left / Right (Sway) |
| `Q` / `E` | Yaw left / right (Yaw) |
| `Y` / `H` | Up / Down (Heave) |
| `T` / `G` | Increase / decrease speed |
| `Space` | Stop |

### Robot Model Only (without Gazebo)

```bash
ros2 launch nova_description display.launch.py
```

### Verifying the System

```bash
# Running nodes
ros2 node list

# Watch the thruster PWM output
ros2 topic echo /thrusters/commands

# Watch the wrench command
ros2 topic echo /control/wrench_cmd

# View the TF tree
ros2 run tf2_tools view_frames
```

---

## Package Structure

```
nova_sim_ws/
├── docs/
│   ├── gazebo_sim.png         # Gazebo underwater simulation screenshot
│   ├── rviz_robot.png         # RViz robot model
│   ├── rviz_tf.png            # RViz TF + robot
│   └── rviz_tf_only.png       # RViz TF frames only
│
└── src/
    ├── nova_msgs/             # Custom message types
    │   └── msg/
    │       ├── ThrusterCommand.msg   # 8× PWM values (1100-1900 μs)
    │       ├── DvlData.msg           # DVL velocity + validity + altitude
    │       ├── PressureData.msg      # Pressure sensor (depth in m, Pa)
    │       └── ImuData.msg           # IMU (quaternion, angular velocity, acceleration)
    │
    ├── nova_description/      # Robot description
    │   ├── urdf/
    │   │   ├── nova.urdf.xacro       # Main URDF (8 thrusters + hull)
    │   │   └── nova.gazebo.xacro     # Gazebo physics plugins
    │   ├── meshes/nova26.stl         # AUV hull 3D model
    │   ├── worlds/underwater.world   # Gazebo underwater world
    │   ├── rviz/nova.rviz            # RViz configuration
    │   └── launch/display.launch.py  # RViz only
    │
    ├── nova_control/          # Control algorithms
    │   └── nova_control/
    │       ├── thruster_allocator.py  # 6×8 TAM → PWM solution
    │       ├── cmd_vel_to_wrench.py   # Twist → Wrench conversion
    │       ├── hydrodynamics.py       # Quadratic drag simulation
    │       ├── gazebo_bridge.py       # Wrench → Gazebo plugin bridge
    │       ├── pid_controller.py      # Depth/heading/surge PID
    │       └── teleop.py              # 6-DoF keyboard control
    │
    ├── nova_bringup/          # Launch files
    │   └── launch/
    │       ├── simulation.launch.py   # Full system launcher
    │       └── phase1_launch.py       # Phase 1 (autonomy — in development)
    │
    ├── nova_sensors/          # Sensor integration (future phase)
    └── nova_autonomy/         # Autonomous control (future phase)
```

---

## Development Roadmap

| Phase | Status | Scope |
|-----|-------|--------|
| **Phase 0** | ✅ Done | Physics simulation, thruster configuration, teleop |
| **Phase 1** | 🔄 In progress | DVL + IMU + pressure sensor integration, PID depth/heading hold |
| **Phase 2** | 📋 Planned | EKF sensor fusion, autonomous depth/heading hold |
| **Phase 3** | 📋 Planned | Waypoint navigation, mission planner, obstacle detection |

---

**Developer:** Ahmet Selim İlhan
