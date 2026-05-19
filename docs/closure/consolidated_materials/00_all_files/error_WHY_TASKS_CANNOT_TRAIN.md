# 为什么三个任务无法进行训练

## 问题概述

三个任务（`toilet_seat_up`、`open_drawer`、`take_umbrella_out_of_umbrella_stand`）在CoppeliaSim 4.1.0环境下无法正常进行训练和评估，原因是**路径规划API调用失败**。

## 根本原因

### 1. CoppeliaSim 4.1.0 路径规划API限制

这些任务在初始化时会调用RLBench的`task.validate()`方法，该方法需要：
- 计算所有waypoint（路径点）的可行路径
- 使用CoppeliaSim的路径规划API（基于OMPL库）
- 验证机器人能否到达所有必要的路径点

**问题**：CoppeliaSim 4.1.0的路径规划算法在某些复杂场景下无法找到可行路径，导致API调用返回错误：
```
RuntimeError: The call failed on the V-REP side. Return value: -1
```

### 2. 任务失败分类

#### 完全失败的任务（0%成功率）
- **`toilet_seat_up`** (抬起马桶座圈)
- **`open_drawer`** (打开抽屉)

**原因**：
- 这些任务的waypoint配置在CoppeliaSim 4.1.0上存在兼容性问题
- 任务定义的waypoint在某些配置下物理上不可达
- CoppeliaSim 4.1.0的路径规划算法无法处理这些任务的复杂度
- **几乎所有的episode初始化都会失败**

#### 间歇性失败的任务（~80%成功率）
- **`take_umbrella_out_of_umbrella_stand`** (从伞架中取出雨伞)

**原因**：
- 随机初始化的物体位置导致某些waypoint在特定配置下不可达
- 约20%的随机初始化会导致路径规划失败
- 大部分情况下可以成功，但失败率较高

#### 完全成功的任务（100%成功率）
- **`open_box`** (打开盒子)
- 所有测试均成功，可以正常训练和评估

## 对训练的影响

### 1. 数据收集阶段

**理论上可以收集数据，但实际效果很差**：

```python
# 在 gen_data.py 中有错误处理
try:
    this_total_count, this_data_collected = generate_one_episode_data(env)
except RuntimeError as e:
    if str(e) == 'Could not collect demos. Maybe a problem with the task?':
        # skip this episode - 跳过失败的episode
        print(f"task: {env.task_name}, failed")
        continue
```

**问题**：
- `toilet_seat_up` 和 `open_drawer`：几乎100%的episode都会失败
  - 如果收集200个episode，可能需要尝试数千次才能成功几次
  - 数据收集效率极低，几乎无法获得足够的训练数据
- `take_umbrella_out_of_umbrella_stand`：约20%失败率
  - 可以收集到数据，但需要更多尝试
  - 数据收集时间会显著增加

### 2. 训练阶段

**如果数据集已经存在**：
- 可以使用已有的数据集进行训练
- 但如果数据集中这些任务的数据很少或没有，训练效果会很差

**如果重新收集数据**：
- `toilet_seat_up` 和 `open_drawer`：几乎无法收集到数据
- `take_umbrella_out_of_umbrella_stand`：可以收集，但效率低

### 3. 评估阶段

**自动过滤机制**：
```python
# 在 factory.py 中
problematic_tasks = {
    'toilet_seat_up',  # 完全失败
    'open_drawer',     # 完全失败
    'take_umbrella_out_of_umbrella_stand'  # 间歇性失败
}
```

评估时会自动过滤掉这些任务，只使用可用的任务（如`open_box`）。

## 为什么不能训练？

### 核心问题

1. **数据收集失败率高**
   - `toilet_seat_up` 和 `open_drawer`：几乎无法收集到数据
   - `take_umbrella_out_of_umbrella_stand`：可以收集，但效率低

2. **无法进行有效评估**
   - 即使训练了模型，也无法在CoppeliaSim 4.1.0上评估这些任务
   - 评估时会自动跳过这些任务

3. **训练数据质量差**
   - 即使收集到少量数据，也可能因为初始化问题导致数据质量差
   - 训练出的模型可能无法正常工作

## 解决方案

### 短期方案（当前使用）

1. **只训练可用的任务**
   - 专注于`open_box`任务
   - 或使用其他可用的任务

2. **使用已有的数据集**
   - 如果之前已经收集了这些任务的数据，可以使用
   - 但需要注意数据质量和数量

3. **评估时自动过滤**
   - 系统会自动过滤掉失败的任务
   - 只评估可用的任务

### 长期方案

#### 1. 升级CoppeliaSim版本
- 考虑升级到更新的CoppeliaSim版本（如果可用）
- 新版本可能修复了路径规划API的兼容性问题
- **注意**：需要确认新版本与RLBench的兼容性

#### 2. 修改任务定义
- 检查RLBench任务定义，看是否可以调整waypoint配置
- 可能需要降低某些任务的复杂度
- 需要修改RLBench源码

#### 3. 使用不同的仿真环境
- 考虑使用其他支持RLBench的仿真环境
- 但需要确认兼容性和功能完整性

#### 4. 禁用路径规划验证（不推荐）
- 可以尝试禁用任务验证，但这可能导致其他问题
- 不推荐，因为验证确保了任务的可行性
- 可能导致训练出的模型无法在实际环境中工作

## 当前状态总结

| 任务 | 数据收集 | 训练 | 评估 | 状态 |
|------|---------|------|------|------|
| `open_box` | ✅ 100% | ✅ 可用 | ✅ 可用 | **完全可用** |
| `take_umbrella_out_of_umbrella_stand` | ⚠️ ~80% | ⚠️ 可用但效率低 | ⚠️ 带重试机制 | **部分可用** |
| `toilet_seat_up` | ❌ ~0% | ❌ 无法收集数据 | ❌ 已过滤 | **不可用** |
| `open_drawer` | ❌ ~0% | ❌ 无法收集数据 | ❌ 已过滤 | **不可用** |

## 建议

1. **当前阶段**：
   - 专注于`open_box`任务的训练和评估
   - 如果必须使用其他任务，优先考虑`take_umbrella_out_of_umbrella_stand`（但需要更多尝试）

2. **数据收集**：
   - 如果尝试收集`toilet_seat_up`或`open_drawer`的数据，需要准备大量时间
   - 建议先测试少量episode，确认成功率

3. **评估报告**：
   - 在报告结果时，明确说明只使用了部分任务进行评估
   - 说明CoppeliaSim版本限制

4. **未来改进**：
   - 考虑升级CoppeliaSim版本
   - 或寻找替代的仿真环境

## 相关文件

- `TASK_FAILURE_ANALYSIS.md` - 详细的失败分析
- `modular_policy/env/rlbench/factory.py` - 任务过滤逻辑
- `modular_policy/env/rlbench/gen_data.py` - 数据收集错误处理
- `modular_policy/env_runner/rlbench_runner.py` - 评估重试机制

