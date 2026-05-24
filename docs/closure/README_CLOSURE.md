# 结题材料总览

本目录是 `policyconsensus` 的结题入口，用于统一说明：

- 当前可复核的实验结果口径
- 训练与评估的工程复盘
- 后续迁移评估的执行路径

## 一、先看结论（统一口径）

当前结题口径统一为：

1. 代表性 checkpoint：`output/ep-0600_sr-0.750.ckpt`
2. `open_box` 评估展示基于 17 个视频
3. 视频级人工标注成功率：`16/17`（94.1%）
4. 评估输入描述统一为 7 类数据：
   - `front_rgb`
   - `wrist_rgb`
   - `overhead_rgb`
   - `fused_pointcloud`
   - `fused_dino`
   - `joint_positions`
   - `gripper_joint_positions`

## 二、文档导航

### 1) 集中归档主入口

- [consolidated_materials/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/README.md)
  - 结题材料统一归档目录
  - 已按“训练报错 / 最终结果 / 训练元数据”分层

### 2) 最终结果（建议优先阅读）

- [consolidated_materials/02_final_results/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/02_final_results/README.md)
- [EVAL_RESULTS_SUMMARY.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md)
  - 包含 `epoch600` 口径说明、`16/17` 成功率定义、17 视频清单
- [multimodal_assets_and_algorithm.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md)
  - 17 视频对应输入类型与融合策略说明

### 3) 训练与评估故障复盘

- [consolidated_materials/01_training_errors/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/01_training_errors/README.md)
- [technical_log_and_environment_postmortem.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/01_training_errors/docs/technical_log_and_environment_postmortem.md)
  - 已合并历史故障文档，统一了环境、路径规划、卡顿口径

### 4) 训练元数据与时长参数

- [consolidated_materials/03_training_metadata/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/03_training_metadata/README.md)
  - 包含 epoch/时长计算方法、bench 级估算逻辑、配置与日志证据

### 5) 迁移评估方案

- [transfer_evaluation_plan.md](/home/lksjoif/policyconsensus/docs/closure/transfer_evaluation_plan.md)
  - 以 `ep-0600_sr-0.750.ckpt` 为基座的剩余任务迁移评估流程

## 三、推荐阅读顺序

1. [consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/02_final_results/docs/EVAL_RESULTS_SUMMARY.md)
2. [consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/02_final_results/docs/multimodal_assets_and_algorithm.md)
3. [consolidated_materials/01_training_errors/docs/technical_log_and_environment_postmortem.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/01_training_errors/docs/technical_log_and_environment_postmortem.md)
4. [consolidated_materials/03_training_metadata/README.md](/home/lksjoif/policyconsensus/docs/closure/consolidated_materials/03_training_metadata/README.md)
5. [transfer_evaluation_plan.md](/home/lksjoif/policyconsensus/docs/closure/transfer_evaluation_plan.md)

## 四、使用说明

- 本目录下存在“原始文档”和“集中归档副本”两套路径。
- 对外汇报、结题答辩建议优先引用 `consolidated_materials/` 中的文档。
- 若后续继续更新口径，优先更新 `consolidated_materials` 对应文件，再回写本总览。

