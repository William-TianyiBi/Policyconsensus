# Policy Consensus (Project Closure Edition)

This repository is a project-closure snapshot built on Policy Consensus and RLBench.  
It includes:

- a completed `open_box` single-task training line, and
- a transfer-evaluation workflow centered on the MT4 checkpoint `output/ep-0600_sr-0.750.ckpt`.

All closure documents assume the existing `policy-consensus` conda environment.

![Teaser](images/teaser.png)

## Project Overview

This closure package is organized around two result lines:

- **Line A**: `open_box` single-task `RGB-only` training (completed single-task result).
- **Line B**: MT4 compositional policy represented by `output/ep-0600_sr-0.750.ckpt`, with observations including `RGB + fused_pointcloud + fused_dino + robot_state`, used for transfer evaluation and remaining-task analysis.

The repository still contains vision-tactile and real-robot branches as framework capabilities, but they are not the primary input scope of the current RLBench `open_box` closure result.

## Key Outcomes

### 1. `open_box` Single-Task Result

- Completed `open_box` single-task `RGB-only` training configuration.
- Configuration evidence:
  - [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](/home/lksjoif/policyconsensus/output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- Effective observation inputs in this setup:
  - `front_rgb`: `[3, 128, 128]`
  - `wrist_rgb`: `[3, 128, 128]`
  - `overhead_rgb`: `[3, 128, 128]`
  - `joint_positions`: `[7]`
  - `gripper_joint_positions`: `[2]`
- Action space: `9` dimensions (arm joints + gripper).

### 2. MT4 Compositional Policy Result

- Representative checkpoint:
  - [`output/ep-0600_sr-0.750.ckpt`](/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt)
- This checkpoint corresponds to an `rb-mt4` compositional-policy experiment with:
  - multi-view RGB,
  - `fused_pointcloud`,
  - `fused_dino`,
  - robot state.
- It serves as the transfer-evaluation base for remaining tasks such as:
  - `open_drawer`,
  - `take_umbrella_out_of_umbrella_stand`,
  - `toilet_seat_up`.

## Environment Baseline

Use the following environment for all closure reproduction commands:

```bash
conda activate policy-consensus
```

Recommended RLBench runtime setup:

```bash
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0
```

`PARALLEL_RLBENCH=0` forces non-parallel evaluation, which is the preferred stable path for closure-stage verification.

## Hardware and Runtime Notes

Training went through a migration from consumer GPU to datacenter GPU:

- `RTX 4070` path showed stability/resource/environment issues.
- `A100` was used for the core finalized training runs.
- In closure reporting, this is treated as a training-resource/stability issue, separate from RLBench initialization issues.

## Repository Structure

Closure-relevant directories:

- [`modular_policy/`](modular_policy/): core policies, models, envs, and workspaces
- [`scripts/`](scripts/): training/evaluation/data/closure utility scripts
- [`docs/closure/`](docs/closure/): closure docs, environment postmortem, transfer plans
- [`figures/`](figures/): report/paper figures
- [`images/`](images/): supporting images
- [`data/`](data/): datasets (large)
- [`output/`](output/): training/evaluation artifacts and checkpoints

## Data and Artifact Footprint

Current repository footprint is large:

- `data/` ~ `29G`
- `output/` ~ `15G`

For distribution, prefer a slim package strategy:

- source code
- selected representative artifacts
- external links for large datasets/artifacts

Recommended representative artifacts:

- [`output/ep-0600_sr-0.750.ckpt`](/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt)
- [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](/home/lksjoif/policyconsensus/output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- [`figures/`](figures/)
- [`images/`](images/)

## Quick Inference / Evaluation

### 1. `open_box` Single-Task `RGB-only`

If you have the corresponding single-task checkpoint:

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0

python scripts/eval_policy.py sim \
  -c /path/to/open_box_rgb_only.ckpt \
  -o output/eval_results/open_box_rgb_only_eval \
  -n 20 \
  -d cuda:0
```

Current single-task config evidence in this repo:

```bash
output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml
```

### 2. MT4 Checkpoint Transfer Evaluation

Evaluate per task using `archive/scripts/eval_single_task.py`:

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0

python archive/scripts/eval_single_task.py \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -t open_box \
  -n 20 \
  -d cuda:0
```

Replace `-t` for other tasks:

- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

## Known Limitations

- The primary blocker is not policy expressiveness, but task initialization compatibility under `CoppeliaSim 4.1.0 + RLBench` for some tasks.
- `open_drawer`, `toilet_seat_up`, and `take_umbrella_out_of_umbrella_stand` may trigger:

```text
RuntimeError: The call failed on the V-REP side. Return value: -1
```

- Root cause is typically failure in `task.validate()` calling CoppeliaSim 4.1.0 path-planning/OMPL.
- In closure reporting, remaining-task outcomes should be separated into:
  - model potentially transferable but environment-blocked,
  - model transferable and evaluable.

## Closure Documents

Main closure documentation:

- [`docs/closure/README_CLOSURE.md`](docs/closure/README_CLOSURE.md)
- [`docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md`](docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md)
- [`docs/closure/technical_log_and_environment_postmortem.md`](docs/closure/technical_log_and_environment_postmortem.md)
- [`docs/closure/transfer_evaluation_plan.md`](docs/closure/transfer_evaluation_plan.md)

## Repository Cleanup (Non-Destructive)

Dry run:

```bash
bash scripts/cleanup_repo.sh --dry-run
```

Apply cleanup:

```bash
bash scripts/cleanup_repo.sh --apply
```

This script prioritizes cache/wandb/log cleanup, `__pycache__`, and interrupted evaluation directories without `eval_log.json`, while preserving source code and representative artifacts.

## Citation

If you use the original Policy Consensus work, please cite:

```bibtex
@misc{chen2025multimodalmanipulationmultimodalpolicy,
      title={Multi-Modal Manipulation via Multi-Modal Policy Consensus},
      author={Haonan Chen and Jiaming Xu and Hongyu Chen and Kaiwen Hong and Binghao Huang and Chaoqi Liu and Jiayuan Mao and Yunzhu Li and Yilun Du and Katherine Driggs-Campbell},
      year={2025},
      eprint={2509.23468},
      archivePrefix={arXiv},
      primaryClass={cs.RO},
      url={https://arxiv.org/abs/2509.23468},
}
```
