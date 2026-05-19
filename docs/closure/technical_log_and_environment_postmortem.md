# 技术日志与环境踩坑复盘

## 背景

本项目在结题阶段需要同时复盘两类问题：

- RLBench / PyRep / CoppeliaSim / X-server 等仿真环境问题
- 训练硬件从消费级 GPU 迁移到数据中心 GPU 的工程问题

当前所有复现命令的环境基线统一为：

```bash
conda activate policy-consensus
```

## 时间线

### 2025-12-13

- MT4 `M1` 早期训练与 checkpoint 迭代开始沉淀
- 形成多份 `train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50` 训练工件

### 2026-01-04

- `open_box RGB-only` 单任务训练配置落地
- 生成：
  - `output/20260104/184329_train_dp_unet_rgb_rb-open_box_N200/.hydra/config.yaml`

### 2026-01-15

- MT4 `M2` 路线继续实验
- 形成新的 `train_spec_rgb_pcd_rb-mt4_M2_soft_gating_N50` 工件

### 2026-01-21

- 出现 `N200` 级别训练工件，说明训练进入更完整阶段

### 2026-02-08 至 2026-02-09

- 使用 `ep-0600_sr-0.750.ckpt` 多次做评估尝试
- 生成了部分视频产物
- 但多数评估目录缺少完整 `eval_log.json`
- 说明评估阶段存在中断、环境不稳定或路径规划失败问题

### 2026-02-11

- 已有对 epoch 600 评估结果的阶段性整理报告
- 标志着项目从“跑实验”转入“工程复盘与归档”

## 一、症状与根因分析

## 1. PyRep / CoppeliaSim 加载失败

### 症状

- RLBench 初始化阶段直接报错
- Python 能 import 部分包，但在底层仿真器启动时失败
- 常见表现是动态库找不到，或 PyRep 无法正确连接仿真器

### 根因

这类问题通常不是 Python 逻辑错误，而是底层库加载链路没有对齐：

- `COPPELIASIM_ROOT` 未设置或指向错误目录
- `LD_LIBRARY_PATH` 未包含 CoppeliaSim 目录
- `QT_QPA_PLATFORM_PLUGIN_PATH` 未指向正确位置

### 解决方案

统一采用以下环境基线：

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
```

### 方法论总结

这一类问题的排查顺序应该是：

1. 先确认路径是否存在
2. 再确认动态库搜索路径是否包含仿真器目录
3. 最后检查 Qt 插件路径

这属于“库加载问题”，不应与 RLBench 任务逻辑问题混写。

## 2. X-server 与 OpenGL 问题

### 症状

- 远程环境中 `DISPLAY` 不可用
- 无头环境下 OpenGL 初始化异常
- 有时即使 `headless=True`，底层仍会对显示资源有依赖

### 根因

RLBench / CoppeliaSim / PyRep 的运行并不只是一个纯 Python 进程问题，底层仍涉及显示服务器和 OpenGL 上下文。

常见根因包括：

- `DISPLAY=:0` 在远程环境中不可用
- 服务器没有有效 X session
- 无头场景下图形上下文创建失败

### 解决方案

推荐两种思路：

- 有稳定图形会话时，显式验证当前 `DISPLAY`
- 无头评估时，优先采用 `Xvfb` 或更稳妥的非并行路径

结题文档中推荐的默认环境基线：

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0
```

### 方法论总结

这一类问题属于“显示服务器问题”，与库加载问题不同。正确做法是把两者分层排查，而不是把所有错误都笼统归因于 RLBench 本身。

## 3. `Return value: -1` 路径规划失败

### 症状

典型错误为：

```text
RuntimeError: The call failed on the V-REP side. Return value: -1
```

它集中出现在：

- `open_drawer`
- `toilet_seat_up`
- `take_umbrella_out_of_umbrella_stand`

### 根因

这个问题的本质不是“脚本偶发崩溃”，而是：

- RLBench 在任务初始化阶段会调用 `task.validate()`
- `task.validate()` 依赖 CoppeliaSim 4.1.0 的路径规划 / OMPL 能力
- 某些任务的 waypoint 或随机初始状态会导致路径规划 API 无法找到可行路径

因此该问题本质上是：

- 任务定义复杂度
- 仿真器版本兼容性
- 路径规划可达性

三者耦合后的结果。

### 解决方案

当前阶段的工程策略不是“硬修仿真器”，而是：

- 明确这是环境兼容性问题
- 对失败任务做可初始化性审计
- 在结题中区分“模型问题”和“环境阻塞问题”

### 方法论总结

这里要避免一个常见误区：

- 不能把所有失败都归因于模型能力不足

对于当前仓库，剩余任务的主要阻碍是：

- `CoppeliaSim 4.1.0 + RLBench` 初始化兼容性

而不是策略结构本身已经被证明无效。

## 4. 并行评估副作用

### 症状

- 评估中部分视频存在缓冲异常
- 有视频但无完整日志
- 并行环境下问题定位更困难

### 根因

并行 runner 虽然更快，但会带来：

- 多进程环境管理复杂度提高
- 视频缓冲与资源释放问题
- 在 RLBench 不稳定任务上放大初始化失败影响

### 解决方案

结题阶段统一采用：

```bash
export PARALLEL_RLBENCH=0
```

这会让 `RlbenchRunner` 切换到非并行 runner，降低吞吐，但显著提升可复现性和排障可解释性。

### 方法论总结

在结题阶段，稳定性优先于吞吐量。非并行评估不是性能优化方案，而是可复现性优化方案。

## 二、硬件迁移复盘

## 1. 问题背景

项目训练过程中使用过不同显卡环境。早期在消费级显卡上进行训练时，出现了一些训练稳定性、资源约束或环境兼容性问题。

已确认需要在结题材料中单列说明：

- `RTX 4070` 路线存在训练问题
- 为确保正式训练能够稳定完成，最终租用 `A100` 完成核心训练

## 2. 结题阶段建议表述

建议使用以下工程化表述：

- 训练早期曾尝试在 `RTX 4070` 环境中运行
- 由于训练稳定性、资源容量或环境兼容性方面存在问题，消费级显卡路线未作为最终结果交付环境
- 为保证正式训练与实验结果稳定复现，后续迁移到 `A100` 平台完成核心训练
- 这一过程体现了项目在工程实施中完成了从消费级 GPU 到数据中心 GPU 的训练迁移

## 3. 为什么要单独归类

这一类问题和 RLBench 初始化问题不同。

它属于：

- 训练资源问题
- 训练稳定性问题
- 工程部署与资源调度问题

不应与：

- `PyRep` 连接失败
- `DISPLAY` 异常
- `Return value: -1` 路径规划失败

放在同一类问题里混写。

## 三、复现建议

推荐采用以下最小稳定基线：

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0
```

评估时优先先跑小样本：

- 先做 `5` 个 episode 的初始化审计
- 再做 `20` 个 episode 的零样本评估
- 确认环境稳定后再扩大样本数

## 四、局限性

- 当前结论默认不升级 `CoppeliaSim`
- 仍沿用 `4.1.0` 的兼容性约束
- 因此结题报告中必须保留“环境阻塞”这一结论
- 当前目标是给出工程上自洽、可解释、可复现的归档版本，而不是在未更换仿真器版本的前提下强行宣称所有任务都可稳定运行
