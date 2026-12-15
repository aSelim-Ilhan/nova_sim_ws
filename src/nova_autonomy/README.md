**English** | [Türkçe](README.tr.md)

# nova_autonomy

This package is reserved for the NOVA AUV's autonomous navigation and mission planning code.

## Planned Modules

| Module | Description | Subscribes | Publishes |
|-------|----------|-----------|----------|
| `depth_controller` | Depth PID control | `/pressure/data`, `/imu/data` | `/cmd_vel` |
| `heading_controller` | Yaw PID control | `/imu/data` | `/cmd_vel` |
| `waypoint_navigator` | Waypoint navigation | `/odom` | `/cmd_vel` |
| `mission_planner` | Mission sequencing | — | waypoint goals |
| `ekf_node` | Pose estimation (EKF) | `/imu/data`, `/dvl/data` | `/odom` |

## Control Pipeline

```
mission_planner
    → waypoint_navigator  → /cmd_vel
    → depth_controller    → /cmd_vel
    → heading_controller  → /cmd_vel
         ↓
    cmd_vel_to_wrench (nova_control)
         ↓
    thruster_allocator (nova_control)
         ↓
    /thrusters/commands → STM32
```

## Getting Started

1. Add a new node to this package
2. Include the node in `nova_bringup/launch/simulation.launch.py`
3. Test it in simulation: `ros2 launch nova_bringup simulation.launch.py`

## Suggested Approach

- **Phase 1:** Simple waypoint navigation with depth + yaw PID
- **Phase 2:** DVL + IMU fusion with an EKF for more accurate pose estimation
- **Phase 3:** Nav2 integration, fully autonomous missions
