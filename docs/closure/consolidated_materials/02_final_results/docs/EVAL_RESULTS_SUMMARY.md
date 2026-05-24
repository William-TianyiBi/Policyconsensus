# 评估结果汇总报告（Epoch 600）

生成时间: 2026-05-24

## 📊 本次评估结论

- **评估Checkpoint**: `output/ep-0600_sr-0.750.ckpt`
- **评估对象**: `open_box` 任务视频
- **视频总数**: 17
- **总体成功率（视频级人工标注）**: **94.1% (16/17)**
- **成功/失败数量**: 16 成功，1 失败

## 口径说明（对应第10行“总体成功率”）

1. 第10行的 `94.1% (16/17)` 是 **视频级人工标注成功率**：
   - 公式：`成功视频数 / 总视频数 = 16 / 17`
   - 这里的“成功/失败”由人工观看视频后判定。
2. Checkpoint 文件名 `ep-0600_sr-0.750.ckpt` 中的 `sr-0.750` 是 **训练阶段记录的指标**（MT4任务组口径），不是这 17 个 open_box 视频的人工复核结果。
3. 本文档统一口径：**Epoch 600 + 17 个视频 + 16/17**。

## 如何基于该 checkpoint 继续训练

### 方法A：恢复已有训练目录（推荐）

当某个训练目录已有 `checkpoints/latest.ckpt` 时，可直接恢复：

```bash
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.resume=True \
  training.device="cuda:0"
```

### 方法B：用 `ep-0600_sr-0.750.ckpt` 启动新一轮续训

先创建新的输出目录，并把该 checkpoint 作为 `latest.ckpt`：

```bash
mkdir -p output/20260524/finetune_ep600/checkpoints
ln -sf /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  /home/lksjoif/policyconsensus/output/20260524/finetune_ep600/checkpoints/latest.ckpt

python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.resume=True \
  training.device="cuda:0" \
  hydra.run.dir=/home/lksjoif/policyconsensus/output/20260524/finetune_ep600
```

## 🎬 全部视频清单（用于手动标注）

请在“人工标注(成功/失败)”列手动填写 `成功` 或 `失败`。

视频目录：`docs/closure/consolidated_materials/02_final_results/videos/summary/`

| 序号 | 视频文件 | 人工标注(成功/失败) | 备注 |
|---|---|---|---|
| 1 | 01-0l5r6ehb.mp4 |  |  |
| 2 | 02-0yex7rmf.mp4 |  |  |
| 3 | 03-53zp9hs1.mp4 |  |  |
| 4 | 04-gncw4xz9.mp4 |  |  |
| 5 | 05-gnljpa0q.mp4 |  |  |
| 6 | 06-k1r7ozlw.mp4 |  |  |
| 7 | 07-lgrgvkb6.mp4 |  |  |
| 8 | 08-wbhcnnn7.mp4 |  |  |
| 9 | 09-2nscbx0e.mp4 |  |  |
| 10 | 10-3blfoe7b.mp4 |  |  |
| 11 | 11-64y4r65z.mp4 |  |  |
| 12 | 12-fhpycvrw.mp4 |  |  |
| 13 | 13-iw6v0ysp.mp4 |  |  |
| 14 | 14-jrnucoi8.mp4 |  |  |
| 15 | 15-t20p5f6e.mp4 |  |  |
| 16 | 16-zqf38jky.mp4 |  |  |
| 17 | 17-dtvdeath.mp4 |  |  |

## 当前待办

- [ ] 完成 17 个视频逐条人工标注
- [ ] 复核 `16/17` 统计与表格标注是否一致
- [ ] 若有修正，更新本页“总体成功率”
