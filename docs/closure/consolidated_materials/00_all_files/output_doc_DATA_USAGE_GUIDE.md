# 评估数据使用指南

**更新时间**: 2026-02-11 11:57:55

## 📁 数据位置

所有评估结果保存在: `/home/lksjoif/policyconsensus/output/eval_results`

## 📊 数据概览

- **总视频数**: 17
- **总大小**: 6.08 MB
- **Epoch**: 600
- **任务**: open_box

## 📄 可用文件

### 文本文件

1. **video_inventory.txt** - 详细的视频文件清单（文本格式）
2. **video_inventory.csv** - 视频文件清单（CSV格式，可用Excel打开）
3. **video_inventory.json** - 视频文件清单（JSON格式，用于程序处理）
4. **video_paths.txt** - 所有视频文件的完整路径列表（每行一个）
5. **eval_quick_reference.txt** - 快速参考文件
6. **EPOCH_600_EVAL_SUMMARY.md** - Epoch 600评估结果详细报告
7. **epoch600_eval_analysis.txt** - 详细分析报告

### 视频文件

所有视频文件都是MP4格式，保存在以下位置：

#### eval_ep600_20260208_174453

- 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260208_174453/media`
- 视频数: 8
- 大小: 3.03 MB

#### eval_ep600_20260209_152314

- 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260209_152314/media`
- 视频数: 8
- 大小: 2.98 MB

#### eval_ep600_test2

- 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_test2/media`
- 视频数: 1
- 大小: 0.07 MB

## 🔧 使用示例

### 查看所有视频文件路径
```bash
cat output/video_paths.txt
```

### 在Python中使用JSON清单
```python
import json
with open('output/video_inventory.json', 'r') as f:
    videos = json.load(f)
for video in videos:
    print(video['full_path'])
```

### 统计信息
```python
import json
with open('output/video_inventory.json', 'r') as f:
    videos = json.load(f)
total_size = sum(v['size_bytes'] for v in videos)
print(f'总大小: {total_size / (1024*1024):.2f} MB')
```

## ⚠️ 注意事项

1. 所有评估都缺少 `eval_log.json` 文件，说明评估可能被中断
2. 无法从现有数据中获取成功率信息
3. 视频文件是评估过程中的可视化记录
4. 建议重新运行完整的评估以获取完整的评估数据

## 📝 相关脚本

- `archive/scripts/analyze_epoch600_eval.py` - 分析Epoch 600评估结果
- `archive/scripts/generate_eval_summary_report.py` - 生成综合报告
- `archive/scripts/organize_eval_results.py` - 整理评估结果
