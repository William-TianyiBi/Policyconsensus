# Policy Consensus 硬件要求文档

本文档整理了 [Policy Consensus](https://policyconsensus.github.io/) 项目所需的硬件配置要求。

## 📋 目录

1. [训练硬件要求](#训练硬件要求)
2. [评估硬件要求](#评估硬件要求)
3. [真实机器人硬件要求](#真实机器人硬件要求)
4. [不同配置的硬件需求](#不同配置的硬件需求)
5. [性能参考](#性能参考)

---

## 🖥️ 训练硬件要求

### GPU（显卡）

**最低要求：**
- **显存**: 至少 **8GB** VRAM
- **类型**: NVIDIA GPU，支持 CUDA
- **数量**: 1 张显卡（单GPU训练）

**推荐配置：**
- **显存**: **10GB+** VRAM（如 RTX 3080/3090/4090）
- **数量**: 1-2 张显卡（支持多GPU训练）
- **型号示例**: 
  - RTX 3090 (24GB) - 推荐
  - RTX 4090 (24GB) - 推荐
  - RTX 3080 (10GB) - 可用
  - RTX 2080 (8GB) - 最低推荐

**实际使用情况：**
- 根据配置文件 `train_dp_unets_spec_rgb_pcd_dino.yaml`，训练时显存使用约 **6.8GB**（6823/8188MiB）
- Batch size 设置为 2 时，显存占用约 6.8GB，剩余约 1.3GB 可用空间

**多GPU支持：**
- 支持多GPU训练：`cuda:0,cuda:1`
- 默认使用单GPU：`cuda:0`

### CPU

**最低要求：**
- **核心数**: 4 核以上
- **用途**: 数据加载和处理

**推荐配置：**
- **核心数**: 8 核以上
- **配置说明**: 
  - 数据加载器使用 `num_workers: 4` 进行并行加载
  - 多核CPU可以显著加速数据预处理

### 内存（RAM）

**最低要求：**
- **容量**: **16GB** RAM

**推荐配置：**
- **容量**: **32GB+** RAM
- **配置说明**:
  - 数据集可以选择加载到内存（`load_to_memory: True`）或磁盘模式（`load_to_memory: False`）
  - 16GB RAM 时建议使用磁盘模式以降低内存占用
  - 内存模式可以加速训练，但需要更多RAM

### 存储

**最低要求：**
- **可用空间**: 至少 **50GB** 用于数据集和模型checkpoint

**推荐配置：**
- **可用空间**: **100GB+**
- **用途**:
  - 数据集存储（zarr格式）
  - 训练checkpoint保存
  - 评估结果和视频

---

## 🔍 评估硬件要求

### GPU

**最低要求：**
- **显存**: 至少 **8GB** VRAM
- **类型**: NVIDIA GPU，支持 CUDA

**推荐配置：**
- **显存**: **10GB+** VRAM
- **说明**: GPU用于加速推理，如果没有GPU可以使用CPU（但会很慢）

### CPU（可选）

- 如果没有GPU，可以使用CPU进行评估
- 评估时间会显著增加（可能慢10-100倍）

### 内存

- **最低**: 8GB RAM
- **推荐**: 16GB+ RAM

---

## 🤖 真实机器人硬件要求

### 必需硬件

1. **UR5e 机械臂**
   - Universal Robots 协作机器人
   - 网络连接（默认IP: 192.168.0.2）

2. **夹爪（Gripper）**
   - Robotiq 或兼容的平行夹爪

3. **摄像头**
   - Intel RealSense D415 摄像头（多个）

4. **SpaceMouse**
   - 3D导航设备，用于遥操作演示

### 可选硬件（多模态操作）

5. **触觉传感器**
   - 2x FlexiTac 传感器
   - 每个手指 12×32 感应单元

### 网络

- 以太网连接到机器人（默认IP: 192.168.0.2）

---

## ⚙️ 不同配置的硬件需求

### 1. RGB Only 配置

**配置文件**: `train_dp_unet_rgb`

**硬件需求：**
- GPU: 8GB+ VRAM
- RAM: 16GB+
- Batch size: 32（默认）

**适用场景：**
- Open Box 任务
- 轻量级训练
- 快速测试

### 2. RGB + Point Cloud 配置

**配置文件**: `train_dp_unet_rgb_pcd`

**硬件需求：**
- GPU: 8GB+ VRAM
- RAM: 16GB+
- Batch size: 64（默认）

### 3. RGB + Point Cloud + DINO 配置

**配置文件**: `train_dp_unets_spec_rgb_pcd_dino`

**硬件需求：**
- GPU: **10GB+ VRAM**（推荐）
- RAM: 16GB+（建议32GB）
- Batch size: 2（当前配置，显存使用约6.8GB）

**说明：**
- 这是最复杂的配置，需要最多显存
- 包含多个模态编码器（RGB、点云、DINO）

### 4. RGB + Tactile 配置（真实机器人）

**配置文件**: `train_dp_unets_spec_rgb_tactile`

**硬件需求：**
- GPU: 8GB+ VRAM
- RAM: 16GB+
- Batch size: 32（默认）

---

## ⏱️ 性能参考

### 训练时间（1001 epochs，200 episodes）

| GPU型号 | 显存 | 预计训练时间 |
|---------|------|-------------|
| RTX 3090 | 24GB | 6-12 小时 |
| RTX 4090 | 24GB | 6-12 小时 |
| RTX 3080 | 10GB | 8-15 小时 |
| RTX 2080 | 8GB | 12-24 小时 |
| CPU | - | 不推荐（可能需要数天） |

**注意：**
- 训练时间取决于数据集大小、模型配置和硬件性能
- 快速测试（100 epochs）通常需要 1-2 小时

### 评估时间

- **200 episodes 评估**: 约 30-60 分钟（取决于硬件）
- **50 episodes 评估**: 约 10-20 分钟

---

## 📊 配置文件中的硬件设置

### 典型配置示例

```yaml
# train_dp_unets_spec_rgb_pcd_dino.yaml
dataloader:
  batch_size: 2  # 显存使用约6.8GB/8.2GB
  num_workers: 4  # CPU并行加载
  pin_memory: True  # 加速CPU到GPU传输

training:
  device: "cuda:0"  # 单GPU
  # device: "cuda:0,cuda:1"  # 多GPU
```

### 内存优化选项

```yaml
# task/rlbench/mt4.yaml
dataset:
  load_to_memory: False  # 16GB RAM时使用磁盘模式
  # load_to_memory: True  # 32GB+ RAM时使用内存模式
```

---

## 🔧 硬件问题排查

### GPU内存不足

**症状**: `RuntimeError: CUDA out of memory`

**解决方案：**
1. 减少 batch size（在配置文件中修改）
2. 减少演示数据数量
3. 使用 `load_to_memory: False`（磁盘模式）
4. 关闭 EMA（`use_ema: False`）
5. 使用CPU训练（不推荐，非常慢）

### CPU/内存不足

**症状**: 数据加载慢，系统卡顿

**解决方案：**
1. 减少 `num_workers`（如从4改为2）
2. 使用磁盘模式而非内存模式
3. 增加系统RAM

---

## 📝 总结

### 最低配置（可运行）

- **GPU**: 8GB VRAM（NVIDIA）
- **CPU**: 4 核
- **RAM**: 16GB
- **存储**: 50GB

### 推荐配置（最佳体验）

- **GPU**: 10GB+ VRAM（RTX 3080/3090/4090）
- **CPU**: 8 核以上
- **RAM**: 32GB
- **存储**: 100GB+

### 高性能配置（大规模训练）

- **GPU**: 24GB VRAM（RTX 3090/4090），多GPU支持
- **CPU**: 16 核以上
- **RAM**: 64GB+
- **存储**: 500GB+ SSD

---

## 📚 相关文档

- [README.md](README.md) - 项目主文档
- [TRAINING_GUIDE_CN.md](TRAINING_GUIDE_CN.md) - 详细训练指南
- [real_world.md](real_world.md) - 真实机器人操作指南
- [项目主页](https://policyconsensus.github.io/) - 官方项目页面

---

**最后更新**: 2026-01-05

