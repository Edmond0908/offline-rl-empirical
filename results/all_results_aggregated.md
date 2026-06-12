# All Experiment Results — Aggregated

Auto-generated from `~/offline_rl_project/logs/`.

## 1. 100% Baseline (3 tasks × 3 qualities)

All cells: mean ± std across seeds.

### halfcheetah

| Quality | BC | TD3BC | IQL | CQL |
|---|---|---|---|---|
| `medium` | — | — | 47.19 ± 0.10 | 46.19 ± 0.32 |
| `medium_replay` | — | — | 44.28 ± 0.12 | 44.81 ± 0.44 |
| `expert` | — | — | 90.67 ± 2.80 | 80.25 ± 5.66 |

### hopper

| Quality | BC | TD3BC | IQL | CQL |
|---|---|---|---|---|
| `medium` | — | — | 47.03 ± 12.33 | 59.91 ± 3.49 |
| `medium_replay` | — | — | 24.19 ± 1.36 | 88.49 ± 15.77 |
| `expert` | — | — | 71.36 ± 25.59 | 111.22 ± 2.02 |

### walker2d

| Quality | BC | TD3BC | IQL | CQL |
|---|---|---|---|---|
| `medium` | — | — | 79.97 ± 3.18 | 81.95 ± 1.95 |
| `medium_replay` | — | — | 79.29 ± 3.18 | 69.28 ± 14.71 |
| `expert` | — | — | 110.14 ± 3.13 | 109.35 ± 0.61 |

## 2. Partial Sweep (medium_replay, varying ratio & aug)

### IQL — halfcheetah — medium_replay

| Ratio | none | state_noise |
|---|---|---|
| 5% | 31.92 ± 7.49 | 26.70 ± 1.42 |
| 25% | 41.84 ± 0.73 | 37.55 ± 1.27 |
| 100% | 44.28 ± 0.12 | 44.13 ± 0.15 |

### IQL — hopper — medium_replay

| Ratio | none | state_noise |
|---|---|---|
| 5% | 34.36 ± 7.31 | 36.44 ± 7.81 |
| 25% | 29.48 ± 3.74 | 34.21 ± 3.72 |
| 100% | 24.19 ± 1.36 | 27.18 ± 1.70 |

### CQL — halfcheetah — medium_replay

| Ratio | none | state_noise |
|---|---|---|
| 5% | 36.81 ± 2.39 | 34.97 ± 3.01 |
| 25% | 41.79 ± 3.29 | 40.46 ± 5.49 |
| 100% | 44.81 ± 0.44 | 45.14 ± 0.80 |

### CQL — hopper — medium_replay

| Ratio | none | state_noise |
|---|---|---|
| 5% | 32.02 ± 27.08 | 22.85 ± 12.91 |
| 25% | 80.16 ± 15.04 | 83.24 ± 16.07 |
| 100% | 88.49 ± 15.77 | 80.73 ± 20.15 |

## 3. Run Counts

### Baseline

| Algo | n cells | total runs |
|---|---|---|
| BC | 0 | 0 |
| TD3BC | 0 | 0 |
| IQL | 9 | 27 |
| CQL | 9 | 27 |

### Partial sweep

| Algo | n cells | total runs |
|---|---|---|
| BC | 0 | 0 |
| TD3BC | 0 | 0 |
| IQL | 12 | 36 |
| CQL | 12 | 36 |
