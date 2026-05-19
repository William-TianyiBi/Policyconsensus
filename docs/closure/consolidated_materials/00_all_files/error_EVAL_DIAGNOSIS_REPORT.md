# 评估问题诊断报告

## 时间线

### 训练完成时间
- **Checkpoint**: `ep-0600_sr-0.750.ckpt`
- **训练完成时间**: 2026-02-08 17:07:49
- **文件大小**: 4.7GB
- **成功率**: 0.750 (75%)

### 评估尝试时间线
- **17:24** - eval_ep600_20260208_172418 (失败)
- **17:24** - eval_ep600_20260208_172434 (失败)
- **17:25** - eval_ep600_20260208_172502 (失败)
- **17:26** - eval_ep600_test (失败)
- **17:27** - eval_ep600_20260208_172744 (失败)
- **17:28** - eval_ep600_20260208_172814 (失败)
- **17:30** - eval_ep600_20260208_173017 (失败)
- **17:36** - eval_ep600_20260208_173626 (失败)
- **17:42** - eval_ep600_20260208_174125 (失败)
- **17:44** - eval_ep600_test2 (失败)
- **17:47** - eval_ep600_20260208_174453 (部分成功，有8个视频)

## 问题分析

### 卡住的步骤
评估卡在了**任务初始化阶段**，具体是：
1. **路径规划API调用失败**：`RuntimeError: The call failed on the V-REP side. Return value: -1`
2. **位置**：`env.py` 的 `set_task` 方法中调用 `task_env.reset()` 时
3. **影响任务**：即使是 `open_box` 任务也遇到了这个问题

### 根本原因
1. **CoppeliaSim环境不稳定**：路径规划API在某些情况下会失败
2. **重试机制不足**：`open_box` 不在 `problematic_tasks` 列表中，只重试1次就失败
3. **环境状态问题**：可能是CoppeliaSim环境状态导致的临时问题

## 已完成的评估结果

### 成功的评估
- **目录**: `eval_ep600_20260208_174453`
- **视频数量**: 8个视频文件
- **视频大小**: 每个约350-410KB
- **时间范围**: 17:47 - 18:04
- **说明**: 评估部分成功，生成了8个视频，但最终因为路径规划API错误而中断

### 之前的成功评估
- **目录**: `open_box_20260105_011322`
- **时间**: 2026-01-05 01:13
- **状态**: 完全成功，有多个视频文件

## 修复方案

### 已实施的修复
1. **扩展重试机制**：
   - 将 `open_box` 添加到 `problematic_tasks` 列表
   - 所有任务现在都重试3次（之前只有problematic_tasks重试3次，其他任务只重试1次）

2. **代码修改位置**：
   - `modular_policy/env/rlbench/env.py` 的 `set_task` 方法
   - `modular_policy/env/rlbench/env.py` 的 `reset` 方法

### 修复效果
- **之前**：`open_box` 只重试1次，失败后立即退出
- **现在**：所有任务都重试3次，提高成功率

## 建议

### 重新运行评估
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

### 如果仍然失败
1. **检查CoppeliaSim环境**：确保CoppeliaSim正常运行
2. **重启CoppeliaSim**：可能需要重启CoppeliaSim来清理环境状态
3. **使用单任务评估脚本**：使用 `scripts/eval_single_task.py` 单独评估每个任务

## 文件位置

### Checkpoint
- `/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt`

### 评估结果
- 最新部分成功：`/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260208_174453/`
- 之前成功：`/home/lksjoif/policyconsensus/output/eval_results/open_box_20260105_011322/`

### 视频文件
- 最新评估有8个视频文件在 `eval_ep600_20260208_174453/media/open_box/` 目录下

