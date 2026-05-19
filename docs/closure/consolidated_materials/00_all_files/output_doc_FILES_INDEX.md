# 评估数据文件索引

**更新时间**: 2026-02-11 11:57:55

---

## 📋 可用数据概览

### 视频数据
- **总视频数**: 17 个
- **总大小**: 6.08 MB
- **任务**: open_box
- **Epoch**: 600
- **格式**: MP4

### Checkpoint文件
- **文件**: `output/ep-0600_sr-0.750.ckpt`
- **大小**: 4.7 GB
- **成功率**: 0.750 (75%)

---

## 📄 生成的文本文件列表

### 1. 数据清单文件

#### `video_inventory.txt`
- **格式**: 纯文本
- **内容**: 详细的视频文件清单，包含每个视频的完整信息
- **用途**: 人工查看和阅读
- **大小**: ~6.4 KB

#### `video_inventory.csv`
- **格式**: CSV (逗号分隔值)
- **内容**: 视频文件清单，包含所有字段
- **用途**: 可用Excel、Google Sheets等打开，方便数据分析
- **大小**: ~4.5 KB
- **字段**: 序号,评估目录,任务,Epoch,文件名,完整路径,相对路径,大小(MB),大小(bytes),修改时间

#### `video_inventory.json`
- **格式**: JSON
- **内容**: 视频文件清单，结构化数据
- **用途**: 程序处理、数据分析脚本
- **大小**: ~7.5 KB
- **示例使用**:
  ```python
  import json
  with open('output/video_inventory.json', 'r') as f:
      videos = json.load(f)
  ```

#### `video_paths.txt`
- **格式**: 纯文本（每行一个路径）
- **内容**: 所有视频文件的完整路径列表
- **用途**: 批量处理、脚本输入
- **大小**: ~1.8 KB
- **示例使用**:
  ```bash
  while read path; do
      echo "Processing: $path"
  done < output/video_paths.txt
  ```

---

### 2. 参考和指南文件

#### `eval_quick_reference.txt`
- **格式**: 纯文本
- **内容**: 快速参考信息，包含评估目录概览和统计
- **用途**: 快速查看评估结果
- **大小**: ~1.6 KB

#### `DATA_USAGE_GUIDE.md`
- **格式**: Markdown
- **内容**: 完整的数据使用指南
- **用途**: 了解如何使用这些数据文件
- **大小**: ~2.4 KB
- **包含**:
  - 数据位置说明
  - 文件用途说明
  - 使用示例（Python、Bash）
  - 注意事项

#### `eval_statistics.txt`
- **格式**: 纯文本
- **内容**: 评估数据统计摘要
- **用途**: 快速了解数据统计信息
- **大小**: ~742 bytes
- **包含**:
  - 总体统计
  - 按评估目录统计
  - 按任务统计
  - 时间范围

---

### 3. 分析报告文件

#### `EPOCH_600_EVAL_SUMMARY.md`
- **格式**: Markdown
- **内容**: Epoch 600评估结果详细整理报告
- **用途**: 完整的评估结果分析
- **大小**: ~5.1 KB
- **包含**:
  - 总体统计
  - 评估目录详细信息
  - 文件保存位置
  - 问题分析
  - 建议

#### `epoch600_eval_analysis.txt`
- **格式**: 纯文本
- **内容**: Epoch 600评估结果详细分析
- **用途**: 详细的评估分析报告
- **大小**: ~7.4 KB
- **包含**:
  - 评估目录详细信息
  - 汇总统计
  - 按日期分组统计
  - 问题分析

#### `eval_summary_report.txt`
- **格式**: 纯文本
- **内容**: 评估结果综合报告
- **用途**: 综合评估报告
- **大小**: 较大
- **包含**:
  - Epoch统计
  - 所有评估结果汇总
  - 文件整理脚本运行结果

---

## 🔧 使用场景

### 场景1: 快速查看有哪些视频
```bash
cat output/eval_quick_reference.txt
```

### 场景2: 在Excel中分析数据
1. 打开 `output/video_inventory.csv`
2. 使用Excel的筛选、排序、透视表等功能

### 场景3: Python脚本处理
```python
import json
from pathlib import Path

# 加载视频清单
with open('output/video_inventory.json', 'r') as f:
    videos = json.load(f)

# 统计信息
total_size = sum(v['size_bytes'] for v in videos)
print(f"总大小: {total_size / (1024*1024):.2f} MB")

# 按任务分组
from collections import defaultdict
by_task = defaultdict(list)
for video in videos:
    by_task[video['task']].append(video)

for task, task_videos in by_task.items():
    print(f"{task}: {len(task_videos)} 个视频")
```

### 场景4: 批量处理视频文件
```bash
# 使用video_paths.txt作为输入
while read video_path; do
    # 处理每个视频
    echo "Processing: $video_path"
    # 你的处理命令...
done < output/video_paths.txt
```

### 场景5: 查找特定评估目录的视频
```bash
# 从CSV文件中筛选
grep "eval_ep600_20260209" output/video_inventory.csv
```

---

## 📊 数据统计

### 总体统计
- **总视频数**: 17
- **总大小**: 6.08 MB
- **平均文件大小**: 0.36 MB
- **时间范围**: 2026-02-08 17:44:29 至 2026-02-09 15:39:13

### 按评估目录
1. **eval_ep600_20260208_174453**: 8个视频, 3.03 MB
2. **eval_ep600_20260209_152314**: 8个视频, 2.98 MB
3. **eval_ep600_test2**: 1个视频, 0.07 MB

### 按任务
- **open_box**: 17个视频, 6.08 MB

---

## 📍 文件位置

所有文件都保存在：
```
/home/lksjoif/policyconsensus/output/
```

视频文件保存在：
```
/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_*/media/open_box/
```

---

## 🔄 更新文件

要重新生成这些文件，运行：
```bash
python3 archive/scripts/generate_data_files.py
```

---

## 📝 注意事项

1. 所有评估都缺少 `eval_log.json` 文件，无法获取成功率信息
2. 视频文件是评估过程中的可视化记录
3. 建议重新运行完整的评估以获取完整的评估数据
4. CSV和JSON文件可以用于进一步的数据分析

---

## 🛠️ 相关脚本

- `archive/scripts/generate_data_files.py` - 生成所有数据文件
- `archive/scripts/analyze_epoch600_eval.py` - 分析Epoch 600评估结果
- `archive/scripts/generate_eval_summary_report.py` - 生成综合报告
- `archive/scripts/organize_eval_results.py` - 整理评估结果


