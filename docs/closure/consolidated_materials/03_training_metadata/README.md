# 03 Training Metadata

本目录集中保存训练元数据、训练日志和配置证据。

## 适合回答的问题

- 训练使用了什么配置
- 训练时 loss 如何变化
- 成功率曲线如何变化
- 用了什么显卡 / 设备口径是什么
- 哪些训练时长可以从工件时间直接确认
- epoch 与 wall-clock 时间如何换算
- 不同 bench（任务集）训练时间应如何估算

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

- `MT4混合策略任务模型`（`rb-open_box`）配置：
  - `training.device = cuda:0`
  - `training.num_demo = 200`
  - `training.num_epochs = 1001`
  - `batch_size = 32`

- `MT4 M1 soft_gating N50`（`rb-mt4`）配置：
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

## 训练时长如何计算（统一口径）

本项目采用可复核、可自动化的计算方式：

- 训练起始时间：取训练目录名中的 `HHMMSS`（例如 `160220_*` 表示 `16:02:20`）
- 训练结束时间：取对应 `logs.json.txt` 的文件修改时间（mtime）
- 运行时长（秒）：
  - `duration_sec = logs_mtime - run_dir_start_time`
- 已覆盖 epoch 数（用于估算平均每 epoch）：
  - 从 `logs.json.txt` 读取 `first_epoch` 和 `last_epoch`
  - `epochs_seen = last_epoch - first_epoch + 1`
- 平均每 epoch 时长：
  - `sec_per_epoch = duration_sec / epochs_seen`
- 平均每 step 时长：
  - 从日志读取 `first_global_step` 和 `last_global_step`
  - `steps_seen = last_global_step - first_global_step + 1`
  - `sec_per_step = duration_sec / steps_seen`

注意：该方法得到的是“当前训练工件能证明的区间均值”，不等于整次完整训练的绝对真值（因为存在中断、恢复、仅局部 epoch 片段等情况）。

## 已记录 run 的 epoch-时长变化（实测）

以下数据来自 `output/*/*train*/logs.json.txt` 与目录时间戳：

| Run | Task Bench | demos | batch | 配置 epochs | 日志 epoch 区间 | 时长(s) | 秒/epoch | 秒/step |
|---|---|---:|---:|---:|---|---:|---:|---:|
| `131725_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 6 | `5 -> 5` | 686 | 686.4 | 1.144 |
| `134334_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 50 | `5 -> 5` | 469 | 468.8 | 1.184 |
| `135229_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 50 | `5 -> 5` | 186 | 186.1 | 1.241 |
| `135609_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 500 | `5 -> 21` | 1920 | 112.9 | 1.179 |
| `142905_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 500 | `20 -> 40` | 2868 | 136.6 | 1.353 |
| `151920_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 500 | `39 -> 54` | 2045 | 127.8 | 1.295 |
| `160006_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 500 | `53 -> 53` | 107 | 106.6 | 1.332 |
| `160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` | `rb-mt4` | 50 | 2 | 500 | `53 -> 71` | 2281 | 120.0 | 1.252 |
| `004217_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N50` | `rb-mt4` | 50 | 2 | 1001 | `0 -> 0` | 54 | 53.8 | 1.855 |
| `183305_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N50` | `rb-mt4` | 50 | 2 | 1001 | `0 -> 2` | 5260 | 1753.4 | 1.827 |
| `131323_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N200` | `rb-mt4` | 200 | 2 | 10 | `0 -> 0` | 523 | 523.2 | 1.321 |
| `184329_train_dp_unet_rgb_rb-open_box_N200` | `rb-open_box` | 200 | 32 | 1001 | （无 logs） | （不可算） | （不可算） | （不可算） |

解释：

- `sec_per_step` 在多数 `rb-mt4` 片段里集中在 `~1.14s ~ 1.35s`，说明单 step 耗时更稳定。
- `sec_per_epoch` 波动较大，主要来自：
  - 只记录到单个 epoch 片段（例如 `5 -> 5`）
  - 不同 run 的 `max_train_steps`、`max_val_steps` 不同
  - 验证、rollout 与 checkpoint 频率不同

## bench 级别时间估算（如何给出“每个 bench 需要多久”）

### 1. `rb-mt4`（有实测日志）

建议用“稳定片段”的 `sec_per_step` 中位值做估算：

- 代表值可取：`~1.25 s/step`（基于 M1 N50 多个连续片段）

若已知每 epoch 的 step 数（例如 `steps_per_epoch`），则：

- `time_per_epoch ≈ steps_per_epoch * 1.25 s`
- `time_total ≈ num_epochs * time_per_epoch`

示例（仅演示公式，不替代真实测量）：

- 若 `steps_per_epoch = 100`，则 `time_per_epoch ≈ 125s ≈ 2.1min`
- `500 epochs ≈ 17.4h`
- `1001 epochs ≈ 34.8h`

### 2. `rb-open_box`（当前 run 无 logs）

- 目前仅有配置工件：`output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`
- 无 `logs.json.txt`，无法做“已发生时长”的证据化计算
- 可做“参数估算”：
  - `batch_size = 32`，`num_epochs = 1001`
  - 训练总时长可按 `rb-mt4` 的 `sec_per_step` 作为粗基准，再结合 open_box 实际 `steps_per_epoch`（需补日志或运行时统计）

## 影响训练时长的关键参数（可参数化）

- 数据规模：`training.num_demo`（50 / 200）
- 批大小：`dataloader.batch_size`（2 / 32）
- 训练轮数：`training.num_epochs`
- 每轮步数上限：`training.max_train_steps`
- 验证步数上限：`training.max_val_steps`
- 评估并行度：`task.env_runner.n_parallel_envs`
- 评估频率：`rollout_every`、`val_every`、`checkpoint_every`
- 模型复杂度：`policy.num_modules`（M1 / M2）、观测模态数
- 设备与显卡：`training.device=cuda:0`（工程复盘中为 `4070 -> A100`）

## 推荐汇报模板（可直接复用）

- 训练口径：`<bench_name>`，`num_demo=<N>`，`batch_size=<B>`，`num_epochs=<E>`
- 证据来源：`<run_dir>/.hydra/config.yaml` + `logs.json.txt`
- 已确认时长：`duration_sec=<T>`
- epoch 覆盖：`<first_epoch> -> <last_epoch>`
- 统计换算：`sec_per_epoch=<X>`，`sec_per_step=<Y>`
- 估算公式：`time_total ≈ num_epochs * steps_per_epoch * sec_per_step`

## 显卡口径

- 训练配置和日志能直接证实的是：使用 `cuda:0`
- `docs/closure/technical_log_and_environment_postmortem.md` 记录了：
  - 早期存在 `RTX 4070` 路线问题
  - 为保证正式训练稳定完成，后续迁移到 `A100`

建议在正式材料中区分：

- “日志直接证据”：`cuda:0`
- “工程复盘口径”：`4070 -> A100` 迁移过程

## 原始来源

- `output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/.hydra/config.yaml`
- `output/20260115/183305_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N50/.hydra/config.yaml`
- `output/20260121/131323_train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N200/.hydra/config.yaml`
- `output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`
- `output/*/*train*/logs.json.txt`
- `archive/misc/training.log`
- `archive/md/TRAINING_START_GUIDE.md`
- `archive/md/HARDWARE_REQUIREMENTS.md`
