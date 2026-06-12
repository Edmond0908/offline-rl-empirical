"""
Aggregate all experiment results from log files into structured data.

Scans:
  - logs/{algo}_{task}_{quality}_seed{N}.log              (baseline)
  - logs/{algo}_{task}_{quality}_r{XXX}_{aug}_seed{N}.log (partial)

Outputs:
  - results_baseline.csv  (4 algos × 3 tasks × 3 qualities × N seeds)
  - results_partial.csv   (algos × tasks × medium_replay × ratios × augs × seeds)
  - all_results_aggregated.md  (paper-ready tables)
"""

import re
from pathlib import Path
from collections import defaultdict
import csv
import statistics

LOG_DIR = Path.home() / "offline_rl_project" / "logs"
OUT_DIR = Path.home() / "offline_rl_project" / "reports"

# Patterns
BASELINE_RE = re.compile(r"^(bc|td3bc|iql|cql)_([a-z2]+)_([a-z_]+?)_seed(\d+)\.log$")
PARTIAL_RE = re.compile(r"^(bc|td3bc|iql|cql)_([a-z2]+)_([a-z_]+?)_r(\d+)_(none|state_noise|action_noise|mixup)_seed(\d+)\.log$")
SCORE_RE = re.compile(r"D4RL score:\s*([\d.]+)")

# Valid qualities (to disambiguate from "medium_replay" containing "medium")
VALID_QUALITIES = {"medium", "medium_replay", "expert"}


def extract_final_score(log_path):
    """Return last D4RL score in the log, or None if failed/missing."""
    try:
        text = log_path.read_text()
    except Exception:
        return None
    if "Traceback" in text:
        return None
    matches = SCORE_RE.findall(text)
    if not matches:
        return None
    return float(matches[-1])


def aggregate_logs():
    baseline = defaultdict(list)   # (algo, task, quality) -> [(seed, score)]
    partial = defaultdict(list)    # (algo, task, quality, ratio, aug) -> [(seed, score)]

    for log_file in sorted(LOG_DIR.glob("*.log")):
        name = log_file.name

        # Try partial pattern first (more specific)
        m = PARTIAL_RE.match(name)
        if m:
            algo, task, quality, ratio_str, aug, seed = m.groups()
            if quality not in VALID_QUALITIES:
                continue
            ratio = int(ratio_str) / 100.0
            score = extract_final_score(log_file)
            if score is not None:
                partial[(algo, task, quality, ratio, aug)].append((int(seed), score))
            continue

        # Baseline pattern
        m = BASELINE_RE.match(name)
        if m:
            algo, task, quality, seed = m.groups()
            if quality not in VALID_QUALITIES:
                continue
            score = extract_final_score(log_file)
            if score is not None:
                baseline[(algo, task, quality)].append((int(seed), score))

    return baseline, partial


def write_baseline_csv(baseline, out_path):
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algo", "task", "quality", "n_seeds", "mean", "std", "scores"])
        for (algo, task, quality), runs in sorted(baseline.items()):
            scores = [s for _, s in sorted(runs)]
            if len(scores) < 2:
                std = 0.0
            else:
                std = statistics.stdev(scores)
            mean = statistics.mean(scores)
            w.writerow([algo, task, quality, len(scores),
                        f"{mean:.2f}", f"{std:.2f}",
                        ";".join(f"{s:.3f}" for s in scores)])


def write_partial_csv(partial, out_path):
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algo", "task", "quality", "ratio", "aug", "n_seeds", "mean", "std", "scores"])
        for (algo, task, quality, ratio, aug), runs in sorted(partial.items()):
            scores = [s for _, s in sorted(runs)]
            if len(scores) < 2:
                std = 0.0
            else:
                std = statistics.stdev(scores)
            mean = statistics.mean(scores)
            w.writerow([algo, task, quality, f"{ratio:.2f}", aug, len(scores),
                        f"{mean:.2f}", f"{std:.2f}",
                        ";".join(f"{s:.3f}" for s in scores)])


