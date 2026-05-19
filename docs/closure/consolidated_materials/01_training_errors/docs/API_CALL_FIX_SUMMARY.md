# API调用问题修复总结

## 问题描述

三个任务（`toilet_seat_up`、`open_drawer`、`take_umbrella_out_of_umbrella_stand`）在CoppeliaSim 4.1.0环境下调用路径规划API时可能失败，错误信息为：
```
RuntimeError: The call failed on the V-REP side. Return value: -1
```

## 修复内容

### 1. `modular_policy/env/rlbench/env.py`

#### `set_task` 方法
- **添加重试机制**：对于有问题的任务（`toilet_seat_up`、`open_drawer`、`take_umbrella_out_of_umbrella_stand`），最多重试3次
- **重试策略**：每次重试使用不同的seed（`seed + retry_count * 1000`），改变随机初始化，可能绕过路径规划失败
- **错误处理**：如果所有重试都失败，抛出包含重试次数的详细错误信息

#### `reset` 方法
- **添加重试机制**：与`set_task`相同的重试逻辑
- **重试策略**：每次重试使用不同的seed来改变随机初始化
- **错误处理**：提供详细的错误信息，包括重试次数

### 2. `modular_policy/env/rlbench/gen_data.py`

#### `worker` 函数（多进程数据收集）
- **`set_task`错误处理**：捕获路径规划API错误，跳过该任务并继续处理下一个
- **`generate_one_episode_data`错误处理**：除了原有的`'Could not collect demos'`错误，还处理路径规划API错误，跳过失败的episode

#### `uniprocess_core` 函数（单进程数据收集）
- **`set_task`错误处理**：捕获路径规划API错误，跳过该任务
- **`generate_one_episode_data`错误处理**：处理路径规划API错误，跳过失败的episode

## 重试机制说明

### 需要重试的任务
- `toilet_seat_up`：完全失败（0%成功率），但重试可能在某些随机初始化下成功
- `open_drawer`：完全失败（0%成功率），但重试可能在某些随机初始化下成功
- `take_umbrella_out_of_umbrella_stand`：间歇性失败（~80%成功率），重试可以提高成功率

### 重试参数
- **最大重试次数**：3次
- **重试间隔**：每次重试使用不同的seed（`seed + retry_count * 1000`）
- **重试条件**：仅当错误信息包含`"V-REP side"`或`"Return value: -1"`时重试

## 影响范围

### 改进的功能
1. **任务初始化**：`set_task`方法现在会自动重试，提高初始化成功率
2. **环境重置**：`reset`方法现在会自动重试，提高重置成功率
3. **数据收集**：数据收集脚本现在可以跳过路径规划API失败的任务/episode，继续处理其他任务

### 向后兼容性
- ✅ 对于没有问题的任务，行为不变（`max_retries = 1`）
- ✅ 错误信息格式保持一致，只是增加了重试次数信息
- ✅ 现有的错误处理逻辑仍然有效

## 使用建议

### 数据收集
当收集这些任务的数据时：
- 如果某个任务/episode失败，系统会自动跳过并继续
- 对于`take_umbrella_out_of_umbrella_stand`，重试机制可以提高成功率
- 对于`toilet_seat_up`和`open_drawer`，虽然重试可能帮助，但成功率仍然很低

### 评估
- 评估时，如果任务初始化失败，系统会自动重试
- 如果所有重试都失败，会抛出详细的错误信息

### 训练
- 训练时，如果数据集已经存在，训练可以正常进行
- 如果数据集收集时遇到问题，建议多次运行数据收集脚本

## 注意事项

1. **CoppeliaSim版本**：这些修复针对CoppeliaSim 4.1.0的已知问题
2. **性能影响**：重试机制会增加初始化时间，但提高了成功率
3. **随机性**：重试使用不同的seed，可能在某些随机初始化下成功

## 相关文件

- `modular_policy/env/rlbench/env.py`：环境类，包含`set_task`和`reset`方法
- `modular_policy/env/rlbench/gen_data.py`：数据收集脚本
- `modular_policy/env/rlbench/factory.py`：任务工厂，包含任务过滤逻辑
- `WHY_TASKS_CANNOT_TRAIN.md`：问题详细说明文档
- `TASK_FAILURE_ANALYSIS.md`：任务失败分析文档

