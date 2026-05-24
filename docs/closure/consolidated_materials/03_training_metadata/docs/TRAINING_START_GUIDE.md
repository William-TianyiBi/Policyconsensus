# Policy Consensus 完整训练启动指南

本文档提供完整的训练启动步骤、epoch数量配置和训练时间估算。

## 📋 目录

1. [快速开始](#快速开始)
2. [训练配置选择](#训练配置选择)
3. [Epoch数量建议](#epoch数量建议)
4. [训练时间估算](#训练时间估算)
5. [完整训练流程](#完整训练流程)
6. [不同场景的训练命令](#不同场景的训练命令)

---

## 🚀 快速开始

### 最简单的启动方式（Open Box任务）

```bash
# 1. 确保环境已激活
conda activate policy-consensus

# 2. 检查数据集是否存在
ls data/rlbench/open_box_expert_200.zarr

# 3. 如果不存在，生成数据集
python scripts/manip_data.py gen rlbench -t open_box -c 200

# 4. 启动训练（默认：200演示，1001 epochs，cuda:0）
./train_open_box.sh
```

### MT4多任务训练（完整配置）

```bash
# 1. 确保数据集存在
ls data/rlbench/mt4_expert_200.zarr

# 2. 如果不存在，生成数据集
python scripts/manip_data.py gen rlbench -t mt4 -c 200

# 3. 启动训练（默认：1001 epochs，cuda:0）
./start_training_improved.sh
```

---

## ⚙️ 训练配置选择

### 1. MT4混合策略任务模型（配置）（轻量级，推荐新手）

**配置文件**: `train_dp_unet_rgb`

**特点：**
- 仅使用RGB图像
- 训练速度快
- 显存需求低（8GB+）
- 适合Open Box等简单任务

**启动命令：**
```bash
./train_open_box.sh 200 1001 cuda:0
```

### 2. RGB + Point Cloud 配置

**配置文件**: `train_dp_unet_rgb_pcd`

**特点：**
- RGB + 点云数据
- 中等复杂度
- 显存需求：8GB+

**启动命令：**
```bash
python scripts/manip_policy.py \
  --config-name="train_dp_unet_rgb_pcd" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.num_epochs=1001 \
  training.device="cuda:0"
```

### 3. RGB + Point Cloud + DINO 配置（完整版，推荐）

**配置文件**: `train_dp_unets_spec_rgb_pcd_dino`

**特点：**
- 多模态：RGB + 点云 + DINO特征
- Policy Consensus架构
- 性能最佳
- 显存需求：10GB+（推荐）

**启动命令：**
```bash
./start_training_improved.sh 1001 cuda:0
```

或直接使用Python命令：
```bash
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.num_epochs=1001
```

---

## 📊 Epoch数量建议

### 标准训练配置

| 训练类型 | Epoch数量 | 适用场景 | 数据集大小 |
|---------|----------|---------|-----------|
| **快速测试** | 100-200 | 验证流程、调试 | 50 episodes |
| **标准训练** | **1001** | **生产环境推荐** | 200 episodes |
| **完整训练** | 2001+ | 追求最佳性能 | 500+ episodes |

### 不同配置的默认Epoch

| 配置文件 | 默认Epoch | 说明 |
|---------|---------|------|
| `train_dp_unets_spec_rgb_pcd_dino` | 500 | 快速版本配置 |
| `train_dp_unet_rgb` | 1001 | 标准配置 |
| `train_dp_unet_rgb_pcd` | 1001 | 标准配置 |
| 其他配置 | 1001 | 标准配置 |

**注意：** 配置文件中的默认值可能不同，但通常训练时指定 `training.num_epochs=1001` 作为标准。

---

## ⏱️ 训练时间估算

### 标准训练（1001 epochs，200 episodes）

| GPU型号 | 显存 | 预计训练时间 | 每小时Epoch数 |
|---------|------|------------|------------|
| **RTX 4090** | 24GB | **6-10 小时** | ~100-170 epochs/h |
| **RTX 3090** | 24GB | **6-12 小时** | ~80-170 epochs/h |
| **RTX 3080** | 10GB | **8-15 小时** | ~65-125 epochs/h |
| **RTX 2080** | 8GB | **12-24 小时** | ~40-80 epochs/h |

### 不同配置的训练时间对比

#### MT4混合策略任务模型（配置）（`train_dp_unet_rgb`）

| GPU型号 | 1001 epochs | 200 epochs | 100 epochs |
|---------|------------|-----------|-----------|
| RTX 3090/4090 | 4-8 小时 | 1-2 小时 | 30-60 分钟 |
| RTX 3080 | 6-12 小时 | 1.5-3 小时 | 45-90 分钟 |
| RTX 2080 | 10-20 小时 | 2-4 小时 | 1-2 小时 |

#### RGB + PCD + DINO 配置（`train_dp_unets_spec_rgb_pcd_dino`）

| GPU型号 | 1001 epochs | 500 epochs | 200 epochs |
|---------|------------|-----------|-----------|
| RTX 3090/4090 | 6-12 小时 | 3-6 小时 | 1.5-3 小时 |
| RTX 3080 | 8-15 小时 | 4-8 小时 | 2-4 小时 |
| RTX 2080 | 12-24 小时 | 6-12 小时 | 3-6 小时 |

### 快速测试时间（100-200 epochs）

| GPU型号 | 100 epochs | 200 epochs |
|---------|-----------|-----------|
| RTX 3090/4090 | 30-60 分钟 | 1-2 小时 |
| RTX 3080 | 45-90 分钟 | 1.5-3 小时 |
| RTX 2080 | 1-2 小时 | 2-4 小时 |

**注意：**
- 训练时间取决于数据集大小、batch size、模型复杂度
- 包含验证和checkpoint保存的时间
- 首次训练可能稍慢（需要初始化）

---

## 🔄 完整训练流程

### 步骤1: 环境准备

```bash
# 1. 激活conda环境
conda activate policy-consensus

# 2. 检查GPU可用性
nvidia-smi
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# 3. 检查数据集
ls data/rlbench/
```

### 步骤2: 数据集准备

#### 选项A: 使用预收集数据集（推荐）

```bash
# 下载MT4数据集
wget https://huggingface.co/datasets/haonan-chen/policy-consensus/resolve/main/mt4_expert_200.zarr.tar.gz -O mt4_expert_200.zarr.tar.gz
mkdir -p data/rlbench
tar -xzf mt4_expert_200.zarr.tar.gz -C data/rlbench/

# 验证数据集
python scripts/inspect_and_replay_dataset.py data/rlbench/mt4_expert_200.zarr --inspect-only
```

#### 选项B: 生成新数据集

```bash
# 生成MT4数据集（200 episodes）
python scripts/manip_data.py gen rlbench -t mt4 -c 200

# 或生成Open Box数据集
python scripts/manip_data.py gen rlbench -t open_box -c 200
```

### 步骤3: 启动训练

#### 方式1: 使用脚本（推荐）

```bash
# Open Box任务（MT4混合策略任务模型）
./train_open_box.sh 200 1001 cuda:0

# MT4多任务（RGB + PCD + DINO）
./start_training_improved.sh 1001 cuda:0
```

#### 方式2: 直接使用Python命令

```bash
# RGB + PCD + DINO（完整配置）
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.num_epochs=1001 \
  training.device="cuda:0"
```

### 步骤4: 监控训练进度

```bash
# 查看最新训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt

# 查看GPU使用情况
watch -n 1 nvidia-smi

# 查看训练曲线（如果有wandb）
# 或使用可视化脚本
python scripts/visualize_training.py output/[训练目录]/logs.json.txt
```

### 步骤5: 评估训练结果

```bash
# 查找最佳checkpoint
./find_best_checkpoint.sh

# 评估模型
python scripts/eval_policy.py sim \
  -c output/[训练目录]/checkpoints/ep-1000_sr-0.999.ckpt \
  -o output/eval_results/ \
  -n 200
```

---

## 🎯 不同场景的训练命令

### 场景1: 快速验证流程（100 epochs）

```bash
# Open Box快速测试
./train_open_box.sh 50 100 cuda:0

# 预计时间：30-60分钟（RTX 3090/4090）
```

### 场景2: 标准训练（1001 epochs，推荐）

```bash
# Open Box标准训练
./train_open_box.sh 200 1001 cuda:0

# MT4标准训练
./start_training_improved.sh 1001 cuda:0

# 预计时间：6-12小时（RTX 3090/4090）
```

### 场景3: 完整训练（2001 epochs）

```bash
# Open Box完整训练
./train_open_box.sh 200 2001 cuda:0

# MT4完整训练
./start_training_improved.sh 2001 cuda:0

# 预计时间：12-24小时（RTX 3090/4090）
```

### 场景4: 多GPU训练

```bash
# 使用2个GPU
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.num_epochs=1001 \
  training.device="cuda:0,cuda:1"
```

### 场景5: CPU训练（不推荐，仅用于测试）

```bash
# CPU训练（非常慢）
./train_open_box.sh 50 10 cpu

# 预计时间：可能需要数天
```

### 场景6: 自定义参数训练

```bash
# 自定义数据集大小和epoch
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.num_epochs=500 \
  training.num_demo=100 \
  training.device="cuda:0" \
  dataloader.batch_size=4
```

---

## 📈 训练进度监控

### 实时查看日志

```bash
# 查看最新训练日志
tail -f output/$(date +%Y%m%d)/*/logs.json.txt | grep -E "epoch|loss|success_rate"
```

### 检查Checkpoint

```bash
# 列出所有checkpoint
ls -lh output/$(date +%Y%m%d)/*/checkpoints/*.ckpt

# 查看checkpoint大小
du -sh output/$(date +%Y%m%d)/*/checkpoints/
```

### 估算剩余时间

训练日志中通常会显示：
- 当前epoch
- 每个epoch的耗时
- 可以据此估算剩余时间

**估算公式：**
```
剩余时间 = (总epoch数 - 当前epoch) × 平均每个epoch耗时
```

---

## 💡 训练建议

### 首次训练

1. **先做快速测试**（100 epochs）验证流程
2. **检查数据集**是否正确加载
3. **确认GPU**正常工作
4. **再开始标准训练**（1001 epochs）

### 生产环境训练

1. **使用标准配置**：1001 epochs，200 episodes
2. **使用完整配置**：RGB + PCD + DINO
3. **定期保存checkpoint**：每1-10个epoch保存一次
4. **监控资源使用**：GPU显存、系统内存

### 长时间训练

1. **使用screen/tmux**保持会话
2. **定期备份checkpoint**
3. **监控磁盘空间**
4. **设置自动重启**（如果可能）

```bash
# 使用screen
screen -S training
./start_training_improved.sh 1001 cuda:0
# 按 Ctrl+A 然后 D 分离会话

# 重新连接
screen -r training
```

---

## ⚠️ 常见问题

### 1. 训练中断怎么办？

```bash
# 使用resume脚本恢复
./resume_training.sh

# 或手动指定checkpoint
python scripts/manip_policy.py \
  --config-name="train_dp_unets_spec_rgb_pcd_dino" \
  task=rlbench/mt4 \
  task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
  training.resume=True \
  training.device="cuda:0"
```

### 2. GPU内存不足？

- 减少batch size（在配置文件中）
- 减少数据集大小
- 使用更简单的配置（MT4混合策略任务模型）

### 3. 训练太慢？

- 检查GPU使用率（应该>80%）
- 增加batch size（如果显存允许）
- 使用更快的GPU
- 减少验证频率

---

## 📝 总结

### 推荐配置（生产环境）

- **Epoch数量**: 1001
- **数据集大小**: 200 episodes
- **配置**: RGB + PCD + DINO
- **预计时间**: 6-12小时（RTX 3090/4090）

### 快速测试配置

- **Epoch数量**: 100-200
- **数据集大小**: 50 episodes
- **配置**: MT4混合策略任务模型
- **预计时间**: 30-60分钟（RTX 3090/4090）

### 启动命令（最简单）

```bash
# Open Box任务
./train_open_box.sh

# MT4多任务
./start_training_improved.sh
```

---

## 📚 相关文档

- [HARDWARE_REQUIREMENTS.md](HARDWARE_REQUIREMENTS.md) - 硬件要求
- [TRAINING_GUIDE_CN.md](TRAINING_GUIDE_CN.md) - 详细训练指南
- [README.md](README.md) - 项目主文档
- [项目主页](https://policyconsensus.github.io/) - 官方项目页面

---

**最后更新**: 2026-01-05

