#!/usr/bin/env bash

set -euo pipefail

MODE="dry-run"

usage() {
  cat <<'EOF'
Usage:
  bash scripts/cleanup_repo.sh --dry-run
  bash scripts/cleanup_repo.sh --apply

Description:
  Non-destructive repository cleanup helper for the closure package.
  --dry-run  Print what would be removed.
  --apply    Remove matched cache/log/wandb/interrupted-eval artifacts.

Notes:
  - Keeps source code and representative artifacts intact.
  - Keeps output/ep-0600_sr-0.750.ckpt.
  - Keeps eval directories that contain eval_log.json.
EOF
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

case "$1" in
  --dry-run)
    MODE="dry-run"
    ;;
  --apply)
    MODE="apply"
    ;;
  -h|--help)
    usage
    exit 0
    ;;
  *)
    usage
    exit 1
    ;;
esac

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

run_action() {
  local path="$1"
  if [[ ! -e "$path" ]]; then
    return 0
  fi

  if [[ "$MODE" == "dry-run" ]]; then
    printf '[DRY-RUN] %s\n' "$path"
  else
    rm -rf -- "$path"
    printf '[REMOVED] %s\n' "$path"
  fi
}

echo "Mode: $MODE"
echo "Repository: $ROOT_DIR"

while IFS= read -r path; do
  run_action "$path"
done < <(
  {
    find . \
      -path './.git' -prune -o \
      -type d -name '__pycache__' -print 2>/dev/null
    find . \
      -path './.git' -prune -o \
      -type f \( -name '*.pyc' -o -name '*.pyo' \) -print 2>/dev/null
    find . -maxdepth 1 -type d -name 'wandb' 2>/dev/null
    find output -type d -name 'wandb' 2>/dev/null
    find . -type d \( -name 'checkpoint_old' -o -name 'checkpoints_old' \) 2>/dev/null
    find . -type f \( -name 'manip_policy.log' -o -name 'resume_training_helper.log' \) 2>/dev/null
    find . -type f -path './archive/misc/*.log' 2>/dev/null
    find . -type d -name '.pytest_cache' 2>/dev/null
    find . -type d -name '.mypy_cache' 2>/dev/null
    find . -type d -name '*.egg-info' 2>/dev/null
  } | sort -u
)

if [[ -d output/eval_results ]]; then
  while IFS= read -r eval_dir; do
    [[ "$eval_dir" == "output/eval_results" ]] && continue

    if find "$eval_dir" -name 'eval_log.json' -print -quit | grep -q .; then
      continue
    fi

    run_action "$eval_dir"
  done < <(
    find output/eval_results -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort
  )
fi

echo "Done."
