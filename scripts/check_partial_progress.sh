#!/bin/bash
# Usage: bash check_partial_progress.sh <algo>

LOG_DIR="$HOME/offline_rl_project/logs"
ALGO="${1:-iql}"

echo "=== $ALGO partial sweep status ==="

TASKS=("halfcheetah" "hopper")
QUALITY="medium_replay"
RATIOS=("005" "025" "100")
AUGS=("none" "state_noise")
SEEDS=(0 1 2)

DONE=0; RUNNING=0; FAILED=0; TODO=0

for task in "${TASKS[@]}"; do
  for ratio in "${RATIOS[@]}"; do
    for aug in "${AUGS[@]}"; do
      for seed in "${SEEDS[@]}"; do
        run_name="${ALGO}_${task}_${QUALITY}_r${ratio}_${aug}_seed${seed}"
        log_file="${LOG_DIR}/${run_name}.log"
        
        if [ ! -f "$log_file" ]; then
          TODO=$((TODO + 1))
          continue
        fi
        
        # FAILED if Traceback present
        if grep -q "Traceback" "$log_file" 2>/dev/null; then
          printf "  [FAILED]  %s\n" "$run_name"
          FAILED=$((FAILED + 1))
          continue
        fi
        
        # DONE if any final eval present (D4RL score line)
        score_line=$(grep "D4RL score:" "$log_file" | tail -1)
        if [ -n "$score_line" ]; then
          # Check if reached max_timesteps (100k, 150k, 200k)
          if grep -qE "Time steps: (100000|150000|200000)" "$log_file" 2>/dev/null; then
            score=$(echo "$score_line" | sed -E 's/.*D4RL score:\s*([0-9.]+).*/\1/')
            printf "  [DONE]    %-65s score=%s\n" "$run_name" "$score"
            DONE=$((DONE + 1))
            continue
          fi
        fi
        
        # Otherwise running
        last_step=$(grep "Time steps:" "$log_file" | tail -1 | grep -oP "\d+" | tail -1)
        printf "  [RUNNING] %-65s step=%s\n" "$run_name" "$last_step"
        RUNNING=$((RUNNING + 1))
      done
    done
  done
done

TOTAL=$((DONE + RUNNING + FAILED + TODO))
echo ""
echo "DONE: $DONE / $TOTAL ($(( DONE * 100 / TOTAL ))%)"
echo "RUNNING: $RUNNING | FAILED: $FAILED | TODO: $TODO"
