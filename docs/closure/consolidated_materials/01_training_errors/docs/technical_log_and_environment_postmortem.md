# 训练与评估故障统一复盘（MT4）

## 文档目的

本文档统一合并以下 5 份历史文档，作为唯一保留版本：

- `TASK_FAILURE_ANALYSIS.md`
- `SOLUTION_FOR_EVAL_ERROR.md`
- `technical_log_and_environment_postmortem.md`
- `TRAINING_HANG_ANALYSIS.md`
- `WHY_TASKS_CANNOT_TRAIN.md`

目标是保留有效信息、去重口径、降低维护成本。

## 一、核心结论（先看这个）

1. 当前主要阻塞不是策略结构本身，而是 `CoppeliaSim 4.1.0 + RLBench` 在部分任务上的初始化兼容性与路径规划可达性问题。
2. `Return value: -1` 代表仿真器侧路径规划 API 失败，常见于任务初始化 `task.validate()`。
3. 失败模式有两类：
   - 快速失败（抛异常，可重试）
   - 调用卡住（hang，无超时时会一直等待，重试机制无法触发）
4. `open_box` 可稳定训练/评估；`toilet_seat_up`、`open_drawer` 在当前环境下基本不可用；`take_umbrella_out_of_umbrella_stand` 部分可用。
5. 结题阶段应优先稳定复现，统一使用非并行评估（`PARALLEL_RLBENCH=0`）。

## 二、时间线摘要

- `2025-12-13`：MT4 M1 早期训练工件沉淀。
- `2026-01-04`：单任务训练配置落地。
- `2026-01-15`：MT4 M2 路线继续实验。
- `2026-01-21`：出现 N200 级训练工件。
- `2026-02-08` 至 `2026-02-09`：基于 `ep-0600_sr-0.750.ckpt` 多次评估，产出部分视频，但部分目录日志不完整。
- `2026-02-11`：进入工程复盘与归档阶段。

## 三、问题分层与根因

### 1) PyRep / CoppeliaSim 库加载链路问题

症状：
- RLBench 初始化即失败。
- Python 可 import，但仿真器启动失败。

高频根因：
- `COPPELIASIM_ROOT` 路径错误。
- `LD_LIBRARY_PATH` 未包含仿真器目录。
- `QT_QPA_PLATFORM_PLUGIN_PATH` 未正确设置。

建议基线：

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
```

### 2) X-server / OpenGL 问题

症状：
- `DISPLAY` 不可用。
- 无头环境下 OpenGL 初始化异常。

根因：
- 仿真运行依赖显示服务器和图形上下文，不是纯 Python 逻辑问题。

工程策略：
- 优先使用稳定图形会话或 Xvfb。
- 评估统一走非并行模式，减少资源争用和定位复杂度。

### 3) 路径规划 API 失败（`Return value: -1`）

典型错误：

```text
RuntimeError: The call failed on the V-REP side. Return value: -1
```

触发机制：
- 初始化时 `task.validate()` 调用路径规划（OMPL）。
- 在复杂 waypoint 或不利随机初始状态下，API 可能失败。

### 4) 路径规划 hang 导致“重试卡死”

关键点：
- 重试机制只能处理“抛异常”的失败。
- 若底层 API 卡住不返回，流程会停在 `reset()/validate()`，不会进入 `except`，看起来像训练或评估卡死。

## 四、任务可用性结论（当前环境口径）

| 任务 | 可用性 | 主要问题 | 结论 |
|---|---|---|---|
| `open_box` | 高 | 无明显初始化阻塞 | 可稳定训练与评估 |
| `take_umbrella_out_of_umbrella_stand` | 中 | 部分随机初始化下路径不可达 | 可用但需重试 |
| `toilet_seat_up` | 低 | 路径规划常失败或卡住 | 当前环境下不建议使用 |
| `open_drawer` | 低 | 路径规划常失败或卡住 | 当前环境下不建议使用 |

## 五、对训练、数据收集、评估的影响

### 1) 数据收集

- 失败任务会显著拉低采集效率。
- `gen_data.py` 的异常处理可以跳过失败 episode，但无法解决 hang 型失败。

### 2) 训练阶段

- 若训练任务集合包含高失败任务，可能出现“长期无进展/卡住”。
- 已有可用 checkpoint（如 `ep-0600_sr-0.750.ckpt`）说明在可用任务子集下训练是可完成的。

### 3) 评估阶段

- 并行评估会放大不稳定性，常见“有视频无完整日志”。
- 单任务评估更容易定位问题。

## 六、已落地修复与现有策略

1. 任务过滤：在任务选择层过滤高失败任务（避免不可用任务进入主流程）。
2. 重试机制：评估流程中增加重试并记录日志（对“快速失败”有效）。
3. 数据采集容错：失败 episode 跳过继续。
4. 统一非并行评估：

```bash
export PARALLEL_RLBENCH=0
```

## 七、推荐操作流程（评估前）

### 1) 先重启仿真器进程

```bash
pkill -9 coppeliaSim
pkill -9 CoppeliaSim
sleep 5
```

### 2) 使用稳定环境变量基线

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0
```

### 3) 先小样本，再放大

- 先跑 5 到 10 个 episode 做初始化审计。
- 稳定后再扩到 50 到 200。

### 4) 单任务优先（更稳）

```bash
python scripts/eval_single_task.py \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -t open_box \
  -n 200 \
  -d cuda:0 \
  --max_retries 5
```

## 八、训练卡顿专项结论

训练或评估“卡住”与下列链路直接相关：

- 任务初始化 -> `task.validate()` -> 路径规划 API

当 API hang 时，普通重试逻辑不会触发。要彻底治理，需要在任务初始化路径上增加超时控制或隔离执行机制（例如子进程或可中断超时策略）。

## 九、硬件迁移复盘

- 训练早期在消费级 GPU（如 `RTX 4070`）路径上存在稳定性/资源约束问题。
- 核心训练迁移到 `A100` 后，结果产出稳定性更好。
- 该问题属于训练资源与部署层问题，应与仿真兼容性问题分开表述。

## 十、局限性与后续方向

局限性：
- 当前结论建立在 `CoppeliaSim 4.1.0` 约束下。
- 未更换仿真器版本前，部分任务不可用结论仍成立。

后续方向：
1. 评估升级 CoppeliaSim 版本并验证 RLBench 兼容性。
2. 对高失败任务做 waypoint 可达性审计与任务定义调整。
3. 在环境层加入严格超时保护，减少 hang 风险。

## 附：保留的相关文档

- `EVAL_DIAGNOSIS_REPORT.md`
- `COPPELIASIM 问题.md`

