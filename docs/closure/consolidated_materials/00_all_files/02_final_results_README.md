# 02 Final Results

本目录集中保存最终结果材料。

## 适合回答的问题

- 项目最终交付了什么结果
- 成功率、图表和视频应当看哪些文件
- `open_box` 与 MT4 checkpoint 的结果口径如何区分
- 结题展示应该优先引用哪些图片和文档

## 内容分类

- `docs/`
  - 结果说明文档、评估报告、结题口径文档

- `figures/raw/`
  - 仓库中的原始图表副本

- `figures/paper/`
  - 更适合论文或汇报版式的图表副本

- `videos/`
  - 已收集的评估视频

- `summaries/`
  - 预留给后续结果摘要

## 建议先看

1. [`docs/EVAL_RESULTS_SUMMARY.md`](./docs/EVAL_RESULTS_SUMMARY.md)
2. [`docs/OPEN_BOX_SUCCESS_RATE.md`](./docs/OPEN_BOX_SUCCESS_RATE.md)
3. [`docs/transfer_evaluation_plan.md`](./docs/transfer_evaluation_plan.md)
4. [`figures/paper/loss_success_comparison.png`](./figures/paper/loss_success_comparison.png)

## 当前结果口径

- `open_box` 单任务成果线：
  - `RGB-only`
  - 配置文件来源为 `output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`

- MT4 代表性 checkpoint 成果线：
  - `output/ep-0600_sr-0.750.ckpt`
  - 属于 `rb-mt4` 组合策略结果
  - 不是 `open_box RGB-only` 单任务模型

- 当前仓库中可直接引用的已知评估日志结果：
  - `output/eval_results/organized/2026-01/test_20260104_124225/eval_log.json`
  - 其中 `mean_success_rate = 0.5`
  - `open_box/mean_success_rate = 0.0`
  - `take_umbrella_out_of_umbrella_stand/mean_success_rate = 1.0`

## 视频说明

- `videos/` 中保存了 17 个评估视频副本和视频说明文件，对应 `front_rgb`、`wrist_rgb`、`overhead_rgb`、`fused_pointcloud`、`fused_dino`、`joint_positions`、`gripper_joint_positions` 这 7 类输入。
- 这些视频主要来自 `epoch 600` 评估尝试。
- 视频可作为结果展示材料，但不等于完整成功率日志。

## 原始来源

- `docs/closure/multimodal_assets_and_algorithm.md`
- `docs/closure/transfer_evaluation_plan.md`
- `archive/md/EVAL_RESULTS_SUMMARY.md`
- `archive/md/OPEN_BOX_SUCCESS_RATE.md`
- `archive/md/open_box_videos_summary.md`
- `archive/md/评估视频成功率统计报告.md`
- `archive/md/OPEN_BOX_EVAL_ANALYSIS.md`
- `figures/`
- `paper_figures/`
- `video/`
