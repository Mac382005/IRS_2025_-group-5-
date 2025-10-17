import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json

class plc_hmi_listener(Node):
    def __init__(self, node_name='plc_hmi_listener'):
        super().__init__(node_name)
        self.sub = self.create_subscription(
            String,
            '/hmi/unified_status',
            self.cb,
            10
        )

    def cb(self, msg: String):
        try:
            data = json.loads(msg.data)
            stamp = data["stamp"]
            box = data["box"]
            counts = data["counts"]

            # Extract box location key (e.g., "A", "B", "C", etc.)
            location_code = box['location'].strip().upper()

            # Convert code to readable label
            location_label = {
                'A': '📍 Zone A (Large Box Shelf)',
                'B': '📍 Zone B (Medium Box Shelf)',
                'C': '📍 Zone C (Small Box Shelf)'
            }.get(location_code, f"📍 Unknown Zone [{location_code}]")

            print("\n📥 Received unified HMI status:")
            print(f"  ⏱ Time: {stamp['sec']}.{stamp['nanosec']}")
            print(f"  📦 Box weight raw = {box['weight_raw']} kg")
            print(f"  🗂️  Box location code = {location_code}")
            print(f"  {location_label}")
            print(f"  🔢 Counts: big={counts['big']}, medium={counts['medium']}, "
                  f"small={counts['small']}, total={counts['total']}\n")

        except Exception as e:
            self.get_logger().error(f"❌ Failed to parse JSON: {e}\nRaw msg = {msg.data}")

def main():
    rclpy.init()
    node = plc_hmi_listener()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
