# Epoch600 汇报素材与内容扩展指南

## 目标

用于支持 `epoch600` 主题 PPT（训练过程 + 评估流程），并补充“正逆运动学与控制建模”内容。

## 建议页序与素材来源（10页）

### 1. 研究目标与问题定义（含控制建模）

可放内容：
- 任务目标：`open_box` 行为策略学习与评估
- 控制目标：从观测到 9 维动作（7关节 + 2夹爪）
- 建模目标：把视觉-状态输入映射到可执行的关节/末端控制序列

素材来源：
- `docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md`
- `docs/closure/consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md`

可丰富点（建议新增一张自绘图）：
- 画“观测 -> 策略 -> 动作 -> 机器人执行”的控制闭环框图

### 2. 方法框架（策略与输入）

可放内容：
- 7类输入：`front_rgb/wrist_rgb/overhead_rgb/fused_pointcloud/fused_dino/joint_positions/gripper_joint_positions`
- `dp_unets_spec + soft_gating` 的多专家融合

素材来源：
- `docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md`

配图建议：
- 用该文档内容画一张“多模态编码器 + 权重预测器 + 专家融合”的结构图

### 3. 训练设置与关键 checkpoint

可放内容：
- 代表 checkpoint：`output/ep-0600_sr-0.750.ckpt`
- 训练配置与时长口径

素材来源：
- `docs/closure/consolidated_materials/03_training_metadata/README.md`
- `docs/closure/consolidated_materials/03_training_metadata/docs/TRAINING_START_GUIDE.md`

可直接用图：
- `docs/closure/consolidated_materials/03_training_metadata/figures/paper/1_loss_curves.png`
- `docs/closure/consolidated_materials/03_training_metadata/figures/paper/2_success_rate.png`

### 4. 评估协议与标注口径

可放内容：
- 17 视频评估集
- 人工标注成功率定义：`16/17`
- 训练指标 `sr-0.750` 与视频人工成功率的区别

素材来源：
- `docs/closure/consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md`

### 5. 主结果（Epoch600）

可放内容：
- 总结条：`94.1% (16/17)`
- 成功/失败数对比

素材来源：
- `docs/closure/consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md`
- `docs/closure/consolidated_materials/02_final_results/figures/paper/loss_success_comparison.png`

### 6. 视频证据（成功样例）

视频素材目录：
- `docs/closure/consolidated_materials/02_final_results/videos/summary/`
- `01-0l5r6ehb.mp4` 到 `17-dtvdeath.mp4`

建议：
- 选 3 到 4 个成功视频截帧，展示关键阶段：接近 -> 接触 -> 完成

### 7. 失败样例与误差分析

可放内容：
- 1 个失败样例分析
- 失败阶段定位（感知误差 / 接近偏差 / 动作执行偏差）

素材来源：
- `docs/closure/consolidated_materials/02_final_results/videos/summary/`

### 8. 工程问题与鲁棒性（评估流程）

可放内容：
- RLBench / CoppeliaSim 路径规划失败（`Return value: -1`）
- 重试机制与非并行评估策略

素材来源：
- `docs/closure/consolidated_materials/01_training_errors/docs/technical_log_and_environment_postmortem.md`
- `modular_policy/env/rlbench/env.py`
- `modular_policy/env_runner/rlbench_runner.py`

### 9. 正逆运动学与控制建模（重点扩展页）

可放内容（建议公式+流程图）：
- 正运动学（FK）：由关节状态得到末端位姿（齐次变换链）
- 逆运动学/控制接口：策略输出如何映射为关节控制或末端控制
- 姿态参数化：`rotation_6d <-> axis_angle <-> matrix`

可引用代码证据：
- `modular_policy/env/rlbench/action_modes.py`
  - 关节动作与夹爪动作的联合控制接口
- `modular_policy/common/data_utils.py`
  - `_6d_axis_angle_to_homo`
  - `_homo_to_6d_axis_angle`
  - `eef_action_to_6d`
  - `policy_action_to_env_action`
- `scripts/replay_dataset.py`
  - `joint` / `eef` 两种控制模式执行路径

建议新增内容：
- 一页“数学补充”：
  - FK: \(T_{ee}=\prod_i T_i(q_i)\)
  - IK: \(q^*=\arg\min_q \|f(q)-x_d\|\)
- 一页“工程映射”：
  - policy 输出 -> `joint_actions/eef_actions` -> 环境执行

### 10. 结论与下一步

可放内容：
- epoch600 在 open_box 任务上的可展示结论
- 后续：更多 episode、跨任务迁移、日志一致性增强

素材来源：
- `docs/closure/consolidated_materials/02_final_results/docs/transfer_evaluation_plan.md`

## 可直接使用的图表路径清单

- 最终结果图（paper版）：
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/1_loss_curves.png`
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/2_success_rate.png`
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/3_multi_task_success.png`
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/4_ablation_study.png`
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/5_combined_dashboard.png`
  - `docs/closure/consolidated_materials/02_final_results/figures/paper/loss_success_comparison.png`

- 训练元数据图（paper版）：
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/1_loss_curves.png`
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/2_success_rate.png`
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/3_multi_task_success.png`
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/4_ablation_study.png`
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/5_combined_dashboard.png`
  - `docs/closure/consolidated_materials/03_training_metadata/figures/paper/loss_success_comparison.png`

- epoch600 视频：
  - `docs/closure/consolidated_materials/02_final_results/videos/summary/`

## 快速补图建议（用于PPT）

1. 从视频抽帧：每个视频抽 3 帧（初始/接触/完成）。
2. 自绘两张关键图：
   - 控制闭环图（观测-策略-动作-执行-反馈）
   - FK/IK 数学与工程接口映射图
3. 每页只保留一个主结论数字，减少文字负担。

