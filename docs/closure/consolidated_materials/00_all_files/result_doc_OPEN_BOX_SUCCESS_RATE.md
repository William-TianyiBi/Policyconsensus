# Open Box 任务成功率报告

## 📊 当前状态

### Checkpoint信息
- **Checkpoint**: `ep-0600_sr-0.750.ckpt`
- **训练完成时间**: 2026-02-08 17:07:49
- **训练时总体成功率**: **75.0%** (这是MT4任务组的整体成功率，包括所有任务)

> ⚠️ **注意**: 文件名中的 `sr-0.750` 表示训练时整个MT4任务组的平均成功率为75%，不是单独open_box任务的成功率。

## 📈 评估结果

### 历史评估结果

#### 1. 最新有日志的评估 (`test_20260104_124225`)
- **Checkpoint**: `ep-0070_sr-0.140.ckpt` (较旧的checkpoint)
- **Open Box成功率**: **0.0%** (0/1)
- **评估episode数**: 1个
- **状态**: ❌ 失败

#### 2. 之前的评估 (`open_box_20260105_011322`)
- **视频数量**: 24个视频
- **评估episode数**: 约24个
- **成功率**: ⚠️ 未知（无日志文件）
- **状态**: 有视频但无成功率记录

#### 3. 之前的评估 (`open_box_20260105_115233`)
- **视频数量**: 31个视频
- **评估episode数**: 约31个
- **成功率**: ⚠️ 未知（无日志文件）
- **状态**: 有视频但无成功率记录

### 最新评估尝试 (`eval_ep600_20260208_174453`)
- **Checkpoint**: `ep-0600_sr-0.750.ckpt` (最新checkpoint)
- **视频数量**: 8个视频
- **评估episode数**: 部分完成（因路径规划API错误中断）
- **成功率**: ⚠️ 未完成评估，无最终成功率
- **状态**: ⚠️ 部分成功（生成了8个视频，但评估未完成）

## 🎯 关键发现

### 1. 训练时表现
- **MT4任务组整体成功率**: 75.0%
- 这表明训练是成功的，模型在多个任务上表现良好

### 2. 评估时表现
- **最新评估**: 评估未完成，无法确定open_box的具体成功率
- **历史评估**: 使用较旧checkpoint时，open_box成功率为0%（但只评估了1个episode，样本量太小）

### 3. 问题
- 评估时遇到路径规划API错误，导致评估中断
- 需要完成评估才能获得准确的open_box成功率

## 💡 建议

### 1. 完成评估
使用修复后的代码重新运行评估：

```bash
cd ~/policyconsensus && \
conda activate policy-consensus && \
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak" && \
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH" && \
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT" && \
export PARALLEL_RLBENCH=0 && \
python scripts/eval_policy.py sim \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -o output/eval_results/eval_ep600_$(date +%Y%m%d_%H%M%S) \
  -n 200 \
  -d cuda:0
```

### 2. 使用单任务评估脚本
专门评估open_box任务：

```bash
python scripts/eval_single_task.py \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -t open_box \
  -n 200 \
  -d cuda:0
```

### 3. 检查评估日志
评估完成后，查看 `eval_log.json` 文件中的 `open_box/mean_success_rate` 字段。

## 📝 总结

**当前Open Box任务成功率**：
- **训练时（MT4整体）**: 75.0% ✅
- **评估时（open_box单独）**: ⚠️ **未知**（评估未完成）

**需要完成评估才能获得准确的open_box成功率！**

