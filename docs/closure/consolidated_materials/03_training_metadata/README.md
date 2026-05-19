# 03 Training Metadata

本目录集中保存训练元数据、训练日志和配置证据。

## 适合回答的问题

- 训练使用了什么配置
- 训练时 loss 如何变化
- 成功率曲线如何变化
- 用了什么显卡 / 设备口径是什么
- 哪些训练时长可以从工件时间直接确认

## 内容分类

- `configs/`
  - 代表性训练配置副本

- `logs/`
  - 训练日志和 `logs.json.txt` 副本

- `docs/`
  - 训练过程、硬件、loss 解读相关文档

- `figures/raw/`
  - 原始训练图表

- `figures/paper/`
  - 论文/汇报图表

- `summaries/`
  - 预留给后续元数据摘要

## 建议先看

1. [`configs/open_box_rgb_config.yaml`](./configs/open_box_rgb_config.yaml)
2. [`configs/mt4_m1_config.yaml`](./configs/mt4_m1_config.yaml)
3. [`logs/mt4_m1_logs.json.txt`](./logs/mt4_m1_logs.json.txt)
4. [`figures/raw/1_loss_curves.png`](./figures/raw/1_loss_curves.png)
5. [`figures/raw/2_success_rate.png`](./figures/raw/2_success_rate.png)

## 已确认的元数据

- `open_box RGB-only` 配置：
  - `training.device = cuda:0`
  - `training.num_demo = 200`
  - `training.num_epochs = 1001`
  - `batch_size = 32`

- `MT4 M1 soft_gating N50` 配置：
  - `training.device = cuda:0`
  - `training.num_demo = 50`
  - `training.num_epochs = 500`
  - `batch_size = 2`
  - 观测包含 `RGB + fused_pointcloud + fused_dino + robot_state`

- `archive/misc/training.log` 中已直接记录：
  - 训练运行在 `cuda:0`
  - 模型初始化到 GPU
  - `dp_unets_spec_rgb|pointcloud|dino_pointcloud`
  - `53577654 diffusion params`
  - `33709600 perception params`

## 可以直接从工件时间确认的训练时长

- `160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50`
  - 目录名起始时间：`2025-12-13 16:02:20`
  - `logs.json.txt` 时间：`2025-12-13 16:40:20`
  - 可直接确认至少运行了约 `38 分钟`

- `183305_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N50`
  - 可直接确认至少运行了约 `1 小时 27 分 40 秒`

- `131323_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N200`
  - 可直接确认至少运行了约 `8 分 43 秒`

这些时长来自目录名起始时间与日志文件时间戳的差值，适合写成“至少运行时长”，不宜表述为完整 wall-clock 真值。

## 训练数值口径

- `mt4_m1_logs.json.txt` 中可直接看到：
  - `epoch 60` 的 `val_loss = 0.08311406522989273`
  - `epoch 70` 的 `val_loss = 0.07815585285425186`
  - `epoch 70` 的 `train_action_mse = 0.15842033922672272`
  - `epoch 70` 的 `test_action_mse = 0.11388528347015381`

- 图表材料中体现的趋势是：
  - train / val loss 持续下降
  - success rate 由低位逐步上升到约 `0.7~0.78` 区间

## 显卡口径

- 训练配置和日志能直接证实的是：使用 `cuda:0`
- `docs/closure/technical_log_and_environment_postmortem.md` 明确记录了：
  - 早期存在 `RTX 4070` 路线问题
  - 为保证正式训练稳定完成，后续迁移到 `A100`

因此在正式材料里应区分：

- “原始训练日志直接证据”：`cuda:0`
- “工程复盘口径”：`4070 -> A100` 迁移过程

## 原始来源

- `output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/.hydra/config.yaml`
- `output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`
- `output/.../logs.json.txt`
- `archive/misc/training.log`
- `archive/md/TRAINING_START_GUIDE.md`
- `archive/md/TRAINING_GUIDE_CN.md`
- `archive/md/training_curves_explanation.md`
- `archive/md/loss_to_success_rate_explanation.md`
- `archive/md/cuda_version_check.md`
- `archive/md/HARDWARE_REQUIREMENTS.md`
