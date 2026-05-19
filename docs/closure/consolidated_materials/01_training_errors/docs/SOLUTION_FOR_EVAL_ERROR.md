# 评估错误解决方案

## 问题分析

从错误信息看：
```
RuntimeError: 任务 'open_box' 初始化失败（路径规划API错误）。已重试 1 次，均失败。
```

**问题**：
1. 路径规划API调用失败
2. 重试机制可能没有完全工作（只重试了1次就失败了）
3. CoppeliaSim环境可能处于不稳定状态

## 解决方案

### 方案1: 重启CoppeliaSim（推荐）

路径规划API失败可能是由于CoppeliaSim环境状态问题。重启CoppeliaSim可能解决问题：

```bash
# 1. 关闭所有CoppeliaSim进程
pkill -9 coppeliaSim
pkill -9 CoppeliaSim

# 2. 等待几秒
sleep 5

# 3. 重新运行评估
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

### 方案2: 使用单任务评估脚本（更稳定）

使用专门为单个任务设计的评估脚本，它有更好的错误处理和重试机制：

```bash
cd ~/policyconsensus && \
conda activate policy-consensus && \
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak" && \
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH" && \
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT" && \
export PARALLEL_RLBENCH=0 && \
python scripts/eval_single_task.py \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -t open_box \
  -n 200 \
  -d cuda:0 \
  --max_retries 5
```

### 方案3: 减少评估episode数（快速测试）

先用少量episode测试，确认问题是否解决：

```bash
cd ~/policyconsensus && \
conda activate policy-consensus && \
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak" && \
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH" && \
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT" && \
export PARALLEL_RLBENCH=0 && \
python scripts/eval_policy.py sim \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -o output/eval_results/eval_ep600_test_$(date +%Y%m%d_%H%M%S) \
  -n 10 \
  -d cuda:0
```

### 方案4: 检查CoppeliaSim环境

检查CoppeliaSim是否正确安装和配置：

```bash
# 检查CoppeliaSim路径
echo $COPPELIASIM_ROOT
ls -la $COPPELIASIM_ROOT

# 检查库路径
echo $LD_LIBRARY_PATH

# 测试CoppeliaSim是否可以启动
$COPPELIASIM_ROOT/coppeliaSim.sh --version 2>&1 | head -5
```

## 已实施的代码修复

### 1. 增强的重试机制
- ✅ 所有任务现在都重试3次
- ✅ 添加了详细的重试日志
- ✅ 每次重试使用不同的seed

### 2. 改进的错误信息
- ✅ 更清晰的错误信息，显示尝试次数
- ✅ 区分初始尝试和重试

## 调试建议

### 查看详细日志
代码现在会输出详细的重试日志：
```
[失败] 任务 'open_box' 第 1 次尝试失败: ...
[重试] 准备进行第 2 次尝试（共 3 次）...
[重试 1/3] 任务 'open_box' 使用新的seed: 2000
[失败] 任务 'open_box' 第 2 次尝试失败: ...
[重试] 准备进行第 3 次尝试（共 3 次）...
...
```

### 如果仍然失败
1. **检查CoppeliaSim版本**：确保使用CoppeliaSim 4.1.0
2. **检查环境变量**：确保所有环境变量正确设置
3. **检查系统资源**：确保有足够的内存和CPU资源
4. **查看完整错误日志**：检查是否有其他错误信息

## 预期结果

修复后，评估应该：
1. 自动重试3次（如果失败）
2. 输出详细的重试日志
3. 如果3次都失败，给出清晰的错误信息
4. 如果成功，继续评估剩余的episode

## 注意事项

- 路径规划API失败可能是**临时性的**，重启CoppeliaSim通常可以解决
- 如果问题持续存在，可能需要检查CoppeliaSim的配置或版本
- 评估可能需要较长时间，特别是如果有很多重试

