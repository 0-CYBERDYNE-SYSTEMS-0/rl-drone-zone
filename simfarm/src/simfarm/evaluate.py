"""Evaluate random, scripted, and available PPO policies on held-out seeds."""

import math
import random
from pathlib import Path

from simfarm.baselines import random_action, scripted_action
from simfarm.contract import GOAL_DX_INDEX, GOAL_DY_INDEX, is_success
from simfarm.env import RoomAEnv

EPISODES = 5
HELD_OUT_SEEDS = (1000, 1001, 1002, 1003, 1004)


def _episode(policy, seed, model=None):
    env = RoomAEnv()
    try:
        obs, _info = env.reset(seed=seed)
        rng = random.Random(seed)
        episode_return = 0.0
        episode_length = 0
        episode_success = False

        while True:
            if policy == "random":
                action = random_action(env, rng)
            elif policy == "scripted":
                action = scripted_action(obs)
            else:
                action, _state = model.predict(obs, deterministic=True)

            obs, step_reward, terminated, truncated, info = env.step(action)
            episode_return += float(step_reward)
            episode_length += 1
            episode_success = episode_success or bool(
                info.get("success", info.get("is_success", False))
            )
            if terminated or truncated:
                if not ("success" in info or "is_success" in info):
                    distance = math.hypot(
                        float(obs[GOAL_DX_INDEX]), float(obs[GOAL_DY_INDEX])
                    )
                    episode_success = episode_success or is_success(distance)
                break

        return episode_return, episode_length, episode_success
    finally:
        env.close()


def _evaluate(name, model=None):
    returns = []
    lengths = []
    successes = 0
    for seed in HELD_OUT_SEEDS[:EPISODES]:
        episode_return, episode_length, succeeded = _episode(name, seed, model)
        returns.append(episode_return)
        lengths.append(episode_length)
        successes += int(succeeded)

    mean_return = sum(returns) / len(returns)
    mean_length = sum(lengths) / len(lengths)
    print(f"{name} {mean_return:.3f} {mean_length:.1f} {successes}")


def main():
    print("EVAL_OK")
    _evaluate("random")
    _evaluate("scripted")

    model_path = Path(__file__).resolve().parents[2] / "runs" / "room_a_ppo_seed0.zip"
    if model_path.is_file():
        from stable_baselines3 import PPO

        _evaluate("ppo", PPO.load(str(model_path), device="cpu"))


if __name__ == "__main__":
    main()