def fmt_cell(runs):
    """Format a list of (seed, score) into 'mean ± std' or '—' if empty."""
    if not runs:
        return "—"
    scores = [s for _, s in sorted(runs)]
    mean = statistics.mean(scores)
    if len(scores) < 2:
        return f"{mean:.2f} (n=1)"
    std = statistics.stdev(scores)
    return f"{mean:.2f} ± {std:.2f}"


def write_markdown_summary(baseline, partial, out_path):
    lines = []
    lines.append("# All Experiment Results — Aggregated")
    lines.append("")
    lines.append(f"Auto-generated from `~/offline_rl_project/logs/`.")
    lines.append("")

    # ─── Baseline ─────────────────────────────────────
    lines.append("## 1. 100% Baseline (3 tasks × 3 qualities)")
    lines.append("")
    lines.append("All cells: mean ± std across seeds.")
    lines.append("")

    tasks = ["halfcheetah", "hopper", "walker2d"]
    qualities = ["medium", "medium_replay", "expert"]
    algos = ["bc", "td3bc", "iql", "cql"]

    for task in tasks:
        lines.append(f"### {task}")
        lines.append("")
        lines.append("| Quality | " + " | ".join(a.upper() for a in algos) + " |")
        lines.append("|---" * (len(algos) + 1) + "|")
        for quality in qualities:
            row = [f"`{quality}`"]
            for algo in algos:
                cell = fmt_cell(baseline.get((algo, task, quality), []))
                row.append(cell)
            lines.append("| " + " | ".join(row) + " |")
        lines.append("")

    # ─── Partial sweep ────────────────────────────────
    lines.append("## 2. Partial Sweep (medium_replay, varying ratio & aug)")
    lines.append("")
    
    ratios = [0.05, 0.25, 1.00]
    augs = ["none", "state_noise"]

    # Collect (algo, task) pairs that have partial data
    partial_keys = set((algo, task) for (algo, task, q, r, a) in partial.keys())

    for algo in algos:
        for task in tasks:
            if (algo, task) not in partial_keys:
                continue
            lines.append(f"### {algo.upper()} — {task} — medium_replay")
            lines.append("")
            lines.append("| Ratio | none | state_noise |")
            lines.append("|---|---|---|")
            for ratio in ratios:
                cells = [f"{int(ratio*100)}%"]
                for aug in augs:
                    cell = fmt_cell(partial.get((algo, task, "medium_replay", ratio, aug), []))
                    cells.append(cell)
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("")

    # ─── Run counts ───────────────────────────────────
    lines.append("## 3. Run Counts")
    lines.append("")
    lines.append("### Baseline")
    lines.append("")
    lines.append("| Algo | n cells | total runs |")
    lines.append("|---|---|---|")
    for algo in algos:
        cells = [k for k in baseline if k[0] == algo]
        total_runs = sum(len(baseline[k]) for k in cells)
        lines.append(f"| {algo.upper()} | {len(cells)} | {total_runs} |")
    lines.append("")
    
    lines.append("### Partial sweep")
    lines.append("")
    lines.append("| Algo | n cells | total runs |")
    lines.append("|---|---|---|")
    for algo in algos:
        cells = [k for k in partial if k[0] == algo]
        total_runs = sum(len(partial[k]) for k in cells)
        lines.append(f"| {algo.upper()} | {len(cells)} | {total_runs} |")
    lines.append("")

    out_path.write_text("\n".join(lines))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Scanning {LOG_DIR}...")
    baseline, partial = aggregate_logs()
    
    print(f"Found {len(baseline)} baseline cells, {sum(len(v) for v in baseline.values())} runs")
    print(f"Found {len(partial)} partial cells, {sum(len(v) for v in partial.values())} runs")
    
    baseline_csv = OUT_DIR / "results_baseline.csv"
    partial_csv = OUT_DIR / "results_partial.csv"
    md_path = OUT_DIR / "all_results_aggregated.md"
    
    write_baseline_csv(baseline, baseline_csv)
    write_partial_csv(partial, partial_csv)
    write_markdown_summary(baseline, partial, md_path)
    
    print(f"\nOutputs:")
    print(f"  {baseline_csv}")
    print(f"  {partial_csv}")
    print(f"  {md_path}")


if __name__ == "__main__":
    main()
