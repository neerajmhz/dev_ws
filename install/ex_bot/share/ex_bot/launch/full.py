import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, TextSubstitution
from launch_ros.actions import Node

import xacro


def generate_launch_description():

    # Check if we're told to use sim time
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Process the URDF file
    pkg_path = os.path.join(get_package_share_directory('ex_bot'))
    xacro_file = os.path.join(pkg_path, 'description', 'robot.urdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    
    # Create a robot_state_publisher node
    params = {'robot_description': robot_description_config.toxml(), 'use_sim_time': use_sim_time}
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[params]
    )

    # --- Start of included launch files ---

    # Get the paths to the included launch files
    nav2_launch_file_path = os.path.join(
        get_package_share_directory('ex_bot'),
        'launch',
        'navigation_launch.py'
    )

    localization_launch_file_path = os.path.join(
        get_package_share_directory('ex_bot'),
        'launch',
        'localization_launch.py'
    )
    
    # Create the launch action for navigation
    # This includes the navigation stack
    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([nav2_launch_file_path]),
        launch_arguments={
            'use_sim_time': use_sim_time  # Pass the use_sim_time argument
        }.items(),
    )

    # Create the launch action for localization
    # This includes the localization stack and passes the map path and sim time
    localization_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([localization_launch_file_path]),
        launch_arguments={
            'map': TextSubstitution(text='/home/neeraj/dev_ws/lob2_save.yaml'),
            'use_sim_time': use_sim_time  # Pass the use_sim_time argument
        }.items(),
    )

    # --- End of included launch files ---

    # --- Start of RViz2 node ---
    # Get the RViz2 config file path
    rviz_config_file_path = os.path.join(
        os.path.expanduser('~/dev_ws/rviz2'), 'urc.rviz')

    # Create the RViz2 node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file_path]
    )
    # --- End of RViz2 node ---


    # Launch!
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use sim time if true'),

        node_robot_state_publisher,
        
        # Add the included launch files to the description
        navigation_launch,
        localization_launch,
        
        # Add the RViz2 node to the description
        rviz_node
    ])
