#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionServer
from cv_bridge import CvBridge
import cv2
from rclpy.qos import qos_profile_sensor_data

class RedLineFollowerNav(Node):
    def __init__(self):
        super().__init__('red_line_follower_nav')
        self.bridge = CvBridge()
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel_tracker', 10)

        # Subscribe to camera
        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, qos_profile_sensor_data)

        # Nav2 action server
        self.nav_server = ActionServer(self, NavigateToPose, 'navigate_to_pose', self.execute_callback)
        self.goal_received = False

        self.kp = 0.003
        self.get_logger().info("Red Line Follower (Nav2 integrated) Ready!")

    def execute_callback(self, goal_handle):
        self.get_logger().info("Nav2 Goal received, starting red line following!")
        self.goal_received = True
        # For now, just accept the goal and start following
        goal_handle.succeed()
        result = NavigateToPose.Result()
        return result

    def image_callback(self, msg):
        if not self.goal_received:
            # Wait for a goal before moving
            return

        # Convert ROS image to OpenCV
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        # Red color thresholds
        lower_red1 = (0, 70, 50)
        upper_red1 = (10, 255, 255)
        lower_red2 = (170, 70, 50)
        upper_red2 = (180, 255, 255)

        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2

        M = cv2.moments(mask)
        twist = Twist()
        if M["m00"] > 0:
            cx = int(M["m10"] / M["m00"])
            error_x = cx - cv_image.shape[1] // 2
            twist.linear.x = 0.15  # constant speed
            twist.angular.z = -self.kp * error_x
        else:
            # Stop if red line is lost
            twist.linear.x = 0.0
            twist.angular.z = 0.0

        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = RedLineFollowerNav()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()