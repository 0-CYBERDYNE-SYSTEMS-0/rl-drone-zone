"""Train a small CPU PPO policy for RoomAEnv."""

from pathlib import Path

from stable_baselines3 import PPO

from simfarm.env import RoomAEnv


def main():
    env = RoomAEnv()
    try:
        model = PPO(
            "MlpPolicy",
            env,
            device="cpu",
            seed=0,
            verbose=1,
            n_steps=256,
            batch_size=64,
            n_epochs=10,
        )
        model.learn(total_timesteps=8192)
        runs_dir = Path(__file__).resolve().parents[2] / "runs"
        runs_dir.mkdir(parents=True, exist_ok=True)
        model.save(str(runs_dir / "room_a_ppo_seed0"))
    finally:
        env.close()


if __name__ == "__main__":
    main()
