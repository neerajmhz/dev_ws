import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node


def generate_launch_description():

    package_name = 'ex_bot'  # your package

    # 1. Robot State Publisher launch
    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory(package_name),
                'launch',
                'rsp.launch.py'
            )
        ]),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # 2. Gazebo simulation launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ])
    )

    # 3. Spawn robot into Gazebo after delay
    spawn_entity_with_delay = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=['-topic', 'robot_description',
                           '-entity', 'ex_bot'],
                output='screen'
            )
        ]
    )

    # 4. Controller Manager Node (ros2_control_node)
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[os.path.join(
            get_package_share_directory(package_name),
            'config',
            'controllers.yaml'
        )],
        output='screen'
    )

    # 5. Spawner for joint_state_broadcaster
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager-timeout', '50'],
        output='screen'
    )

    # 6. Spawner for diff drive controller
    diff_drive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_cont', '--controller-manager-timeout', '50'],
        output='screen'
    )

    return LaunchDescription([
        rsp,
        gazebo,
        spawn_entity_with_delay,
        controller_manager,
        joint_state_broadcaster_spawner,
        diff_drive_controller_spawner
    ])
