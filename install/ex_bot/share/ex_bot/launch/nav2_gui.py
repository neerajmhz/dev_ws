#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
import yaml
import rclpy
from rclpy.node import Node
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from geometry_msgs.msg import PoseStamped
import os
import sys

class Nav2GUI(Node):
    def __init__(self, yaml_file):
        super().__init__('nav2_gui')
        self.navigator = BasicNavigator()

        # Load waypoints
        try:
            with open(yaml_file, 'r') as f:
                self.waypoints_yaml = yaml.safe_load(f)
            self.waypoints = self.waypoints_yaml.get('waypoints', {})
            self.get_logger().info("Waypoints loaded successfully.")
        except FileNotFoundError:
            self.get_logger().error(f"YAML file not found at: {yaml_file}")
            self.waypoints = {}

    def goto(self, location):
        if location not in self.waypoints:
            self.get_logger().error(f"Unknown location: {location}")
            return

        wp = self.waypoints[location]
        goal = PoseStamped()
        goal.header.frame_id = 'map'
        goal.header.stamp = self.navigator.get_clock().now().to_msg()
        goal.pose.position.x = wp['x']
        goal.pose.position.y = wp['y']
        goal.pose.orientation.z = wp['z']
        goal.pose.orientation.w = wp['w']

        self.get_logger().info(f"Going to {location} ...")
        self.navigator.goToPose(goal)


def run_gui(yaml_file):
    rclpy.init()
    node = Nav2GUI(yaml_file)

    # Tkinter GUI
    root = tk.Tk()
    root.title("URC Navigation")

    tk.Label(root, text="Select Location:").pack(pady=10)
    combo = ttk.Combobox(root, values=list(node.waypoints.keys()), state="readonly")
    combo.pack(pady=5)
    if node.waypoints:
        combo.current(0)

    def on_go():
        location = combo.get()
        node.goto(location)

    go_btn = tk.Button(root, text="Go", command=on_go)
    go_btn.pack(pady=10)

    # Function to spin the ROS2 node periodically
    def ros2_spin():
        rclpy.spin_once(node, timeout_sec=0.1)
        root.after(100, ros2_spin)

    ros2_spin()
    root.mainloop()

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        yaml_file = sys.argv[1]
    else:
        yaml_file = os.path.expanduser('~/dev_ws/src/ex_bot/config/waypoints.yaml')
    run_gui(yaml_file)
