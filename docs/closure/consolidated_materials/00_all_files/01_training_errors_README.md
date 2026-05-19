# 01 Training Errors

本目录集中保存训练和评估阶段的报错整理。

## 适合回答的问题

- 为什么某些任务无法训练或评估
- 为什么会出现 `Return value: -1`
- 为什么无头环境会出现 `signal 11`
- 为什么评估目录里有视频但缺少完整日志
- 为什么训练或重试流程会卡住

## 内容分类

- `docs/`
  - 原始分析文档和修复总结

- `summaries/`
  - 预留给后续压缩版摘要

## 建议先看

1. [`docs/technical_log_and_environment_postmortem.md`](./docs/technical_log_and_environment_postmortem.md)
2. [`docs/TASK_FAILURE_ANALYSIS.md`](./docs/TASK_FAILURE_ANALYSIS.md)
3. [`docs/API_CALL_FIX_SUMMARY.md`](./docs/API_CALL_FIX_SUMMARY.md)

## 当前最关键的问题线

- 环境层：
  - `COPPELIASIM_ROOT`、`LD_LIBRARY_PATH`、`QT_QPA_PLATFORM_PLUGIN_PATH`
  - X server / Xvfb / OpenGL 上下文

- 仿真兼容性层：
  - `CoppeliaSim 4.1.0 + RLBench` 初始化兼容性
  - 某些任务 waypoint 不可达导致路径规划失败

- 训练流程层：
  - 重试逻辑与卡顿
  - 并行评估导致排障复杂度上升

## 原始来源

- `docs/closure/technical_log_and_environment_postmortem.md`
- `archive/md/API_CALL_FIX_SUMMARY.md`
- `archive/md/FIX_COPPELIASIM_SEGFAULT.md`
- `archive/md/TASK_FAILURE_ANALYSIS.md`
- `archive/md/TRAINING_HANG_ANALYSIS.md`
- `archive/md/WHY_TASKS_CANNOT_TRAIN.md`
- `archive/md/SOLUTION_FOR_EVAL_ERROR.md`
- `archive/md/EVAL_DIAGNOSIS_REPORT.md`
