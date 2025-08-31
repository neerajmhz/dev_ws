from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Declare a launch argument to enable or disable simulation time.
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    # Get the path to the joystick configuration file.
    joy_params = os.path.join(get_package_share_directory('ex_bot'),'config','joystick.yaml')

    # Define the 'joy_node' to read inputs from the joystick.
    joy_node = Node(
            package='joy',
            executable='joy_node',
            parameters=[joy_params, {'use_sim_time': use_sim_time}],
         )

    # Define the 'teleop_node' to convert joystick inputs into 'Twist' messages.
    # The key change is remapping '/cmd_vel' output to the topic your custom node expects.
    teleop_node = Node(
            package='teleop_twist_joy',
            executable='teleop_node',
            name='teleop_node',
            parameters=[joy_params, {'use_sim_time': use_sim_time}],
            # We remap the teleop_node's output to the '/cmd_vel' topic.
            # Your custom Python node should be subscribed to this topic.
            remappings=[('/cmd_vel','/cmd_vel')]
         )

    # The twist_stamper node is not needed for basic teleop but is included
    # for reference. It adds a timestamp to Twist messages. Uncomment this
    # block if you need a stamped Twist message for other nodes (like a controller).
    # twist_stamper = Node(
    #         package='twist_stamper',
    #         executable='twist_stamper',
    #         parameters=[{'use_sim_time': use_sim_time}],
    #         remappings=[('/cmd_vel_in','/diff_cont/cmd_vel_unstamped'),
    #                     ('/cmd_vel_out','/diff_cont/cmd_vel')]
    #      )


    return LaunchDescription([
        # Declare the 'use_sim_time' launch argument.
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use sim time if true'),
        
        # Add the joy_node to the launch description.
        joy_node,
        
        # Add the teleop_node to the launch description.
        teleop_node,
        
        # Add twist_stamper if needed (uncomment to use)
        # twist_stamper       
    ])
