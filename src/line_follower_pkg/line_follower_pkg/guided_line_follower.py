#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from nav_msgs.msg import Path
from cv_bridge import CvBridge
import cv2
import numpy as np
from rclpy.qos import qos_profile_sensor_data

class GuidedLineFollower(Node):
    def __init__(self):
        super().__init__('guided_line_follower')
        self.bridge = CvBridge()

        # Final command to Gazebo wheels
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel_final', 10)
        # Input from Nav2
        self.nav_sub = self.create_subscription(Twist, '/cmd_vel', self.nav_callback, 10)
        self.path_sub = self.create_subscription(Path, '/plan', self.path_callback, 10)
        self.sub_image = self.create_subscription(Image, '/camera/image_raw', self.image_callback, qos_profile_sensor_data)

        self.nav_twist = Twist()
        self.state = "IDLE" 
        self.goal_received_time = None
        self.wait_duration = 5.0 # Set back to 5s for the demo
        self.kp = 0.003  

        # --- HSV COLOR DEFINITIONS ---
        self.green_low, self.green_high = np.array([35, 100, 100]), np.array([85, 255, 255])   # RIGHT
        self.blue_low, self.blue_high = np.array([100, 150, 50]), np.array([140, 255, 255])   # LEFT
        self.red_low1, self.red_high1 = np.array([0, 70, 50]), np.array([10, 255, 255])
        self.red_low2, self.red_high2 = np.array([170, 70, 50]), np.array([180, 255, 255])

        self.get_logger().info("🚀 Multi-Logic Navigator Online! (Line + Sign Recognition)")

    def path_callback(self, msg):
        if self.state == "IDLE" and len(msg.poses) > 0:
            self.get_logger().info("🎯 Circuit Plan Detected! Waiting 5s...")
            self.goal_received_time = self.get_clock().now()
            self.state = "WAITING"

    def nav_callback(self, msg):
        self.nav_twist = msg

    def image_callback(self, msg):
        out_twist = Twist()

        if self.state == "IDLE":
            self.cmd_pub.publish(out_twist)
            return

        if self.state == "WAITING":
            elapsed = (self.get_clock().now() - self.goal_received_time).nanoseconds / 1e9
            if elapsed < self.wait_duration:
                self.cmd_pub.publish(out_twist)
                return
            self.state = "FOLLOWING"

        # --- IMAGE PROCESSING ---
        cv_img = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        h, w, _ = cv_img.shape
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)

        # 1. SIGN ZONE (TOP 40% of Image)
        # This zone ignores the red line on the floor
        sign_roi = hsv[0:int(h*0.4), :]
        mask_green = cv2.inRange(sign_roi, self.green_low, self.green_high)
        mask_blue = cv2.inRange(sign_roi, self.blue_low, self.blue_high)
        mask_stop = cv2.bitwise_or(cv2.inRange(sign_roi, self.red_low1, self.red_high1), 
                                   cv2.inRange(sign_roi, self.red_low2, self.red_high2))

        sign_bias = 0.0

        if cv2.countNonZero(mask_stop) > 1200:
            self.get_logger().warn("🛑 RED STOP SYMBOL DETECTED! Mission complete.")
            self.state = "IDLE"
            self.cmd_pub.publish(Twist())
            return
        elif cv2.countNonZero(mask_green) > 800:
            self.get_logger().info("➡️ GREEN SIGN: Bias RIGHT")
            sign_bias = -0.6 # Force turn right
        elif cv2.countNonZero(mask_blue) > 800:
            self.get_logger().info("⬅️ BLUE SIGN: Bias LEFT")
            sign_bias = 0.6  # Force turn left

        # 2. LINE ZONE (BOTTOM 60% of Image)
        line_roi = hsv[int(h*0.4):h, :]
        mask_line = cv2.bitwise_or(cv2.inRange(line_roi, self.red_low1, self.red_high1), 
                                   cv2.inRange(line_roi, self.red_low2, self.red_high2))

        M = cv2.moments(mask_line)
        if M["m00"] > 500:
            cx = int(M["m10"] / M["m00"])
            error_x = cx - (w // 2)
            out_twist.linear.x = self.nav_twist.linear.x 
            # Blended Steering: Camera Line Correction + Signboard Bias
            out_twist.angular.z = (-self.kp * error_x) + sign_bias
        else:
            # Fallback if line is temporarily obscured
            out_twist.linear.x = self.nav_twist.linear.x
            out_twist.angular.z = self.nav_twist.angular.z + sign_bias

        self.cmd_pub.publish(out_twist)

        # --- DEBUG VIEW (Optional but helpful for Hackathon) ---
        cv2.line(cv_img, (0, int(h*0.4)), (w, int(h*0.4)), (255, 255, 255), 2)
        cv2.imshow("Robot Brain", cv_img)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(GuidedLineFollower())
    rclpy.shutdown()

if __name__ == "__main__":
    main() 
