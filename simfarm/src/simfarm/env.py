"""Gymnasium environment for the procedural room_a world."""

from pathlib import Path

import gymnasium as gym
import mujoco
import numpy as np
from gymnasium import spaces

from . import contract


WORLD_PATH = Path(__file__).resolve().parents[2] / "worlds" / "room_a" / "world.xml"


class RoomAEnv(gym.Env):
    """Planar velocity-controlled agent navigating room_a."""

    metadata = {"render_modes": []}

    def __init__(self):
        super().__init__()
        self.model = mujoco.MjModel.from_xml_path(str(WORLD_PATH))
        self.data = mujoco.MjData(self.model)

        self.agent_body_id = mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_BODY, "agent"
        )
        self.agent_geom_id = mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_GEOM, "agent_geom"
        )
        self.goal_site_id = mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_SITE, "goal"
        )
        self.range_sensor_addresses = [
            int(
                self.model.sensor_adr[
                    mujoco.mj_name2id(
                        self.model, mujoco.mjtObj.mjOBJ_SENSOR, f"rf{i}"
                    )
                ]
            )
            for i in range(contract.RANGEFINDER_COUNT)
        ]

        self.observation_space = spaces.Box(
            low=np.asarray([0.0] * 8 + [-6.0, -4.0], dtype=np.float32),
            high=np.asarray([5.0] * 8 + [6.0, 4.0], dtype=np.float32),
            dtype=np.float32,
        )
        self.action_space = spaces.Box(
            low=np.full(contract.ACTION_LENGTH, contract.ACTION_MIN_MPS, dtype=np.float32),
            high=np.full(contract.ACTION_LENGTH, contract.ACTION_MAX_MPS, dtype=np.float32),
            dtype=np.float32,
        )
        self.steps = 0

    def _observation(self):
        ranges = np.asarray(
            [self.data.sensordata[address] for address in self.range_sensor_addresses],
            dtype=np.float32,
        )
        ranges[ranges <= 0.0] = 5.0

        agent_xy = self.data.xpos[self.agent_body_id, :2]
        goal_xy = self.data.site_xpos[self.goal_site_id, :2]
        goal_delta = (goal_xy - agent_xy).astype(np.float32)
        return np.concatenate((ranges, goal_delta)).astype(np.float32, copy=False)

    def _has_agent_contact(self):
        return any(
            self.data.contact[index].geom1 == self.agent_geom_id
            or self.data.contact[index].geom2 == self.agent_geom_id
            for index in range(self.data.ncon)
        )

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        mujoco.mj_resetData(self.model, self.data)
        mujoco.mj_forward(self.model, self.data)
        self.steps = 0
        return self._observation(), {}

    def step(self, action):
        clipped_action = contract.clip_action(action)
        self.data.ctrl[:] = np.asarray(clipped_action, dtype=np.float64)
        for _ in range(10):
            mujoco.mj_step(self.model, self.data)

        self.steps += 1
        observation = self._observation()
        agent_xy = self.data.xpos[self.agent_body_id, :2]
        goal_xy = self.data.site_xpos[self.goal_site_id, :2]
        distance = float(np.linalg.norm(goal_xy - agent_xy))
        success = contract.is_success(distance)
        ranges = observation[: contract.RANGEFINDER_COUNT]
        collided = contract.is_collision(ranges, self._has_agent_contact())
        reward = contract.reward(distance, collided, self.steps, success)
        terminated, truncated = contract.done(success, collided, self.steps)
        info = {
            "distance": distance,
            "success": success,
            "collision": collided,
        }
        return observation, reward, terminated, truncated, info

    def close(self):
        pass
