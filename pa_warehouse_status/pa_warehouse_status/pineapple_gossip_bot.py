import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import random

class PineappleGossipBot(Node):
    def __init__(self):
        super().__init__('pineapple_gossip_bot')
        self.publisher_ = self.create_publisher(String, '/status_updates', 10)
        self.timer = self.create_timer(2.0, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        locations = ['A', 'B', 'C']
        location = locations[self.i % len(locations)]
        actions = [
            f'Box detected at Zone {location}',
            f'Navigating to Shelf',
            f'Box placed in Shelf',
        ]
        msg = String()
        msg.data = random.choice(actions)
        self.publisher_.publish(msg)
        self.get_logger().info(f'f Welcome to group 5, please sit tight and enjoy the ride!!! {msg.data}')
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    node = PineappleGossipBot()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('🛑 Pineapple Gossip Bot stopped manually.')

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
