#!/usr/bin/env python3
"""
ROBOT_INFO2_NODE (ROS2)
Listener node. Subscribes to /keyboard_control (std_msgs/String), the topic
where the ROS1 control_node publishes the movement commands. The messages
reach ROS2 through ros1_bridge (dynamic_bridge).

Run:
    ros2 run robot_info2 robot_info2_node
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class RobotInfo2Node(Node):

    def __init__(self):
        super().__init__('robot_info2_node')
        self.command_count = 0
        self.subscription = self.create_subscription(
            String, '/keyboard_control', self.keyboard_callback, 10)
        self.get_logger().info(
            'robot_info2_node started. Listening to /keyboard_control (bridged from ROS1)...')

    def keyboard_callback(self, msg):
        self.command_count += 1
        self.get_logger().info(
            'Command #%d received from ROS1: %s' % (self.command_count, msg.data))


def main(args=None):
    rclpy.init(args=args)
    node = RobotInfo2Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.get_logger().info('robot_info2_node stopped after %d commands.' % node.command_count)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
