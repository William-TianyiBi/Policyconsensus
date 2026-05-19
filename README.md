# Policy Consensus 结题版说明

本仓库基于 Policy Consensus 框架与 RLBench 仿真环境，完成了 `open_box` 单任务训练，并整理了面向 MT4 组合策略 checkpoint 的跨任务迁移评估方案。当前仓库用于项目结题与结果归档，文档口径统一基于现有 `policy-consensus` conda 环境。

![Teaser](images/teaser.png)

## 项目简介

本项目围绕两条主线组织：

- 主线 A：`open_box` 单任务 `RGB-only` 训练线，作为已完成的单任务成果。
- 主线 B：`output/ep-0600_sr-0.750.ckpt` 对应的 `rb-mt4` 组合策略训练线，观测包含 `RGB + fused_pointcloud + fused_dino + robot_state`，作为跨任务迁移评估与剩余任务分析主线。

仓库中也包含 Vision-Tactile 扩展代码与真实机器人分支，但这部分属于框架能力与算法扩展，不是当前 `RLBench open_box` 主实验输入。

## 核心成果

### 1. `open_box` 单任务成果

- 已完成 `open_box` 单任务 `RGB-only` 训练配置落地
- 配置证据位于：
  - [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](/home/lksjoif/policyconsensus/output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- 该实验的真实观测输入为：
  - `front_rgb`: `[3, 128, 128]`
  - `wrist_rgb`: `[3, 128, 128]`
  - `overhead_rgb`: `[3, 128, 128]`
  - `joint_positions`: `[7]`
  - `gripper_joint_positions`: `[2]`
- 动作为 `9` 维关节/夹爪控制

### 2. MT4 组合策略成果

- 代表性 checkpoint：
  - [`output/ep-0600_sr-0.750.ckpt`](/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt)
- 该 checkpoint 对应 `rb-mt4` 组合策略实验，包含：
  - 多视角 RGB
  - `fused_pointcloud`
  - `fused_dino`
  - 机器人状态
- 该模型适合作为剩余任务 `open_drawer`、`take_umbrella_out_of_umbrella_stand`、`toilet_seat_up` 的零样本或小样本迁移评估基座

## 环境基线

当前结题与复现实验统一使用：

```bash
conda activate policy-consensus
```

后续所有命令默认建立在该环境之上。

RLBench 相关运行前建议统一设置：

```bash
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0
```

`PARALLEL_RLBENCH=0` 会强制使用非并行 runner，作为结题阶段推荐的更稳妥评估路径。

## 硬件与运行条件

项目训练过程中经历过从消费级 GPU 到数据中心 GPU 的迁移：

- 在 `RTX 4070` 上训练曾出现训练稳定性、资源约束或环境兼容性问题
- 为保证正式训练可完成且结果稳定，最终租用 `A100` 完成核心训练
- 结题复盘中将其归类为“训练资源与稳定性问题”，与 RLBench 初始化类问题分开讨论

## 仓库结构

结题版主要关注以下目录：

- [`modular_policy/`](modular_policy/)：核心策略、模型、环境和工作区实现
- [`scripts/`](scripts/)：训练、评估、数据处理与结题辅助脚本
- [`docs/closure/`](docs/closure/)：结题正文素材、环境复盘、迁移评估方案
- [`figures/`](figures/)：论文/报告图表
- [`images/`](images/)：说明图片
- [`data/`](data/)：数据目录，体积较大，不建议纳入轻量发布包
- [`output/`](output/)：训练与评估工件目录，包含 checkpoint 和评估残留

## 数据与模型工件

当前仓库体量较大：

- `data/` 约 `29G`
- `output/` 约 `15G`

因此发布版建议采用“源码 + 精选工件 + 外链数据”的瘦身策略，而不是直接打包整个仓库。

建议保留的代表性工件：

- [`output/ep-0600_sr-0.750.ckpt`](/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt)
- [`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`](/home/lksjoif/policyconsensus/output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml)
- [`figures/`](figures/)
- [`images/`](images/)

如果你手头还有 `open_box RGB-only` 对应 checkpoint，可将其补入成果包；若没有，则当前仓库只保留其配置证据与命令模板。

## 快速推理

### 1. `open_box` 单任务 `RGB-only`

如果已有对应单任务 checkpoint，推荐使用：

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

当前仓库中的单任务配置证据使用的是：

```bash
output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml
```

### 2. MT4 checkpoint 跨任务评估

使用 `archive/scripts/eval_single_task.py` 对代表性 MT4 checkpoint 做逐任务评估：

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

其余任务只需替换 `-t`：

- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

## 已知限制

- 当前最大的阻碍不是模型表达力，而是 `CoppeliaSim 4.1.0 + RLBench` 对部分任务的初始化兼容性
- `open_drawer`、`toilet_seat_up`、`take_umbrella_out_of_umbrella_stand` 在当前环境下可能触发：

```text
RuntimeError: The call failed on the V-REP side. Return value: -1
```

- 该问题本质上是 `task.validate()` 调用 CoppeliaSim 4.1.0 路径规划/OMPL 失败
- 因此结题时需要把剩余任务区分为：
  - 模型可迁移但环境阻塞
  - 模型可迁移且可完成评估

## 结题文档

结题阶段的补充材料集中在：

- [`docs/closure/README_CLOSURE.md`](docs/closure/README_CLOSURE.md)
- [`docs/closure/multimodal_assets_and_algorithm.md`](docs/closure/multimodal_assets_and_algorithm.md)
- [`docs/closure/technical_log_and_environment_postmortem.md`](docs/closure/technical_log_and_environment_postmortem.md)
- [`docs/closure/transfer_evaluation_plan.md`](docs/closure/transfer_evaluation_plan.md)

## 仓库脱水

仓库提供了一个非破坏性清理脚本：

```bash
bash scripts/cleanup_repo.sh --dry-run
```

确认输出无误后再执行：

```bash
bash scripts/cleanup_repo.sh --apply
```

脚本会优先清理缓存、wandb、历史日志、`__pycache__`、以及没有 `eval_log.json` 的中断评估目录，不会删除源码和代表性工件。

## 引用与致谢

如果你使用原始 Policy Consensus 工作，请引用：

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
