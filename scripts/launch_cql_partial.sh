#!/bin/bash
set -u

CORL_DIR="$HOME/CORL"
PROJ_DIR="$HOME/offline_rl_project"
LOG_DIR="${PROJ_DIR}/logs"
CFG_DIR="${PROJ_DIR}/configs/cql_partial"

mkdir -p "$CFG_DIR"

QUALITY="medium_replay"
TASKS=("halfcheetah" "hopper")
RATIOS=("0.05" "0.25" "1.0")
AUGS=("none" "state_noise")
SEEDS=(0 1 2)
STATE_NOISE_STD=0.01

cd $CORL_DIR
START=$(date +%s)
TOTAL=36
CURR=0

for task in "${TASKS[@]}"; do
  for ratio in "${RATIOS[@]}"; do
    for aug in "${AUGS[@]}"; do
      base_cfg="${PROJ_DIR}/configs/cql/${task}_${QUALITY}.yaml"
      case $ratio in
        "0.05") MT=100000; EF=10000 ;;
        "0.25") MT=200000; EF=10000 ;;
        "1.0")  MT=200000; EF=10000 ;;
      esac
      if [ "$aug" = "state_noise" ]; then
        SNS=$STATE_NOISE_STD
      else
        SNS=0.0
      fi
      
      ratio_str=$(python3 -c "print(f'{int(float($ratio) * 100):03d}')")
      run_cfg="${CFG_DIR}/${task}_${QUALITY}_r${ratio_str}_${aug}.yaml"
      
      python3 << PYEOF
import yaml
with open("$base_cfg") as f:
    cfg = yaml.safe_load(f)
cfg["data_ratio"] = float($ratio)
cfg["augmentation"] = "$aug"
cfg["state_noise_std"] = float($SNS)
cfg["max_timesteps"] = int($MT)
cfg["eval_freq"] = int($EF)
cfg["group"] = "cql-partial-${task}-${QUALITY}-r${ratio_str}-${aug}"
with open("$run_cfg", "w") as f:
    yaml.dump(cfg, f)
PYEOF
      
      for seed in "${SEEDS[@]}"; do
        CURR=$((CURR + 1))
        run_name="cql_${task}_${QUALITY}_r${ratio_str}_${aug}_seed${seed}"
        log_file="${LOG_DIR}/${run_name}.log"
        
        echo "[$(date +%H:%M:%S)] Run $CURR/$TOTAL: $run_name"
        python algorithms/offline/cql.py --config_path "$run_cfg" --seed "$seed" > "$log_file" 2>&1
        
        if [ $? -eq 0 ]; then
          score=$(grep "D4RL score" "$log_file" | tail -1 | grep -oP "[\d.]+$")
          echo "  → score=$score"
        else
          echo "  → FAILED"
        fi
        
        ELAPSED=$(($(date +%s) - START))
        REMAINING=$(( (TOTAL - CURR) * ELAPSED / CURR ))
        echo "  Elapsed: $((ELAPSED / 60))min | ETA: $((REMAINING / 60))min"
      done
    done
  done
done

echo ""
echo "ALL CQL partial DONE at $(date)"
