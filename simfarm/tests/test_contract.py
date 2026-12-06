import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simfarm import contract


class ContractTests(unittest.TestCase):
    def test_success_reward(self):
        self.assertEqual(contract.reward(0.2, False, 12, True), 0.99)

    def test_collision_reward_does_not_include_success_bonus(self):
        self.assertEqual(contract.reward(0.2, True, 12, True), -1.01)

    def test_time_limit_truncates(self):
        self.assertEqual(contract.done(False, False, 400), (False, True))

    def test_success_terminates(self):
        self.assertEqual(contract.done(True, False, 10), (True, False))

    def test_negative_miss_range_is_not_a_collision(self):
        self.assertFalse(contract.is_collision([-1.0, 5.0]))

    def test_near_range_hit_is_a_collision(self):
        self.assertTrue(contract.is_collision([0.1]))

    def test_zero_range_is_not_a_collision(self):
        self.assertFalse(contract.is_collision([0.0, 2.0]))

    def test_action_is_clipped(self):
        self.assertEqual(contract.clip_action([2, -3]), (0.8, -0.8))


if __name__ == "__main__":
    unittest.main()
