#!/usr/bin/env python3
import math
import time
import subprocess

import rclpy
from rclpy.action import ActionClient
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose


def make_pose(x: float, y: float, yaw: float) -> PoseStamped:
    ps = PoseStamped()
    ps.header.frame_id = 'map'
    ps.pose.position.x = x
    ps.pose.position.y = y

    half = yaw * 0.5
    ps.pose.orientation.z = math.sin(half)
    ps.pose.orientation.w = math.cos(half)
    return ps


def main():
    rclpy.init()
    node = rclpy.create_node('hs_waypoint_follower_nav2pose')
    client = ActionClient(node, NavigateToPose, 'navigate_to_pose')

    def send_and_wait(pose: PoseStamped, label: str) -> bool:
        node.get_logger().info(f'Navigating to waypoint: {label}')
        client.wait_for_server()
        pose.header.stamp = node.get_clock().now().to_msg()

        goal = NavigateToPose.Goal()
        goal.pose = pose

        def feedback_cb(fb):
            try:
                dist = fb.feedback.distance_remaining
                node.get_logger().info(f'[{label}] Distance remaining: {dist:.2f} m')
            except Exception:
                pass

        send_future = client.send_goal_async(goal, feedback_callback=feedback_cb)
        rclpy.spin_until_future_complete(node, send_future)
        handle = send_future.result()

        if not handle or not handle.accepted:
            node.get_logger().error(f'Goal to {label} was rejected!')
            return False

        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(node, result_future)
        result = result_future.result()

        if result is None:
            node.get_logger().error(f'No result for {label}.')
            return False

        node.get_logger().info(f'✅ Reached {label} successfully!')
        return True

    # Define Waypoints
    pickup_wp = make_pose(2.48, -0.584, -0.0143)  # start / pick
    place_wp = make_pose(31.0, -4.3, 4.5)  # face shelf for placing

    # Continuous Mission Loop: Pickup → Evade → Place → Return
    cycle = 1
    while rclpy.ok():
        node.get_logger().info(f'🚀 Starting mission cycle #{cycle}')

        waypoints = [
            ("Pickup Point", pickup_wp),
            ("Place Position", place_wp),
            ("Return to Pickup", pickup_wp)
        ]

        for label, pose in waypoints:
            if not send_and_wait(pose, label):
                node.get_logger().error(f'❌ Failed to reach {label}, aborting mission.')
                rclpy.shutdown()
                return

            # --- ARM SEQUENCES ---
            if label == "Pickup Point":
                node.get_logger().info('🦾 Activating arm pick sequence...')
                try:
                    proc = subprocess.Popen(
                        ['ros2', 'run', 'hand_solo_arm', 'hs_pick_place'],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    node.get_logger().info('🦾 Waiting for pick sequence to finish...')
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    node.get_logger().warn('⚠️ Pick sequence timed out — killing process.')
                    proc.kill()
                except Exception as e:
                    node.get_logger().error(f' Pick sequence failed: {e}')
                time.sleep(2.0)

            elif label == "Place Position":
                node.get_logger().info('📦 Activating arm place sequence...')
                try:
                    proc = subprocess.Popen(
                        ['ros2', 'run', 'hand_solo_arm', 'hs_pick_place', '--place'],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    node.get_logger().info('📦 Waiting for place sequence to finish...')
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    node.get_logger().warn('⚠️ Place sequence timed out — killing process.')
                    proc.kill()
                except Exception as e:
                    node.get_logger().error(f' Place sequence failed: {e}')
                time.sleep(2.0)

            elif label == "Return to Pickup":
                node.get_logger().info('🕐 Arrived back at pickup point. Preparing for next cycle...')
                time.sleep(5.0)  # simulate loading

        node.get_logger().info(f'✅ Completed mission cycle #{cycle}')
        cycle += 1
    node.get_logger().info(' Mission stopped.')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
