# Open Box 任务视频列表

## 📊 统计摘要

- **总视频数**: 65个
- **总大小**: 47.27 MB (0.05 GB)
- **评估目录数**: 6个
- **平均视频大小**: ~727 KB

---

## 📁 按评估目录分组

### 1. `20260104_121935` - 6个视频 (4.52 MB)
```
output/eval_results/20260104_121935/media/open_box/
├── 0uvaue0s.mp4  (775 KB)
├── 4izs0n51.mp4  (793 KB)
├── an5sr9b7.mp4  (768 KB)
├── gvo14f9j.mp4  (792 KB)
├── lqxxvzvh.mp4  (759 KB)
└── p4hpbsr3.mp4  (742 KB)
```

### 2. `open_box_20260105_011322` - 24个视频 (17.77 MB)
```
output/eval_results/open_box_20260105_011322/media/open_box/
├── 0athnel3.mp4  (763 KB)
├── 0kuxa76k.mp4  (775 KB)
├── 17byeux8.mp4  (773 KB)
├── 4s3517c9.mp4  (789 KB)
├── 4z30q371.mp4  (764 KB)
├── 6rgs2af9.mp4  (746 KB)
├── 96q8ru1c.mp4  (732 KB)
├── c3foupqs.mp4  (778 KB)
├── cem5k7il.mp4  (775 KB)
├── ch378ur4.mp4  (771 KB)
├── ejyehw3m.mp4  (728 KB)
├── g50hugpi.mp4  (783 KB)
├── i2l3lqsi.mp4  (770 KB)
├── jwjwkyt9.mp4  (746 KB)
├── lrk157wg.mp4  (721 KB)
├── o3nq2vj3.mp4  (728 KB)
├── o4zoxeoi.mp4  (760 KB)
├── pu7oavg7.mp4  (778 KB)
├── q1y8122w.mp4  (778 KB)
├── rp43motw.mp4  (735 KB)
├── umcux0bz.mp4  (741 KB)
├── umg9857s.mp4  (759 KB)
├── wyrww8nx.mp4  (777 KB)
└── yvvdg9vg.mp4  (722 KB)
```

### 3. `open_box_20260105_115233` - 31个视频 (22.02 MB)
```
output/eval_results/open_box_20260105_115233/media/open_box/
├── 22wanuqn.mp4  (766 KB)
├── 35hsggzz.mp4  (762 KB)
├── 44ff0hnf.mp4  (729 KB)
├── 63zvnnf2.mp4  (774 KB)
├── 7p5yfiuc.mp4  (726 KB)
├── 8kt4sdd0.mp4  (748 KB)
├── 8q8y6n2c.mp4  (779 KB)
├── amydiavm.mp4  (727 KB)
├── dr0vcci4.mp4  (728 KB)
├── ebbfud3q.mp4  (774 KB)
├── fd756uds.mp4  (736 KB)
├── gtgnffme.mp4  (740 KB)
├── lg964ult.mp4  (170 KB) ⚠️ 异常小
├── lgowh7gj.mp4  (744 KB)
├── lrwrtczk.mp4  (776 KB)
├── luwbvvvi.mp4  (734 KB)
├── m4fs41c6.mp4  (722 KB)
├── mqhdsta7.mp4  (703 KB)
├── nulnndqb.mp4  (768 KB)
├── q2war26z.mp4  (772 KB)
├── q9p7z8d1.mp4  (724 KB)
├── qen6p3z8.mp4  (723 KB)
├── s8xzfxpf.mp4  (730 KB)
├── sktz975c.mp4  (747 KB)
├── sm59xl6y.mp4  (738 KB)
├── tav9cuqd.mp4  (732 KB)
├── ttx8i4f0.mp4  (782 KB)
├── vmniaabz.mp4  (724 KB)
├── vya52yb6.mp4  (743 KB)
├── ytb6izrg.mp4  (733 KB)
└── zqebk76n.mp4  (792 KB)
```

### 4. `test_20260104_124225` - 1个视频 (0.75 MB) ✅ 有日志
```
output/eval_results/test_20260104_124225/media/open_box/
└── nttxb9m0.mp4  (771 KB)
```
> 这是唯一一个有日志文件的评估，成功率：0.0%

### 5. `test_fix_20260104_145512` - 1个视频 (0.76 MB)
```
output/eval_results/test_fix_20260104_145512/media/open_box/
└── 4136bl9f.mp4  (777 KB)
```

### 6. `test_retry_20260104_150336` - 2个视频 (1.45 MB)
```
output/eval_results/test_retry_20260104_150336/media/open_box/
├── b7e5d66q.mp4  (785 KB)
└── igvfvp90.mp4  (705 KB)
```

---

## 🔍 快速查找命令

```bash
# 列出所有 open_box 视频
find output/eval_results -path "*/media/open_box/*.mp4" -type f

# 统计视频数量
find output/eval_results -path "*/media/open_box/*.mp4" -type f | wc -l

# 计算总大小
find output/eval_results -path "*/media/open_box/*.mp4" -type f -exec du -ch {} + | tail -1

# 查看某个评估目录的视频
ls -lh output/eval_results/open_box_20260105_115233/media/open_box/

# 运行详细分析脚本
python3 find_open_box_videos.py
```

---

## 📝 注意事项

1. **异常视频**: `lg964ult.mp4` (170 KB) 明显小于其他视频，可能是录制失败或提前结束
2. **日志缺失**: 除了 `test_20260104_124225`，其他评估目录都没有 `eval_log.json`，无法获取成功率信息
3. **视频大小**: 大部分视频在 700-800 KB 之间，说明录制时长和内容相似

---

## 📂 完整路径列表

所有视频的完整绝对路径已保存在 `open_box_videos_list.txt` 文件中。

