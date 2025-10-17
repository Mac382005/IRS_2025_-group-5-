#!/usr/bin/env python3
import time
from typing import List
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import MotionPlanRequest, Constraints, JointConstraint

class HSWaypointRunner(Node):
    JOINT_NAMES: List[str] = ['joint_1','joint_2','joint_3','joint_4','joint_5','joint_6']
    PLANNING_GROUP: str = 'tmr_arm'
    ACTION_NAME: str = '/move_action'

    def __init__(self):
        super().__init__('hs_waypoint_runner')
        self.client = ActionClient(self, MoveGroup, self.ACTION_NAME)
        self.get_logger().info('Waiting for MoveGroup action server...')
        self.client.wait_for_server()
        self.get_logger().info('MoveGroup action server ready.')

    def _goal_from_joints(self, joints: List[float]) -> MoveGroup.Goal:
        goal = MoveGroup.Goal()
        req = MotionPlanRequest()
        req.group_name = self.PLANNING_GROUP
        req.num_planning_attempts = 10
        req.allowed_planning_time = 5.0
        req.max_velocity_scaling_factor = 0.5
        req.max_acceleration_scaling_factor = 0.5

        cs = Constraints()
        for name, val in zip(self.JOINT_NAMES, joints):
            jc = JointConstraint()
            jc.joint_name = name
            jc.position = val
            jc.tolerance_above = 0.01
            jc.tolerance_below = 0.01
            jc.weight = 1.0
            cs.joint_constraints.append(jc)

        req.goal_constraints.append(cs)
        goal.request = req
        goal.planning_options.plan_only = False
        return goal

    def _send_and_wait(self, joints: List[float]) -> bool:
        goal = self._goal_from_joints(joints)
        send_fut = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_fut)
        handle = send_fut.result()
        if not handle or not handle.accepted:
            self.get_logger().error('Goal rejected.')
            return False
        res_fut = handle.get_result_async()
        rclpy.spin_until_future_complete(self, res_fut)
        res = res_fut.result()
        return bool(res and res.status == 4)

    def run(self, mode: str = "pick"):
        # Common home position
        home = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        if mode == "pick":
            self.get_logger().info(' Starting multi-pick (A→B→C) sequence...')

            # 1. Home
            if not self._send_and_wait(home): return
            time.sleep(0.3)

            # 2. Pick from Position A (Large)
            pick_A = [-0.0872665, 0.523599, 1.0472, 0.0, 1.39626, 0.0]
            if not self._send_and_wait(pick_A): return

            # Back home
            if not self._send_and_wait(home): return
            time.sleep(0.3)

            # 3. Pick from Position B (Medium)
            pick_B = [0.645772, 0.523599, 1.13446, 0.0, 1.39626, 0.0]
            if not self._send_and_wait(pick_B): return

            if not self._send_and_wait(home): return
            time.sleep(0.3)

            # 4. Pick from Position C (Small)
            pick_C = [0.98, 0.698132, 1.16937, 0.0, 1.39626, 0.0]
            if not self._send_and_wait(pick_C): return

            # 5. Retract to carry/home
            if not self._send_and_wait(home): return
            time.sleep(0.3)

            self.get_logger().info(' Multi-pick (A→B→C) sequence complete.')

        elif mode == "place":
            self.get_logger().info(' Starting place sequence...')

            # 1. Move to shelf (place) pose
            place_pose = [0.0, 0.785, 1.06, 0.0, 0.0, 0.0]
            if not self._send_and_wait(place_pose): return
            time.sleep(0.5)

            # 4. Return to home
            if not self._send_and_wait(home): return
            time.sleep(0.5)

            self.get_logger().info(' Place sequence complete.')

        else:
            self.get_logger().warn(f'Unknown mode: {mode}')


def main(args=None):
    import sys
    rclpy.init(args=args)
    node = HSWaypointRunner()
    try:
        mode = "place" if "--place" in sys.argv else "pick"
        node.run(mode)
    except KeyboardInterrupt:
        node.get_logger().info('Interrupted by user.')
    finally:
        node.destroy_node()
        rclpy.shutdown()

