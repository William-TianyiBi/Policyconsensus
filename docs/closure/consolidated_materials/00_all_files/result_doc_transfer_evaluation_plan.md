# 剩余任务迁移评估方案

## 背景

当前仓库中，适合作为跨任务迁移评估基座的代表性 checkpoint 为：

- [`output/ep-0600_sr-0.750.ckpt`](/home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt)

该 checkpoint 对应的是：

- `rb-mt4`
- `train_spec_rgb_pcd`
- 观测包含 `RGB + fused_pointcloud + fused_dino + robot_state`

它不是 `open_box RGB-only` 单任务模型，因此在结题材料中不应用它去替代单任务结果线，而应作为“剩余任务迁移评估”的主基座。

## 迁移潜力分析

## 1. 共享动作空间

以下任务共享同一机械臂控制接口与相近执行原语：

- `open_box`
- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

它们都使用：

- 相同的 `9` 维动作空间
- 相似的相机布局
- 相近的机器人状态接口

因此模型在动作输出层面具备天然迁移基础。

## 2. 共享操作结构

这些任务都可以视为“对铰接或可开合对象执行接触式操作”：

- 需要先接近目标
- 再建立合理接触
- 然后沿着受约束方向施加动作

从视觉和动作结构上看，它们共享大量几何先验与末端操作原语。

## 3. Policy Consensus 的结构优势

`dp_unets_spec` 不是单个黑盒模型，而是：

- 保留模态专家
- 保留权重预测器
- 在扩散去噪过程逐步整合不同模态的决策方向

这意味着迁移时可以优先调整：

- 模态权重分配
- 观测编码部分

而不必从头学习整套动作动力学。

## 4. 仓库实现已经支持小样本适配

仓库中的 `dp_unets_spec.py` 已提供：

- `adapt('weight_predictor')`
- `adapt('weight_predictor+obs_encoder')`

因此“冻结专家、少量微调路由/编码器”的迁移路线，不只是理论想法，而是与当前代码实现直接对齐。

## 评估流程

## 阶段 0：可初始化性审计

目标：

- 不急于先看成功率
- 先看任务能否稳定初始化

建议对以下任务各运行 `5` 个 episode：

- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

记录指标：

- 初始化成功次数
- 初始化失败次数
- 路径规划 API 失败次数

输出表格：

| 任务 | episode 数 | 初始化成功率 | 路径规划失败率 | 备注 |
|------|------------|--------------|----------------|------|

## 阶段 1：零样本迁移评估

对于能稳定初始化的任务，执行零样本评估。

建议样本规模：

- 初步评估：`20` episodes
- 稳定后扩展：`50` episodes

记录指标：

- 成功率
- 失败类型
- 平均 expert 权重
- 代表性视频

建议结果表：

| 任务 | 初始化可行性 | 零样本成功率 | 主要失败类型 | 备注 |
|------|--------------|--------------|--------------|------|

## 阶段 2：小样本微调

如果零样本效果不足，则进入小样本微调阶段。

### 路线 A：仅微调权重预测器

思路：

- 冻结扩散专家
- 冻结或尽量少动编码主干
- 只调整 expert 路由逻辑

适用场景：

- 目标任务与已有任务几何结构接近
- 主要问题是“模态权重分配不对”

### 路线 B：微调权重预测器 + 观测编码器

思路：

- 冻结扩散专家
- 微调路由器和观测编码器

适用场景：

- 零样本阶段已经具备一定能力
- 但感知表征与目标任务之间存在明显分布偏移

### 样本量建议

固定三档：

- `10 demos`
- `20 demos`
- `50 demos`

建议输出对比表：

| 任务 | 零样本 | 10 demos | 20 demos | 50 demos | 是否仍被环境阻塞 |
|------|--------|----------|----------|----------|------------------|

## 推荐命令模板

## 1. 单任务零样本评估

```bash
conda activate policy-consensus
export COPPELIASIM_ROOT="$HOME/.coppeliasim.bak"
export LD_LIBRARY_PATH="$COPPELIASIM_ROOT:$LD_LIBRARY_PATH"
export QT_QPA_PLATFORM_PLUGIN_PATH="$COPPELIASIM_ROOT"
export PARALLEL_RLBENCH=0

python archive/scripts/eval_single_task.py \
  -c /home/lksjoif/policyconsensus/output/ep-0600_sr-0.750.ckpt \
  -t open_drawer \
  -n 5 \
  -d cuda:0
```

将 `-t` 分别替换为：

- `open_drawer`
- `take_umbrella_out_of_umbrella_stand`
- `toilet_seat_up`

## 2. 推荐评估顺序

建议顺序为：

1. `take_umbrella_out_of_umbrella_stand`
2. `open_drawer`
3. `toilet_seat_up`

理由：

- 从现有历史分析看，`take_umbrella_out_of_umbrella_stand` 比后两者更有可能部分可用
- 这样更容易先拿到一组可解释的迁移结果

## 结果解释原则

结题中必须把失败分成两类：

### 1. 模型可迁移但环境阻塞

特征：

- 初始化频繁失败
- `Return value: -1` 比例高
- 无法形成有效成功率统计

结论：

- 不能据此否定模型迁移潜力
- 应归因为仿真器与任务初始化兼容性问题

### 2. 模型可迁移且可完成评估

特征：

- 可以稳定初始化
- 能够形成零样本或小样本评估结果

结论：

- 可以直接讨论模型泛化与适配效率

## 结题阶段建议口径

建议在报告中使用以下结论框架：

- `open_box` 已完成单任务训练与配置归档
- `ep-0600_sr-0.750.ckpt` 作为 MT4 组合策略 checkpoint，具备跨任务评估价值
- 基于共享动作空间、共享相机布局和相似操作结构，剩余任务存在直接评估或少量微调即可覆盖的潜力
- 当前最大的约束来自 `CoppeliaSim 4.1.0 + RLBench` 的初始化兼容性，而不是 Policy Consensus 结构本身的迁移能力缺失
