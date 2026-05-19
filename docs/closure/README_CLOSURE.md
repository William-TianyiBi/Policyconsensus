# 结题材料总览

本目录用于承接项目结题阶段的文档归档，统一服务于以下目标：

- 对外说明当前仓库的真实实验口径
- 整理 RLBench 与 Policy Consensus 相关的算法与工程复盘
- 为剩余任务迁移评估提供可执行方案

## 文档清单

- [consolidated_materials/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/README.md)
  - 将 `docs/closure`、`archive`、`figures`、`paper_figures`、`video` 中的结题相关材料集中到一个文件夹
  - 再细分为训练报错、最终结果、训练元数据三大类
  - 适合作为当前结题材料的统一入口

- [multimodal_assets_and_algorithm.md](/home/lksjoif/policyconsensus/docs/closure/multimodal_assets_and_algorithm.md)
  - 17 个视频的数据口径说明
  - `front_rgb` / `wrist_rgb` / `overhead_rgb` / `fused_pointcloud` / `fused_dino` / `joint_positions` / `gripper_joint_positions`
  - Policy Consensus 的融合与策略一致性原理

- [technical_log_and_environment_postmortem.md](/home/lksjoif/policyconsensus/docs/closure/technical_log_and_environment_postmortem.md)
  - 技术日志时间线
  - RLBench / PyRep / CoppeliaSim / X-server 踩坑复盘
  - 4070 到 A100 的硬件迁移复盘

- [transfer_evaluation_plan.md](/home/lksjoif/policyconsensus/docs/closure/transfer_evaluation_plan.md)
  - 基于 `output/ep-0600_sr-0.750.ckpt` 的跨任务评估方案
  - 剩余任务的零样本与小样本微调流程

## 口径约束

本结题材料默认采用以下口径：

- `open_box` 单任务成果线是 `RGB-only`
- `output/ep-0600_sr-0.750.ckpt` 是 `rb-mt4` 的组合策略 checkpoint
- 当前结题材料统一以 17 个视频对应的 7 类输入为描述口径
- 所有环境说明统一以 `policy-consensus` conda 环境为基线

## 推荐阅读顺序

1. 根目录 [README.md](/home/lksjoif/policyconsensus/README.md)
2. [multimodal_assets_and_algorithm.md](/home/lksjoif/policyconsensus/docs/closure/multimodal_assets_and_algorithm.md)
3. [technical_log_and_environment_postmortem.md](/home/lksjoif/policyconsensus/docs/closure/technical_log_and_environment_postmortem.md)
4. [transfer_evaluation_plan.md](/home/lksjoif/policyconsensus/docs/closure/transfer_evaluation_plan.md)
