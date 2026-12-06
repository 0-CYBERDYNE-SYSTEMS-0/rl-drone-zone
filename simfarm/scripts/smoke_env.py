import numpy as np

from simfarm.env import RoomAEnv


def main():
    env = RoomAEnv()
    try:
        first_observation, _ = env.reset(seed=0)
        first_observation = first_observation.copy()
        second_observation, _ = env.reset(seed=0)
        same_seed = bool(np.array_equal(first_observation, second_observation))

        initial_x = float(env.data.xpos[env.agent_body_id, 0])
        observation, _, _, _, _ = env.step(np.asarray([0.8, 0.0], dtype=np.float32))
        moved = bool(float(env.data.xpos[env.agent_body_id, 0]) > initial_x)

        if not same_seed or not moved or observation.shape != (10,) or np.any(observation[:8] < 0):
            raise RuntimeError("room_a smoke checks failed")
        print(f"SMOKE_OK same_seed={same_seed} moved={moved} obs_len={len(observation)}")
    finally:
        env.close()


if __name__ == "__main__":
    main()
