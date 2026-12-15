**English** | [Türkçe](README.tr.md)

# nova_sensors

This package is reserved for adding sensors to the NOVA AUV simulation.

## Sensors to Be Added

| Sensor | Gazebo Plugin | Topic |
|--------|--------------|-------|
| IMU (BNO085) | `libgazebo_ros_imu_sensor.so` | `/imu/data` |
| DVL A50 | custom plugin or mock node | `/dvl/data` |
| Ping360 Sonar | `libgazebo_ros_ray_sensor.so` | `/sonar/scan` |
| Pressure Sensor | custom mock node | `/pressure/data` |
| Depth Camera | `libgazebo_ros_camera.so` | `/camera/image_raw` |

## How to Add a Sensor

1. Add the sensor link to the URDF (`nova_description/urdf/nova.urdf.xacro`)
2. Add the Gazebo plugin to `nova_description/urdf/nova.gazebo.xacro`
3. Write the sensor node in this package (if needed)
4. Update the launch file in `nova_bringup/launch/simulation.launch.py`

## Dependencies

```bash
sudo apt install ros-humble-gazebo-plugins
```
