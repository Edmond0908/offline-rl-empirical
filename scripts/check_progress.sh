#!/bin/bash
LOG_DIR="$HOME/offline_rl_project/logs"

ALGO="${1:-bc}"  # 預設看 BC，或傳參數: bash check_progress.sh td3bc

echo "=== $ALGO Run Status ==="
echo "----------------------------------------"

TASKS=("halfcheetah" "hopper" "walker2d")
QUALITIES=("medium" "medium_replay" "expert")
SEEDS=(0 1 2)

DONE=0; RUNNING=0; FAILED=0; TODO=0

for task in "${TASKS[@]}"; do
  for quality in "${QUALITIES[@]}"; do
    for seed in "${SEEDS[@]}"; do
      run_name="${ALGO}_${task}_${quality}_seed${seed}"
      log_file="${LOG_DIR}/${run_name}.log"
      
      if [ ! -f "$log_file" ]; then
        printf "  [TODO]    %s\n" "$run_name"
        TODO=$((TODO + 1))
        continue
      fi
      
      if grep -q "Time steps: 200000" "$log_file" 2>/dev/null; then
        score=$(grep "D4RL score" "$log_file" | tail -1 | grep -oP "D4RL score: [\d.]+" | grep -oP "[\d.]+$")
        printf "  [DONE]    %s → score=%s\n" "$run_name" "$score"
        DONE=$((DONE + 1))
      elif grep -q "Traceback" "$log_file" 2>/dev/null; then
        printf "  [FAILED]  %s\n" "$run_name"
        FAILED=$((FAILED + 1))
      else
        last_step=$(grep "Time steps:" "$log_file" | tail -1 | grep -oP "\d+")
        printf "  [RUNNING] %s (step %s)\n" "$run_name" "$last_step"
        RUNNING=$((RUNNING + 1))
      fi
    done
  done
done

echo "----------------------------------------"
echo "DONE: $DONE | RUNNING: $RUNNING | FAILED: $FAILED | TODO: $TODO"
