# Offline RL Empirical Study

Supplementary code for the NeurIPS 2026 paper *"Dataset Quality, Size, and Augmentation in Offline Reinforcement Learning: An Empirical Study"*.

We systematically compare four offline reinforcement learning methods—Behavior Cloning (BC), TD3+BC, IQL, and CQL—on the D4RL MuJoCo locomotion benchmark, varying three axes of the data distribution: dataset quality, dataset size (5%, 25%, 100%), and state-level data augmentation.

## Authors

- **Edmond Huang** (National Taiwan University)
- **Mark Wang** (National Taiwan University)

## Repository structure
offline-rl-empirical/

├── corl_patches/          # Patched CORL algorithm files

│   ├── td3_bc.py          # TD3+BC with subsample + augment hooks

│   ├── iql.py             # IQL with subsample + augment hooks

│   ├── cql.py             # CQL with subsample + augment hooks

│   └── utils/

│       ├── subsample.py   # Trajectory-level dataset subsampling

│       └── augment.py     # Gaussian state-noise augmentation

├── configs/               # YAML hyperparameter configs (9 per algorithm)

│   ├── bc/

│   ├── td3_bc/

│   ├── iql/

│   └── cql/

├── scripts/               # Launch and analysis scripts

│   ├── launch_{bc,td3bc,iql,cql}.sh         # 100% baseline (27 runs each)

│   ├── launch_{iql,cql}partial.sh          # Partial sweep (36 runs each)

│   ├── aggregate_all_results.py             # Aggregate log files into CSV/MD

│   └── check{progress,partial_progress}.sh # Progress monitoring

└── results/               # Aggregated results

├── all_results_aggregated.md

├── results_baseline.csv

└── results_partial.csv

## Setup

### 1. Clone CORL and apply patches

```bash
git clone https://github.com/tinkoff-ai/CORL.git
cd CORL

# Copy patched files
cp /path/to/this/repo/corl_patches/td3_bc.py algorithms/offline/
cp /path/to/this/repo/corl_patches/iql.py algorithms/offline/
cp /path/to/this/repo/corl_patches/cql.py algorithms/offline/
cp -r /path/to/this/repo/corl_patches/utils algorithms/offline/
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
pip install git+https://github.com/Farama-Foundation/D4RL.git
```

### 3. Set up MuJoCo

Follow the [mujoco-py installation guide](https://github.com/openai/mujoco-py). On Ubuntu:
```bash
export MUJOCO_PY_MUJOCO_PATH=$HOME/.mujoco/mujoco210
```

## Reproducing experiments

### 100% baseline (4 methods × 3 tasks × 3 qualities × 3 seeds = 108 runs, ~24 GPU-hours)

```bash
bash scripts/launch_bc.sh
bash scripts/launch_td3bc.sh
bash scripts/launch_iql.sh
bash scripts/launch_cql.sh
```

### Partial sweep (IQL, CQL × 2 tasks × medium_replay × 3 ratios × 2 augs × 3 seeds = 72 runs, ~18 GPU-hours)

```bash
bash scripts/launch_iql_partial.sh
bash scripts/launch_cql_partial.sh
```

### Aggregate and analyze results

```bash
python scripts/aggregate_all_results.py
```

This generates `results_baseline.csv`, `results_partial.csv`, and `all_results_aggregated.md` from the log files.

## Compute

Experiments were run on a single NVIDIA RTX 5070 Ti GPU (16 GB) with PyTorch nightly (CUDA 12.8) under WSL2. Total compute for the full sweep: approximately 60 GPU-hours.

| Method | Time per run | Cells | Runs |
|--------|--------------|-------|------|
| BC     | ~10 min      | 9     | 27   |
| TD3+BC | ~10 min      | 9     | 27   |
| IQL    | ~12 min      | 9 + 12 | 63   |
| CQL    | ~25–45 min   | 9 + 12 | 63   |

## Citation

```bibtex
@inproceedings{anonymous2026offline,
  title={Dataset Quality, Size, and Augmentation in Offline Reinforcement Learning: An Empirical Study},
  author={Anonymous},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS)},
  year={2026}
}
```

## Acknowledgments

We build on the [CORL library](https://github.com/tinkoff-ai/CORL) by Tarasov et al. and the [D4RL benchmark](https://github.com/Farama-Foundation/D4RL) by Fu et al.

## License

This work is released under the Apache License 2.0, matching the licenses of the CORL and D4RL projects it builds upon.
