#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from .image_processor import process_image
import sys

class ImageDrawController(Node):
    def __init__(self, image_path):
        super().__init__('image_draw_controller')
        self.pub = self.create_publisher(JointState, '/joint_states', 10)

        self.joint_state = JointState()
        self.joint_state.name = ['x_joint', 'y_joint']

        # Get all contours from image
        self.contours = process_image(image_path)
        self.contour_index = 0
        self.point_index = 0

        self.timer = self.create_timer(0.05, self.move)
        self.get_logger().info(f'Loaded {len(self.contours)} contours. Starting to draw...')

    def move(self):
        # All contours done
        if self.contour_index >= len(self.contours):
            self.get_logger().info('Drawing complete!')
            self.timer.cancel()
            return

        contour = self.contours[self.contour_index]

        # End of this contour — lift pen (go to 0,0)
        if self.point_index >= len(contour):
            self.publish_point(0.0, 0.0)
            self.contour_index += 1
            self.point_index = 0
            return

        x, y = contour[self.point_index]
        self.publish_point(x, y)
        self.point_index += 1

    def publish_point(self, x, y):
        self.joint_state.header.stamp = self.get_clock().now().to_msg()
        self.joint_state.position = [x, y]
        self.pub.publish(self.joint_state)
        self.get_logger().info(f'Drawing: x={x:.3f}, y={y:.3f}')

def main(args=None):
    rclpy.init(args=args)
    if len(sys.argv) < 2:
        print("Usage: ros2 run drawing_robot_controller image_draw_controller <image_path>")
        return
    node = ImageDrawController(sys.argv[1])
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
