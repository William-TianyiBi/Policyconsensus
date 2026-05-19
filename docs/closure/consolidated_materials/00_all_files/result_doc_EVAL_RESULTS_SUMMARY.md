# 评估结果汇总报告

生成时间: $(date)

## 📊 最新评估结果

### 最新评估: `test_20260104_124225`

- **总体成功率**: 50.0%
- **评估episode数**: 1
- **使用的Checkpoint**: `ep-0070_sr-0.140.ckpt` (训练时成功率14.0%)
- **训练实验**: `160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50`

#### 各任务表现

| 任务 | 成功率 | 状态 |
|------|--------|------|
| `open_box` | 0.0% | ❌ 失败 |
| `take_umbrella_out_of_umbrella_stand` | 100.0% | ✅ 成功 |

---

## 🎬 评估视频统计

### 视频总数: 17 个

#### 按任务分类
- **open_box**: 10 个视频
- **take_umbrella_out_of_umbrella_stand**: 7 个视频

#### 按评估目录分组

**1. `20260104_121935`** (11个视频)
- `open_box`: 6个视频 (744K - 796K)
- `take_umbrella_out_of_umbrella_stand`: 5个视频 (740K - 772K)

**2. `test_20260104_124225`** (2个视频) - 最新
- `open_box`: 1个视频 (772K)
- `take_umbrella_out_of_umbrella_stand`: 1个视频 (484K)

**3. `test_fix_20260104_145512`** (1个视频)
- `open_box`: 1个视频 (780K)

**4. `test_retry_20260104_150336`** (3个视频)
- `open_box`: 2个视频 (708K, 788K)
- `take_umbrella_out_of_umbrella_stand`: 1个视频 (744K)

---

## 📁 训练结果检查点

### 最佳训练结果: `160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50`

**Checkpoint列表**:
- `ep-0070_sr-0.140.ckpt` (592MB) - **最佳** - 成功率 14.0%
- `ep-0060_sr-0.120.ckpt` (592MB) - 成功率 12.0%
- `latest.ckpt` (592MB) - 最新checkpoint

**其他训练实验**:
- `151920`: ep-0050 (10.0%), ep-0040 (8.0%)
- `142905`: ep-0030 (6.0%), ep-0020 (4.0%)
- `135609`: ep-0020 (4.0%), ep-0010 (2.0%)

---

## 📈 评估结果详情

### 最新评估完整信息

```json
{
    "checkpoint": "output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/checkpoints/ep-0070_sr-0.140.ckpt",
    "mean_success_rate": 0.5,
    "num_exp": 1,
    "open_box/mean_success_rate": 0.0,
    "take_umbrella_out_of_umbrella_stand/mean_success_rate": 1.0
}
```

---

## 🎯 关键发现

1. **策略表现**:
   - 在 `take_umbrella_out_of_umbrella_stand` 任务上表现优秀 (100%成功率)
   - 在 `open_box` 任务上表现不佳 (0%成功率)

2. **训练进度**:
   - 最佳checkpoint达到14.0%训练成功率
   - 训练仍在进行中，可以继续提升

3. **评估覆盖**:
   - 目前只评估了2个任务
   - 建议增加评估episode数量以获得更准确的统计

---

## 📂 文件位置

### 评估结果
- 最新评估: `output/eval_results/test_20260104_124225/`
- 所有评估: `output/eval_results/`

### 训练Checkpoint
- 最佳checkpoint: `output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/checkpoints/ep-0070_sr-0.140.ckpt`

### 评估视频
- 最新视频: `output/eval_results/test_20260104_124225/media/`
- 所有视频: `output/eval_results/*/media/`

---

## 💡 建议

1. **增加评估episode数**: 当前只评估了1个episode，建议增加到50-200个以获得更准确的统计
2. **继续训练**: 当前最佳checkpoint只有14.0%成功率，可以继续训练提升
3. **分析失败任务**: `open_box`任务失败，需要分析原因并改进
4. **评估其他任务**: 目前只评估了2个任务，建议评估所有MT4任务

---

## 🔍 查看命令

```bash
# 查看最新成功率
./view_success_rate.sh

# 查看所有评估结果
find output/eval_results -name "eval_log.json" -exec cat {} \;

# 列出所有视频
find output/eval_results -name "*.mp4" -type f

# 查看最新评估视频
ls -lh output/eval_results/test_20260104_124225/media/*/
```

