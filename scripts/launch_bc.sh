#!/bin/bash
# Launch BC on 9 datasets × 2 seeds = 18 runs

set -u

CORL_DIR="$HOME/CORL"
PROJ_DIR="$HOME/offline_rl_project"
LOG_DIR="${PROJ_DIR}/logs"
CFG_DIR="${PROJ_DIR}/configs/bc"

mkdir -p $LOG_DIR

TASKS=("halfcheetah" "hopper" "walker2d")
QUALITIES=("medium" "medium_replay" "expert")
SEEDS=(0 1)

cd $CORL_DIR

START_TIME=$(date +%s)
TOTAL_RUNS=18
CURRENT=0

for task in "${TASKS[@]}"; do
  for quality in "${QUALITIES[@]}"; do
    for seed in "${SEEDS[@]}"; do
      CURRENT=$((CURRENT + 1))
      
      run_name="bc_${task}_${quality}_seed${seed}"
      log_file="${LOG_DIR}/${run_name}.log"
      config_file="${CFG_DIR}/${task}_${quality}.yaml"
      
      echo "========================================"
      echo "[$(date +%H:%M:%S)] Run $CURRENT/$TOTAL_RUNS: $run_name"
      echo "========================================"
      
      python algorithms/offline/any_percent_bc.py \
        --config_path "$config_file" \
        --seed "$seed" \
        > "$log_file" 2>&1
      
      EXIT_CODE=$?
      if [ $EXIT_CODE -eq 0 ]; then
        last_score=$(grep "D4RL score" "$log_file" | tail -1)
        echo "[$(date +%H:%M:%S)] DONE: $run_name → $last_score"
      else
        echo "[$(date +%H:%M:%S)] FAILED: $run_name (exit $EXIT_CODE)"
        echo "  Check: tail -50 $log_file"
      fi
      
      ELAPSED=$(($(date +%s) - START_TIME))
      AVG_PER_RUN=$((ELAPSED / CURRENT))
      REMAINING=$(( (TOTAL_RUNS - CURRENT) * AVG_PER_RUN ))
      echo "  Elapsed: $((ELAPSED / 60))min | Avg/run: $((AVG_PER_RUN / 60))min | ETA: $((REMAINING / 60))min"
    done
  done
done

echo ""
echo "========================================"
echo "ALL DONE at $(date)"
echo "Total time: $(( ($(date +%s) - START_TIME) / 60 )) minutes"
echo "========================================"
