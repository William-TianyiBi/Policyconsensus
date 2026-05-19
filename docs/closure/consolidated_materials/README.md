# 结题材料集中归档

本目录将原先分散在 `docs/closure`、`archive`、`figures`、`paper_figures`、`video` 的结题相关材料集中到一个文件夹中，再按用途做详细分类。

这次整理采用“集中副本 + 保留原始位置”的方式：

- 方便从一个入口统一查看材料
- 不破坏原有路径和历史引用
- 每一类目录都保留原始证据和解释性材料

## 目录结构

- [`00_all_files/`](./00_all_files/README.md)
  - 把结题相关文件再平铺汇总到同一个文件夹
  - 文件名带前缀，适合直接“一把抓”浏览

- [`01_training_errors/`](./01_training_errors/README.md)
  - 训练和评估阶段的报错、卡顿、环境兼容性问题
  - 包含 RLBench / PyRep / CoppeliaSim / Xvfb / 路径规划失败相关材料

- [`02_final_results/`](./02_final_results/README.md)
  - 最终结果、结论图表、评估视频、结果说明
  - 适合作为结题展示和对外口径主入口

- [`03_training_metadata/`](./03_training_metadata/README.md)
  - 训练配置、训练日志、loss 曲线、成功率曲线、硬件与环境说明
  - 适合作为过程证据和附录材料

## 推荐阅读顺序

1. 如果只是想把文件都放在一起，先看 [`00_all_files/`](./00_all_files/README.md)
2. 如果要按结题逻辑阅读，先看 [`02_final_results/`](./02_final_results/README.md)
3. 再看 [`03_training_metadata/`](./03_training_metadata/README.md)
4. 最后看 [`01_training_errors/`](./01_training_errors/README.md)

## 说明

- 本目录中的文件大多是从原位置复制过来的归档副本，不是新的实验产物。
- 对于需要继续编辑的核心原稿，仍建议优先编辑原始文件。
- 如果后续决定彻底切换到这个集中目录，再做原路径引用收敛会更稳妥。
