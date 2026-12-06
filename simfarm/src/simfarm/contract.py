"""Gate-1 observation, action, reward, and episode rules.

Example success-step reward (a goal distance of 0.2 m):
    >>> reward(0.2, False, 12, True)
    0.99
"""

OBSERVATION_LENGTH = 10
RANGEFINDER_COUNT = 8
GOAL_DX_INDEX = 8
GOAL_DY_INDEX = 9

ACTION_LENGTH = 2
ACTION_MIN_MPS = -0.8
ACTION_MAX_MPS = 0.8

SUCCESS_DISTANCE_M = 0.3
COLLISION_DISTANCE_M = 0.15
MAX_STEPS = 400

SUCCESS_BONUS = 1.0
STEP_PENALTY = -0.01
COLLISION_PENALTY = -1.0


def clip_action(action):
    """Return the two planar velocity components clipped to [-0.8, 0.8] m/s."""
    values = tuple(action)
    if len(values) != ACTION_LENGTH:
        raise ValueError("action must contain exactly two values: vx and vy")
    return tuple(
        max(ACTION_MIN_MPS, min(ACTION_MAX_MPS, float(value)))
        for value in values
    )


def is_success(distance):
    """Return whether planar goal distance is strictly under 0.3 m."""
    return float(distance) < SUCCESS_DISTANCE_M


def is_collision(rangefinder_distances, collided=False):
    """Return whether collision was reported or any hit is under 0.15 m.

    Non-positive ranges are misses, including MuJoCo's -1 no-hit value.
    """
    if collided:
        return True
    return any(0 < float(distance) < COLLISION_DISTANCE_M
               for distance in rangefinder_distances)


def reward(distance, collided, steps, success):
    """Return this step's reward; pass success=True only on the success step.

    A success bonus is awarded only when the goal is under 0.3 m away. A
    collision termination takes precedence over the success bonus.
    """
    del steps  # The step count is accepted for a consistent transition API.
    value = STEP_PENALTY
    if collided:
        return value + COLLISION_PENALTY
    if success and is_success(distance):
        value += SUCCESS_BONUS
    return value


def done(success, collided, steps):
    """Return (terminated, truncated) for this transition."""
    terminated = bool(success or collided)
    truncated = bool(not terminated and steps >= MAX_STEPS)
    return terminated, truncated
