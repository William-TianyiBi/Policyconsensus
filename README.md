# Policy Consensus (Project Closure Edition)

This repository is a project-closure snapshot built on Policy Consensus and RLBench.
It contains:

- a completed `open_box` single-task training line, and
- a transfer-evaluation workflow centered on the MT4 checkpoint `output/ep-0600_sr-0.750.ckpt`.

All closure documentation in this repository assumes the existing `policy-consensus` conda environment.

![Teaser](images/teaser.png)

## Project Overview

This closure package is organized around two result lines:

- **Line A**: `open_box` single-task `RGB-only` training, treated as the completed single-task result.
- **Line B**: the MT4 compositional policy represented by `output/ep-0600_sr-0.750.ckpt`, with observations including `RGB + fused_pointcloud + fused_dino + robot_state`, used as the base for transfer evaluation and remaining-task analysis.

The repository still includes vision-tactile extensions and real-robot branches as part of the framework capability surface, but they are not the primary input scope of the current RLBench `open_box` closure result.

## Key Outcomes

### 1. `open_box` Single-Task Result

- Completed `open_box` single-task `RGB-only` training configuration.
- Configuration evidence:
  - [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- Effective observation inputs in this setup:
  - `front_rgb`: `[3, 128, 128]`
  - `wrist_rgb`: `[3, 128, 128]`
  - `overhead_rgb`: `[3, 128, 128]`
  - `joint_positions`: `[7]`
  - `gripper_joint_positions`: `[2]`
- Action space: `9` dimensions for arm joints and gripper control.

### 2. MT4 Compositional Policy Result

- Representative checkpoint:
  - [`output/ep-0600_sr-0.750.ckpt`](output/ep-0600_sr-0.750.ckpt)
- This checkpoint corresponds to an `rb-mt4` compositional-policy experiment with:
  - multi-view RGB,
  - `fused_pointcloud`,
  - `fused_dino`,
  - robot state.
- It is the recommended base for zero-shot or few-shot transfer evaluation on:
  - `open_drawer`
  - `take_umbrella_out_of_umbrella_stand`
  - `toilet_seat_up`

## Environment Baseline

Use the following environment for all closure-stage reproduction commands:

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

Training went through a migration from a consumer GPU path to a datacenter GPU path:

- the `RTX 4070` route showed training stability, resource-capacity, or environment-compatibility issues;
- an `A100` was rented for the core finalized training runs;
- in closure reporting, this should be treated as a training-resource and stability issue, separate from RLBench initialization issues.

## Repository Structure

Closure-relevant directories:

- [`modular_policy/`](modular_policy/): core policies, models, environments, and workspace code
- [`scripts/`](scripts/): training, evaluation, data-processing, and closure helper scripts
- [`docs/closure/`](docs/closure/): closure documents, environment postmortem, and transfer plans
- [`figures/`](figures/): report and paper figures
- [`images/`](images/): supporting images
- [`data/`](data/): dataset directory, large and not ideal for a lightweight release package
- [`output/`](output/): training and evaluation artifacts, including checkpoints and residual evaluation outputs

## Data and Artifact Footprint

The current repository footprint is large:

- `data/` is about `29G`
- `output/` is about `15G`

For public distribution, prefer a slim release strategy:

- source code,
- selected representative artifacts, and
- external links for large datasets or heavyweight outputs.

Recommended representative artifacts:

- [`output/ep-0600_sr-0.750.ckpt`](output/ep-0600_sr-0.750.ckpt)
- [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- [`figures/`](figures/)
- [`images/`](images/)

If you still have the checkpoint for the `open_box RGB-only` line, add it to the release package. If not, this repository currently preserves its configuration evidence and command templates only.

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

Current single-task configuration evidence in this repository:

```bash
output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml
```

### 2. MT4 Checkpoint Transfer Evaluation

Evaluate one task at a time using `archive/scripts/eval_single_task.py`:

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0

python archive/scripts/eval_single_task.py \
  -c output/ep-0600_sr-0.750.ckpt \
  -t open_box \
  -n 20 \
  -d cuda:0
```

Replace `-t` for other tasks:

- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

## Known Limitations

- The main blocker is not policy expressiveness, but task initialization compatibility under `CoppeliaSim 4.1.0 + RLBench` for some tasks.
- `open_drawer`, `toilet_seat_up`, and `take_umbrella_out_of_umbrella_stand` may trigger:

```text
RuntimeError: The call failed on the V-REP side. Return value: -1
```

- The root cause is typically failure in `task.validate()` when it calls CoppeliaSim 4.1.0 path planning or OMPL.
- In closure reporting, remaining-task outcomes should be separated into:
  - model potentially transferable but environment-blocked
  - model transferable and evaluable

## Closure Documents

Main closure documents:

- [`docs/closure/README_CLOSURE.md`](docs/closure/README_CLOSURE.md)
- [`docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md`](docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md)
- [`docs/closure/technical_log_and_environment_postmortem.md`](docs/closure/technical_log_and_environment_postmortem.md)
- [`docs/closure/transfer_evaluation_plan.md`](docs/closure/transfer_evaluation_plan.md)

## Repository Cleanup

The repository includes a non-destructive cleanup script.

Dry run:

```bash
bash scripts/cleanup_repo.sh --dry-run
```

Apply cleanup after reviewing the output:

```bash
bash scripts/cleanup_repo.sh --apply
```

The script prioritizes cache cleanup, `wandb`, historical logs, `__pycache__`, and interrupted evaluation directories without `eval_log.json`, while preserving source code and representative artifacts.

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
