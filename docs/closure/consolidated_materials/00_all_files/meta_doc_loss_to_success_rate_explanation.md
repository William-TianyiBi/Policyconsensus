# Loss 和成功率的关系说明

## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）





## ❌ 重要结论：Loss 不能直接转换为成功率

**Loss（损失值）和成功率（Success Rate）是两个不同的指标，它们之间没有直接的数学转换关系。**

---

## 📊 两者的区别

### Loss（训练损失）
- **定义**: 模型预测动作与专家动作之间的差异
- **计算时机**: 训练过程中，每个batch/step
- **用途**: 指导模型优化，使预测更接近专家数据
- **特点**: 
  - 连续值（可以是任意实数）
  - 越小越好（理想情况下接近0）
  - 反映模型在训练数据上的拟合程度

### Success Rate（成功率）
- **定义**: 模型在环境中成功完成任务的episode比例
- **计算时机**: 评估过程中，运行完整的episode
- **用途**: 评估模型在实际任务中的表现
- **特点**:
  - 离散值（0.0 到 1.0 之间）
  - 越大越好（1.0 = 100%成功）
  - 反映模型在实际任务中的表现

---

## 🔍 代码中的实现

### 1. Loss的计算（训练时）

在训练过程中，loss是这样计算的：

```python
# 伪代码示例
predicted_action = model(observation)
loss = criterion(predicted_action, expert_action)  # 例如MSE loss
```

Loss反映的是：**模型预测的动作与专家动作的差异**

### 2. 成功率的计算（评估时）

在评估过程中，成功率是这样计算的：

```python
# 来自 modular_policy/env_runner/rlbench_runner.py

# 运行一个episode
for step in episode:
    action = policy.predict_action(observation)
    obs, reward, done, _, _ = env.step(action)
    
    # 检查是否成功（reward >= 1 表示成功）
    if reward >= 1:
        success = True

# 计算成功率
success_rate = sum(all_success) / len(all_success)
```

成功率反映的是：**模型在环境中成功完成任务的次数比例**

---

## 🔗 它们的关系

### 间接关系

虽然loss和成功率不能直接转换，但它们有间接关系：

1. **训练目标**: 
   - Loss低 → 模型预测更接近专家 → **通常**成功率更高
   - 但这不是绝对的！

2. **为什么不能直接转换？**
   - Loss是在**训练数据**上计算的
   - 成功率是在**实际环境**中测试的
   - 训练数据和实际环境可能有差异（分布偏移）
   - 模型可能过拟合训练数据，loss低但成功率不高

### 实际例子

```
情况1: Loss低，成功率也高 ✅
  - Loss: 0.01
  - Success Rate: 0.85 (85%)
  - 说明：模型训练良好，泛化能力好

情况2: Loss低，但成功率低 ⚠️
  - Loss: 0.01
  - Success Rate: 0.20 (20%)
  - 说明：可能过拟合，在训练数据上表现好，但实际任务表现差

情况3: Loss高，但成功率还可以 ⚠️
  - Loss: 0.10
  - Success Rate: 0.60 (60%)
  - 说明：虽然预测不够精确，但策略方向正确，能完成任务
```

---

## 📈 在你的项目中

### 训练流程

根据代码 `modular_policy/workspace/train_policy.py`：

```python
# 1. 训练阶段：计算loss
for batch in train_dataloader:
    loss = compute_loss(batch)
    optimizer.step()

# 2. 评估阶段：计算成功率
if epoch % rollout_every == 0:
    runner_log = env_runner.run(policy)
    success_rate = runner_log['mean_success_rate']
```

### Checkpoint命名

从配置文件可以看到，checkpoint的命名包含成功率：

```yaml
# config/train_dp_unets_spec_rgb_pcd_dino.yaml
format_str: 'ep-{epoch:04d}_sr-{mean_success_rate:.3f}.ckpt'
```

例如：`ep-0070_sr-0.140.ckpt` 表示：
- epoch 70
- 成功率 14.0%

**注意**: 这个成功率是通过实际运行评估得到的，不是从loss计算出来的！

---

## 💡 如何理解训练过程

### 训练时的指标

1. **Loss**: 每个epoch的平均训练损失
   ```bash
   train_loss: 0.05
   ```

2. **Validation Loss**: 验证集上的损失
   ```bash
   val_loss: 0.06
   ```

### 评估时的指标

1. **Success Rate**: 通过运行环境评估得到
   ```bash
   mean_success_rate: 0.14  # 14%成功率
   ```

### 监控训练

```bash
# 查看训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

你会看到：
- `train_loss`: 训练损失（连续值）
- `mean_success_rate`: 成功率（0-1之间）

---

## 🎯 总结

1. **Loss ≠ Success Rate**
   - Loss是训练指标（预测误差）
   - Success Rate是评估指标（任务完成率）

2. **没有直接转换公式**
   - 不能从loss值计算出成功率
   - 必须通过实际运行环境来评估成功率

3. **它们的关系**
   - Loss低通常意味着成功率可能更高
   - 但这不是绝对的，需要实际评估验证

4. **最佳实践**
   - 训练时关注loss下降
   - 定期评估获取真实的成功率
   - 根据成功率选择最佳checkpoint

---

## 📝 实际应用

### 选择最佳模型

不要只看loss，要看成功率：

```bash
# 查看所有checkpoint的成功率
ls -lh output/*/checkpoints/*.ckpt

# 文件名格式：ep-0070_sr-0.140.ckpt
# sr-0.140 表示成功率14.0%
```

### 训练建议

1. **监控两个指标**:
   - Loss（训练是否收敛）
   - Success Rate（实际表现如何）

2. **如果Loss低但Success Rate低**:
   - 可能过拟合
   - 需要更多数据或正则化

3. **如果Loss高但Success Rate还可以**:
   - 模型可能学到了关键策略
   - 可以继续训练优化细节

---

## 🔬 深入研究

如果你想了解loss和成功率的相关性，可以：

1. **绘制曲线**:
   ```python
   # 伪代码
   epochs = [10, 20, 30, ...]
   losses = [0.1, 0.08, 0.06, ...]
   success_rates = [0.05, 0.10, 0.14, ...]
   
   # 绘制双y轴图
   # 左轴：loss（下降趋势）
   # 右轴：success_rate（上升趋势）
   ```

2. **计算相关性**:
   ```python
   import numpy as np
   correlation = np.corrcoef(losses, success_rates)[0, 1]
   # 通常应该是负相关（loss下降，成功率上升）
   ```

3. **分析异常**:
   - 找出loss低但成功率低的epoch
   - 分析可能的原因（过拟合、数据问题等）
















