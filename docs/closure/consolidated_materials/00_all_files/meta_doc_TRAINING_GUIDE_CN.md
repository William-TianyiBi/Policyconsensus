# 详细训练指南 - 逐步操作手册

本指南将带您完成从环境准备到模型训练的完整流程。

---

## 📋 目录

1. [环境检查](#1-环境检查)
2. [数据集准备](#2-数据集准备)
3. [训练前验证](#3-训练前验证)
4. [开始训练](#4-开始训练)
5. [监控训练进度](#5-监控训练进度)
6. [训练后评估](#6-训练后评估)
7. [常见问题排查](#7-常见问题排查)

---

## 1. 环境检查

### 步骤 1.1: 检查 Conda 环境

```bash
# 检查 conda 是否可用
conda --version

# 检查 policy-consensus 环境是否存在
conda env list | grep policy-consensus

# 如果环境不存在，需要先创建（见步骤 1.2）
```

### 步骤 1.2: 激活 Conda 环境

```bash
# 激活环境
conda activate policy-consensus

# 验证 Python 版本（应该是 3.9）
python --version

# 验证关键包是否安装
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

**预期输出：**
- Python 3.9.x
- PyTorch 版本信息
- CUDA available: True（如果使用 GPU）

### 步骤 1.3: 检查 GPU 可用性

```bash
# 检查 GPU
nvidia-smi

# 或在 Python 中检查
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}'); print(f'GPU name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"
```

**预期输出：**
- 显示 GPU 信息（型号、显存等）
- GPU count: 1 或更多

### 步骤 1.4: 检查环境变量

```bash
# 检查关键环境变量
echo "COPPELIASIM_ROOT: $COPPELIASIM_ROOT"
echo "LD_LIBRARY_PATH: $LD_LIBRARY_PATH"
echo "MUJOCO_GL: $MUJOCO_GL"

# 如果环境变量未设置，需要加载
source ~/.bashrc
```

**预期输出：**
- COPPELIASIM_ROOT 应该指向 CoppeliaSim 安装目录
- LD_LIBRARY_PATH 应该包含必要的库路径

### 步骤 1.5: 检查项目安装

```bash
# 确保在项目根目录
cd /home/lksjoif/policyconsensus

# 检查项目是否正确安装
python -c "import modular_policy; print('✅ modular_policy 已安装')"
```

---

## 2. 数据集准备

### 步骤 2.1: 检查数据集是否存在

```bash
# 检查数据集目录
ls -lh data/rlbench/mt4_expert_200.zarr/

# 如果目录不存在，需要下载或生成数据集
```

### 步骤 2.2: 选项 A - 下载预收集的数据集（推荐）

```bash
# 创建数据目录
mkdir -p data/rlbench

# 下载数据集（如果还没有下载）
cd /home/lksjoif/policyconsensus
if [ ! -d "data/rlbench/mt4_expert_200.zarr" ]; then
    echo "正在下载数据集..."
    wget https://huggingface.co/datasets/haonan-chen/policy-consensus/resolve/main/mt4_expert_200.zarr.tar.gz -O mt4_expert_200.zarr.tar.gz
    
    # 解压数据集
    tar -xzf mt4_expert_200.zarr.tar.gz -C data/rlbench/
    
    # 清理压缩文件（可选）
    # rm mt4_expert_200.zarr.tar.gz
fi

# 验证数据集
ls -lh data/rlbench/mt4_expert_200.zarr/
```

**预期输出：**
- 数据集目录存在
- 目录中包含多个子目录和文件

### 步骤 2.3: 选项 B - 生成自己的数据集

```bash
# 激活环境
conda activate policy-consensus

# 生成数据集（这需要 CoppeliaSim 运行，可能需要较长时间）
python scripts/manip_data.py gen rlbench -t mt4 -c 200

# 这将在 data/rlbench/ 目录下生成数据集
```

**注意：** 生成数据集需要 CoppeliaSim 正常运行，可能需要较长时间。

### 步骤 2.4: 验证数据集

```bash
# 检查数据集结构
python scripts/inspect_and_replay_dataset.py data/rlbench/mt4_expert_200.zarr --inspect-only
```

**预期输出：**
- 显示数据集统计信息
- 显示 episode 数量、数据键等

---

## 3. 训练前验证

### 步骤 3.1: 检查训练脚本

```bash
# 检查训练脚本是否存在
ls -lh scripts/manip_policy.py

# 检查配置文件是否存在
ls -lh modular_policy/config/train_dp_unets_spec_rgb_pcd_dino.yaml
```

### 步骤 3.2: 测试数据集加载

```bash
# 快速测试数据集是否可以正常加载
python -c "
from modular_policy.dataset.rlbench_dataset import RlbenchDataset
from omegaconf import OmegaConf

# 创建测试配置
cfg = OmegaConf.create({
    'zarr_path': 'data/rlbench/mt4_expert_200.zarr',
    'obs_keys': ['camera_0_color', 'camera_0_depth', 'camera_0_pointcloud', 'robot_joint'],
    'action_keys': ['action'],
    'normalize_action': True,
    'normalize_obs': False,
})

try:
    dataset = RlbenchDataset(cfg)
    print(f'✅ 数据集加载成功！')
    print(f'   数据集大小: {len(dataset)}')
    print(f'   第一个样本键: {list(dataset[0].keys())}')
except Exception as e:
    print(f'❌ 数据集加载失败: {e}')
    raise
"
```

**预期输出：**
- ✅ 数据集加载成功！
- 显示数据集大小和样本键

### 步骤 3.3: 检查输出目录

```bash
# 创建输出目录（如果不存在）
mkdir -p output

# 检查磁盘空间（训练会产生大量 checkpoint）
df -h .
```

**建议：** 确保至少有 10GB 可用空间用于存储 checkpoints 和日志。

---

## 4. 开始训练

### 步骤 4.1: 使用改进的训练脚本（推荐）

```bash
# 确保在项目根目录
cd /home/lksjoif/policyconsensus

# 激活环境
conda activate policy-consensus

# 给脚本添加执行权限（如果还没有）
chmod +x start_training_improved.sh

# 运行训练（使用默认参数：1001 epochs, cuda:0）
./start_training_improved.sh

# 或者指定参数：./start_training_improved.sh [num_epochs] [device]
# 例如：./start_training_improved.sh 1001 cuda:0
```

**参数说明：**
- 第一个参数：训练轮数（默认：1001）
- 第二个参数：设备（默认：cuda:0）

### 步骤 4.2: 使用 Python 直接训练

```bash
# 激活环境
conda activate policy-consensus

# 设置环境变量（禁用 wandb，如果不想使用）
export WANDB_DISABLED=true

# 运行训练
python scripts/manip_policy.py \
    --config-name="train_dp_unets_spec_rgb_pcd_dino" \
    task=rlbench/mt4 \
    task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
    training.num_epochs=1001 \
    training.device="cuda:0"
```

### 步骤 4.3: 训练配置说明

**主要配置文件：** `modular_policy/config/train_dp_unets_spec_rgb_pcd_dino.yaml`

**关键参数：**
- `training.num_epochs`: 训练轮数（默认：1001）
- `training.device`: 运行设备（"cuda:0" 或 "cpu"）
- `training.batch_size`: 批次大小
- `training.learning_rate`: 学习率

**可用的训练配置：**
- `train_dp_unets_spec_rgb_pcd_dino` - 组合策略（RGB + PCD + DINO）⭐ 推荐
- `train_dp_unet_rgb_pcd_dino` - 特征拼接基线
- `train_dp_unet_rgb` - 仅 RGB 基线

---

## 5. 监控训练进度

### 步骤 5.1: 查看训练日志

训练过程中，日志会输出到终端。关键信息包括：
- Epoch 进度
- Loss 值
- 学习率
- Checkpoint 保存信息

### 步骤 5.2: 检查 Checkpoint 文件

```bash
# 训练过程中，checkpoint 会保存在 output/ 目录下
# 查看最新的 checkpoint
find output -name "*.ckpt" -type f -printf '%T@ %p\n' | sort -n | tail -5

# 查看训练输出目录结构
ls -lh output/*/checkpoints/ | tail -10
```

**Checkpoint 命名格式：**
- `latest.ckpt` - 最新的 checkpoint
- `ep-XXXX_sr-X.XXX.ckpt` - 特定 epoch 的 checkpoint（包含成功率）

### 步骤 5.3: 使用可视化工具（可选）

```bash
# 如果启用了 wandb，可以在浏览器中查看训练曲线
# 访问 https://wandb.ai 查看您的项目

# 或者使用本地可视化脚本
python scripts/visualize_training.py output/your_experiment_name/
```

### 步骤 5.4: 检查 GPU 使用情况

在另一个终端中运行：

```bash
# 实时监控 GPU 使用
watch -n 1 nvidia-smi

# 或者使用
nvidia-smi -l 1
```

**预期看到：**
- GPU 使用率 > 80%
- 显存使用情况
- 温度信息

---

## 6. 训练后评估

### 步骤 6.1: 找到训练好的 Checkpoint

```bash
# 查找最新的 checkpoint
LATEST_CKPT=$(find output -name "latest.ckpt" -type f -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2-)

echo "最新 checkpoint: $LATEST_CKPT"

# 或者列出所有 checkpoint
find output -name "*.ckpt" -type f | grep -v latest | sort
```

### 步骤 6.2: 运行评估

```bash
# 使用评估脚本（推荐，会自动处理 Xvfb）
./eval_coppeliasim.sh "$LATEST_CKPT" 200

# 或者直接使用 Python
conda activate policy-consensus
python scripts/eval_policy.py sim \
    -c "$LATEST_CKPT" \
    -o output/eval_results/$(date +%Y%m%d_%H%M%S) \
    -n 200 \
    -d cuda:0
```

**参数说明：**
- `-c`: checkpoint 路径
- `-o`: 输出目录
- `-n`: 评估的 episode 数量
- `-d`: 运行设备

### 步骤 6.3: 查看评估结果

```bash
# 查看评估日志
cat output/eval_results/*/eval_log.json | python -m json.tool

# 查看评估视频（如果有生成）
ls -lh output/eval_results/*/videos/
```

---

## 7. 常见问题排查

### 问题 1: Conda 环境激活失败

**症状：** `conda activate policy-consensus` 失败

**解决方案：**
```bash
# 初始化 conda
conda init bash
source ~/.bashrc

# 或者使用 conda run
conda run -n policy-consensus python --version
```

### 问题 2: 数据集不存在

**症状：** `数据集不存在: data/rlbench/mt4_expert_200.zarr`

**解决方案：**
```bash
# 按照步骤 2.2 下载数据集
# 或按照步骤 2.3 生成数据集
```

### 问题 3: CUDA 内存不足

**症状：** `RuntimeError: CUDA out of memory`

**解决方案：**
```bash
# 减小批次大小（在训练命令中添加）
python scripts/manip_policy.py \
    --config-name="train_dp_unets_spec_rgb_pcd_dino" \
    task=rlbench/mt4 \
    task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
    training.num_epochs=1001 \
    training.device="cuda:0" \
    dataloader.batch_size=8  # 减小批次大小（默认可能是 16 或 32）
```

### 问题 4: 训练中断后恢复

**症状：** 训练中途停止，想从 checkpoint 恢复

**解决方案：**
```bash
# 使用 resume_training.sh 脚本
./resume_training.sh

# 或手动指定 checkpoint
python scripts/manip_policy.py \
    --config-name="train_dp_unets_spec_rgb_pcd_dino" \
    task=rlbench/mt4 \
    task.dataset.zarr_path=data/rlbench/mt4_expert_200.zarr \
    training.num_epochs=1001 \
    training.device="cuda:0" \
    training.resume=true
```

### 问题 5: 评估时出现段错误

**症状：** 评估时出现 `Error: signal 11`

**解决方案：**
```bash
# 确保已安装 Xvfb
sudo apt-get install -y xvfb

# 使用修复后的 eval_coppeliasim.sh 脚本
# 它会自动处理虚拟显示
```

---

## 📝 快速参考命令

### 完整训练流程（一键）

```bash
# 1. 激活环境
conda activate policy-consensus
cd /home/lksjoif/policyconsensus

# 2. 检查数据集
ls data/rlbench/mt4_expert_200.zarr/ || echo "需要下载数据集"

# 3. 开始训练
./start_training_improved.sh 1001 cuda:0

# 4. 训练完成后评估
LATEST_CKPT=$(find output -name "latest.ckpt" -type f -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2-)
./eval_coppeliasim.sh "$LATEST_CKPT" 200
```

### 检查训练状态

```bash
# 查看最新的 checkpoint
find output -name "*.ckpt" -type f -printf '%T@ %p\n' | sort -n | tail -1

# 查看 GPU 使用
nvidia-smi

# 查看训练日志（如果使用 nohup）
tail -f nohup.out
```

---

## 🎯 训练时间估算

- **数据集大小：** 200 episodes (MT4)
- **训练轮数：** 1001 epochs
- **预计时间：** 
  - GPU (RTX 3090/4090): 约 6-12 小时
  - GPU (RTX 2080): 约 12-24 小时
  - CPU: 不推荐（可能需要数天）

---

## 📚 相关文档

- [README.md](README.md) - 项目主文档
- [real_world.md](real_world.md) - 真实机器人操作指南
- [FIX_COPPELIASIM_SEGFAULT.md](FIX_COPPELIASIM_SEGFAULT.md) - CoppeliaSim 问题修复

---

## 💡 提示

1. **首次训练建议：** 先用较少的 epoch（如 100）测试整个流程
2. **监控资源：** 定期检查 GPU 使用率和磁盘空间
3. **保存重要 checkpoint：** 定期备份重要的 checkpoint 文件
4. **使用 screen/tmux：** 对于长时间训练，建议使用 screen 或 tmux

```bash
# 使用 screen
screen -S training
# 在 screen 中运行训练
./start_training_improved.sh
# 按 Ctrl+A 然后 D 来 detach
# 使用 screen -r training 重新连接
```

---

祝您训练顺利！🚀

