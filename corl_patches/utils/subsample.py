from typing import Dict, List, Tuple

import numpy as np


REQUIRED_D4RL_KEYS = (
    "observations",
    "actions",
    "rewards",
    "next_observations",
    "terminals",
)


def validate_d4rl_dataset(dataset: Dict[str, np.ndarray]) -> int:
    """Validate required D4RL keys and aligned first dimensions."""
    missing = [key for key in REQUIRED_D4RL_KEYS if key not in dataset]
    if missing:
        raise KeyError(
            "D4RL dataset is missing required keys: "
            f"{missing}. Available keys: {sorted(dataset.keys())}"
        )

    n_transitions = int(dataset["observations"].shape[0])
    bad_shapes = {
        key: value.shape[0]
        for key, value in dataset.items()
        if isinstance(value, np.ndarray) and value.shape[0] != n_transitions
    }
    if bad_shapes:
        raise ValueError(
            "D4RL dataset keys have inconsistent lengths. "
            f"Expected {n_transitions}, got {bad_shapes}"
        )
    return n_transitions


def _trajectory_slices(dataset: Dict[str, np.ndarray]) -> List[Tuple[int, int]]:
    """Reconstruct trajectory slices from terminals or timeouts."""
    n_transitions = validate_d4rl_dataset(dataset)
    terminals = dataset["terminals"].astype(bool)
    timeouts = dataset.get("timeouts", np.zeros(n_transitions, dtype=bool)).astype(bool)

    trajectories = []
    start = 0
    for i, done in enumerate(np.logical_or(terminals, timeouts)):
        if done:
            trajectories.append((start, i + 1))
            start = i + 1
    if start < n_transitions:
        trajectories.append((start, n_transitions))

    if len(trajectories) <= 1 and n_transitions > 1000:
        trajectories = [
            (i, min(i + 1000, n_transitions))
            for i in range(0, n_transitions, 1000)
        ]

    if not trajectories:
        raise ValueError("Could not reconstruct any trajectories from the D4RL dataset")
    return trajectories


def subsample_dataset_by_trajectory(
    dataset: Dict[str, np.ndarray], ratio: float, seed: int
) -> Dict[str, np.ndarray]:
    """Return a trajectory-level random subset of a D4RL dataset."""
    if not 0.0 < ratio <= 1.0:
        raise ValueError(f"data_ratio must be in (0, 1], got {ratio}")

    n_transitions = validate_d4rl_dataset(dataset)
    if ratio == 1.0:
        return {
            key: value.copy() if isinstance(value, np.ndarray) else value
            for key, value in dataset.items()
        }

    trajectories = _trajectory_slices(dataset)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(trajectories))
    target = max(1, int(np.ceil(ratio * n_transitions)))

    selected_indices = []
    selected_count = 0
    for traj_idx in order:
        start, end = trajectories[int(traj_idx)]
        selected_indices.append(np.arange(start, end))
        selected_count += end - start
        if selected_count >= target:
            break

    indices = np.concatenate(selected_indices)
    indices.sort()
    subset = {}
    for key, value in dataset.items():
        if isinstance(value, np.ndarray) and value.shape[0] == n_transitions:
            subset[key] = value[indices].copy()
        else:
            subset[key] = value
    validate_d4rl_dataset(subset)
    print(
        "Subsampled dataset by trajectories: "
        f"ratio={ratio}, trajectories={len(selected_indices)}/{len(trajectories)}, "
        f"transitions={len(indices)}/{n_transitions}"
    )
    return subset
