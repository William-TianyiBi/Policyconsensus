# MT4任务路径规划失败分析报告

## 问题概述

在使用CoppeliaSim 4.1.0进行RLBench评估时，MT4任务组中的部分任务在路径规划API调用时失败，错误信息为：
```
RuntimeError: The call failed on the V-REP side. Return value: -1
```

## 失败原因分析

### 1. 根本原因
- **路径规划验证失败**：RLBench在任务初始化时会调用`task.validate()`方法，该方法会尝试计算所有waypoint的路径
- **CoppeliaSim API限制**：CoppeliaSim 4.1.0的路径规划API（基于OMPL库）在某些复杂场景下无法找到可行路径
- **随机初始化影响**：某些任务的物体初始位置是随机的，某些随机配置可能导致waypoint不可达

### 2. 失败任务分类

#### 完全失败的任务（0%成功率）
- `toilet_seat_up`：路径规划API始终失败
- `open_drawer`：路径规划API始终失败

**原因**：这些任务的waypoint配置在CoppeliaSim 4.1.0上存在兼容性问题，可能是：
  - 任务定义的waypoint在某些配置下物理上不可达
  - CoppeliaSim 4.1.0的路径规划算法无法处理这些任务的复杂度

#### 间歇性失败的任务（~80%成功率）
- `take_umbrella_out_of_umbrella_stand`：大部分情况下可以成功，但约20%的随机初始化会导致失败

**原因**：随机初始化的物体位置导致某些waypoint在特定配置下不可达

#### 完全成功的任务（100%成功率）
- `open_box`：所有测试均成功

## 解决方案

### 1. 任务过滤机制
在`modular_policy/env/rlbench/factory.py`中实现了自动过滤：
- 完全失败的任务会被自动过滤掉
- 间歇性失败的任务保留，但添加重试机制

### 2. 重试机制
在`modular_policy/env_runner/rlbench_runner.py`中为间歇性失败的任务添加了重试：
- 最多重试3次
- 每次重试使用不同的seed，改变随机初始化
- 如果3次重试都失败，才抛出错误

### 3. 训练数据收集
在`modular_policy/env/rlbench/gen_data.py`中已有错误处理：
- 如果任务失败，会跳过该episode并继续
- 这确保了训练数据收集的鲁棒性

## 当前状态

### 可用任务
- `open_box`：100%可用
- `take_umbrella_out_of_umbrella_stand`：~80%可用（带重试机制）

### 已过滤任务
- `toilet_seat_up`：已过滤
- `open_drawer`：已过滤

## 训练影响

### 训练数据
- 训练数据集`data/rlbench/mt4_expert_200.zarr`包含200个episodes
- 如果训练时使用了所有4个任务，数据集可能包含这些任务的数据
- 但由于数据收集时有错误处理，失败的任务episode会被跳过

### 评估影响
- 评估时只能使用可用的任务（`open_box`和`take_umbrella_out_of_umbrella_stand`）
- 如果指定50个episodes，会在这两个任务之间分配
- `take_umbrella_out_of_umbrella_stand`的失败率约为20%，但重试机制会提高成功率

## 长期解决方案

### 1. 升级CoppeliaSim
- 考虑升级到更新的CoppeliaSim版本（如果可用）
- 新版本可能修复了路径规划API的兼容性问题

### 2. 修改任务定义
- 检查RLBench任务定义，看是否可以调整waypoint配置
- 可能需要降低某些任务的复杂度

### 3. 禁用验证（不推荐）
- 可以尝试禁用任务验证，但这可能导致其他问题
- 不推荐，因为验证确保了任务的可行性

## 使用建议

1. **评估时**：使用当前配置，系统会自动过滤失败任务并使用重试机制
2. **训练时**：如果重新收集数据，失败的任务episode会被自动跳过
3. **报告结果时**：注意说明只使用了部分任务进行评估

## 代码修改位置

1. `modular_policy/env/rlbench/factory.py`：任务过滤逻辑
2. `modular_policy/env_runner/rlbench_runner.py`：重试机制
3. `modular_policy/env/rlbench/env.py`：错误处理和报告

