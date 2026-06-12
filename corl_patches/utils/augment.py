from typing import Dict, List, Optional

import gym
import numpy as np
import torch


TensorBatch = List[torch.Tensor]


def apply_dataset_augmentation(
    dataset: Dict[str, np.ndarray],
    augmentation: str,
    seed: int,
    state_noise_std: float = 0.0,
    action_noise_std: float = 0.0,
    action_space: Optional[gym.Space] = None,
) -> Dict[str, np.ndarray]:
    """Apply persistent dataset augmentations.

    state_noise is applied wherever this function is called by the training
    script.  In the modified BC/IQL/CQL scripts it is called after state
    normalization, so the configured std is in normalized-state units.
    """
    if augmentation not in {"none", "state_noise", "action_noise", "mixup"}:
        raise ValueError(f"Unknown augmentation '{augmentation}'")

    rng = np.random.default_rng(seed)
    augmented = {
        key: value.copy() if isinstance(value, np.ndarray) else value
        for key, value in dataset.items()
    }

    if augmentation == "state_noise":
        if state_noise_std <= 0:
            raise ValueError("state_noise_std must be positive for state_noise")
        for key in ("observations", "next_observations"):
            if key not in augmented:
                raise KeyError(f"Cannot apply state_noise: dataset key '{key}' missing")
            noise = rng.normal(0.0, state_noise_std, size=augmented[key].shape)
            augmented[key] = (augmented[key] + noise).astype(np.float32)

    if augmentation == "action_noise":
        if action_noise_std <= 0:
            raise ValueError("action_noise_std must be positive for action_noise")
        if "actions" not in augmented:
            raise KeyError("Cannot apply action_noise: dataset key 'actions' missing")
        noise = rng.normal(0.0, action_noise_std, size=augmented["actions"].shape)
        actions = augmented["actions"] + noise
        if action_space is not None:
            actions = np.clip(actions, action_space.low, action_space.high)
        else:
            actions = np.clip(actions, -1.0, 1.0)
        augmented["actions"] = actions.astype(np.float32)

    return augmented


def apply_batch_mixup(
    batch: TensorBatch,
    alpha: float,
) -> TensorBatch:
    """Apply mixup to a sampled batch.

    We mix observations, actions, rewards, and next observations.  For terminals
    we use the conservative OR rule: if either source transition is terminal,
    the mixed transition is marked terminal.
    """
    if alpha <= 0:
        raise ValueError("mixup_alpha must be positive for mixup")

    observations, actions, rewards, next_observations, dones = batch
    batch_size = observations.shape[0]
    permutation = torch.randperm(batch_size, device=observations.device)
    lam = torch.distributions.Beta(alpha, alpha).sample().to(observations.device)

    mixed_observations = lam * observations + (1.0 - lam) * observations[permutation]
    mixed_actions = lam * actions + (1.0 - lam) * actions[permutation]
    mixed_rewards = lam * rewards + (1.0 - lam) * rewards[permutation]
    mixed_next_observations = (
        lam * next_observations + (1.0 - lam) * next_observations[permutation]
    )
    mixed_dones = torch.maximum(dones, dones[permutation])
    return [
        mixed_observations,
        mixed_actions,
        mixed_rewards,
        mixed_next_observations,
        mixed_dones,
    ]


def maybe_apply_batch_augmentation(
    batch: TensorBatch, augmentation: str, mixup_alpha: float
) -> TensorBatch:
    if augmentation == "mixup":
        return apply_batch_mixup(batch, mixup_alpha)
    return batch
