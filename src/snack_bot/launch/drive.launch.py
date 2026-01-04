"""
Launch file for Snack Bot drive system.

Launches:
  - motor_driver_node: Converts cmd_vel to motor PWM
  - (optional) teleop_keyboard: Manual control

Usage:
  ros2 launch snack_bot drive.launch.py
  ros2 launch snack_bot drive.launch.py teleop:=true
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Arguments
        DeclareLaunchArgument(
            'teleop',
            default_value='false',
            description='Launch teleop keyboard node'
        ),
        DeclareLaunchArgument(
            'max_linear_speed',
            default_value='0.5',
            description='Maximum linear speed (m/s)'
        ),
        DeclareLaunchArgument(
            'max_angular_speed',
            default_value='1.5',
            description='Maximum angular speed (rad/s)'
        ),

        # Motor driver node
        Node(
            package='snack_bot',
            executable='motor_driver',
            name='motor_driver',
            parameters=[{
                'max_linear_speed': LaunchConfiguration('max_linear_speed'),
                'max_angular_speed': LaunchConfiguration('max_angular_speed'),
                'max_wheel_speed': 10.0,
            }],
            output='screen',
        ),

        # Teleop node (optional)
        Node(
            package='snack_bot',
            executable='teleop_keyboard',
            name='teleop_keyboard',
            condition=IfCondition(LaunchConfiguration('teleop')),
            parameters=[{
                'linear_speed': LaunchConfiguration('max_linear_speed'),
                'angular_speed': LaunchConfiguration('max_angular_speed'),
            }],
            output='screen',
            prefix='xterm -e',  # Run in separate terminal
        ),
    ])
