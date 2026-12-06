import json
import math
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

SIMFARM_ROOT = Path(__file__).resolve().parents[1]
SCENE_PATH = SIMFARM_ROOT / "worlds" / "room_a" / "scene.json"
WORLD_PATH = SIMFARM_ROOT / "worlds" / "room_a" / "world.xml"


def segment_intersects_aabb_2d(start, goal, minimum, maximum):
    """Return whether a closed 2D segment intersects a closed AABB."""
    t_enter = 0.0
    t_exit = 1.0

    for axis in range(2):
        origin = start[axis]
        delta = goal[axis] - origin
        lower = minimum[axis]
        upper = maximum[axis]

        if math.isclose(delta, 0.0, abs_tol=1e-15):
            if origin < lower or origin > upper:
                return False
            continue

        t1 = (lower - origin) / delta
        t2 = (upper - origin) / delta
        axis_enter, axis_exit = sorted((t1, t2))
        t_enter = max(t_enter, axis_enter)
        t_exit = min(t_exit, axis_exit)
        if t_enter > t_exit:
            return False

    return True


class WorldStaticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with SCENE_PATH.open(encoding="utf-8") as scene_file:
            cls.scene = json.load(scene_file)
        cls.world = ET.parse(WORLD_PATH).getroot()

    def test_scene_coordinates_and_task_points(self):
        self.assertEqual(self.scene["units"], "meters")
        self.assertEqual(self.scene["up"], "z")
        self.assertEqual(self.scene["doorway_width_m"], 0.9)
        self.assertEqual(self.scene["start"], [0.5, 0.5, 0.2])
        self.assertEqual(self.scene["goal"], [5.0, 3.0, 0.2])

    def test_world_sensor_actuator_and_timestep_contract(self):
        sensor_names = {
            sensor.attrib["name"]
            for sensor in self.world.findall("./sensor/rangefinder")
        }
        self.assertTrue({f"rf{i}" for i in range(8)}.issubset(sensor_names))

        velocity_actuators = self.world.findall("./actuator/velocity")
        self.assertEqual(len(velocity_actuators), 2)
        for actuator in velocity_actuators:
            with self.subTest(actuator=actuator.attrib.get("name")):
                self.assertEqual(
                    [float(value) for value in actuator.attrib["ctrlrange"].split()],
                    [-0.8, 0.8],
                )

        self.assertEqual(float(self.world.find("./option").attrib["timestep"]), 0.01)

    def test_start_to_goal_segment_intersects_obstacle_aabb(self):
        obstacle = self.scene["obstacle"]
        minimum_xyz = obstacle["aabb_m"]["min_xyz_m"]
        maximum_xyz = obstacle["aabb_m"]["max_xyz_m"]
        start_xy = self.scene["start"][:2]
        goal_xy = self.scene["goal"][:2]

        self.assertTrue(
            segment_intersects_aabb_2d(
                start_xy,
                goal_xy,
                minimum_xyz[:2],
                maximum_xyz[:2],
            )
        )

    def test_agent_is_a_0_2_m_wide_box_narrower_than_doorway(self):
        agent_geom = self.world.find(".//geom[@name='agent_geom']")
        self.assertIsNotNone(agent_geom)
        self.assertEqual(agent_geom.attrib["type"], "box")
        half_sizes = [float(value) for value in agent_geom.attrib["size"].split()]
        self.assertEqual(len(half_sizes), 3)
        self.assertAlmostEqual(2.0 * half_sizes[0], 0.2)
        self.assertAlmostEqual(2.0 * half_sizes[1], 0.2)
        self.assertLess(0.2, self.scene["doorway_width_m"])

    def test_agent_y_limit_keeps_center_before_doorway(self):
        agent_body = self.world.find(".//body[@name='agent']")
        self.assertIsNotNone(agent_body)
        agent_y = agent_body.find("./joint[@name='agent_y']")
        self.assertIsNotNone(agent_y)
        joint_min, joint_max = [float(value) for value in agent_y.attrib["range"].split()]
        self.assertAlmostEqual(joint_min, -0.4)
        self.assertAlmostEqual(joint_max, 3.4)

        initial_y = float(agent_body.attrib["pos"].split()[1])
        maximum_center_y = initial_y + joint_max
        self.assertAlmostEqual(maximum_center_y, 3.9)
        self.assertLess(maximum_center_y, 4.0)


if __name__ == "__main__":
    unittest.main()
