"""Simple action policies for RoomAEnv."""

from simfarm.contract import clip_action


def random_action(env, rng):
    """Sample each component uniformly between the environment's bounds."""
    low = env.action_space.low
    high = env.action_space.high
    action = [rng.uniform(float(lo), float(hi)) for lo, hi in zip(low, high)]
    return clip_action(action)


def scripted_action(obs):
    """Steer toward the goal, slowing when a rangefinder sees a close wall."""
    goal_dx = float(obs[8])
    goal_dy = float(obs[9])
    distance = (goal_dx * goal_dx + goal_dy * goal_dy) ** 0.5
    if distance == 0.0:
        return clip_action((0.0, 0.0))

    speed = 0.3 if min(float(value) for value in obs[0:8]) < 0.4 else 0.8
    scale = speed / distance
    return clip_action((goal_dx * scale, goal_dy * scale))
