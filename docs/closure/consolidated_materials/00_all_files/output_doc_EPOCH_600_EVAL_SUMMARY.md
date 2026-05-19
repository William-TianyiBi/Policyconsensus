# Epoch 600 评估结果整理报告

**生成时间**: 2026-02-11 11:32:14  
**评估结果目录**: `/home/lksjoif/policyconsensus/output/eval_results`

---

## 📊 总体统计

- **总评估目录数**: 12 个
- **Epoch**: 600
- **有评估日志的目录**: 0 个 (0.0%) ⚠️
- **有视频文件的目录**: 3 个 (25.0%)
- **总视频数量**: 17 个
- **总数据大小**: 6.08 MB

---

## 📁 评估目录详细信息

### ✅ 有视频文件的评估（3个）

#### 1. eval_ep600_20260209_152314
- **评估时间**: 2026-02-09 15:23:14
- **完整路径**: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260209_152314`
- **视频数量**: 8 个
- **视频大小**: 2.98 MB
- **任务**: open_box (8个视频)
- **状态**: ⚠️ 无评估日志（可能评估被中断）
- **视频文件**:
  - 0l5r6ehb.mp4
  - 0yex7rmf.mp4
  - 53zp9hs1.mp4
  - gncw4xz9.mp4
  - gnljpa0q.mp4
  - k1r7ozlw.mp4
  - lgrgvkb6.mp4
  - wbhcnnn7.mp4

#### 2. eval_ep600_20260208_174453
- **评估时间**: 2026-02-08 17:44:53
- **完整路径**: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260208_174453`
- **视频数量**: 8 个
- **视频大小**: 3.03 MB
- **任务**: open_box (8个视频)
- **状态**: ⚠️ 无评估日志（可能评估被中断）
- **视频文件**:
  - 2nscbx0e.mp4
  - 3blfoe7b.mp4
  - 64y4r65z.mp4
  - fhpycvrw.mp4
  - iw6v0ysp.mp4
  - jrnucoi8.mp4
  - t20p5f6e.mp4
  - zqf38jky.mp4

#### 3. eval_ep600_test2
- **评估时间**: 2026-02-08 17:44:07
- **完整路径**: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_test2`
- **视频数量**: 1 个
- **视频大小**: 0.07 MB
- **任务**: open_box (1个视频)
- **状态**: ⚠️ 无评估日志（可能评估被中断）
- **视频文件**:
  - dtvdeath.mp4

### ❌ 无视频文件的评估（9个）

以下评估目录既没有视频文件，也没有评估日志：

1. `eval_ep600_20260208_174125` (2026-02-08 17:41:25)
2. `eval_ep600_20260208_173626` (2026-02-08 17:36:26)
3. `eval_ep600_20260208_173017` (2026-02-08 17:30:17)
4. `eval_ep600_20260208_172814` (2026-02-08 17:28:14)
5. `eval_ep600_20260208_172744` (2026-02-08 17:27:44)
6. `eval_ep600_test` (2026-02-08 17:26:39)
7. `eval_ep600_20260208_172502` (2026-02-08 17:25:02)
8. `eval_ep600_20260208_172434` (2026-02-08 17:24:34)
9. `eval_ep600_20260208_172418` (2026-02-08 17:24:18)

---

## 📅 按日期分组统计

### 2026-02-09
- **评估数量**: 1 个
- **视频数量**: 8 个

### 2026-02-08
- **评估数量**: 9 个
- **视频数量**: 8 个

---

## 📍 文件保存位置

所有评估结果保存在以下基础目录：
```
/home/lksjoif/policyconsensus/output/eval_results/
```

### 有视频文件的目录位置：

1. **eval_ep600_20260209_152314**
   - 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260209_152314`
   - 视频: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260209_152314/media/` (8个文件)

2. **eval_ep600_20260208_174453**
   - 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260208_174453`
   - 视频: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_20260208_174453/media/` (8个文件)

3. **eval_ep600_test2**
   - 路径: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_test2`
   - 视频: `/home/lksjoif/policyconsensus/output/eval_results/eval_ep600_test2/media/` (1个文件)

---

## ⚠️ 问题分析

### 主要问题

1. **所有评估都缺少评估日志** (eval_log.json)
   - 12个评估目录中，0个有完整的评估日志
   - 这表明所有评估可能都被中断了

2. **9个空目录**
   - 这些目录既没有视频文件，也没有评估日志
   - 可能是评估刚开始就被中断了

3. **只有3个评估有视频文件**
   - 即使有视频文件，也没有对应的评估日志
   - 无法确定这些评估的成功率

### 可能的原因

1. **评估过程被中断**
   - 进程被kill（从终端输出可以看到"已杀死"）
   - 系统资源不足
   - 程序崩溃

2. **评估过程中出现错误**
   - CoppeliaSim连接问题
   - 路径规划API错误
   - 其他运行时错误

3. **评估仍在进行中**
   - 某些评估可能仍在后台运行
   - 但大部分评估明显已被中断

---

## 📝 建议

1. **检查正在运行的评估进程**
   ```bash
   ps aux | grep eval_policy
   ```

2. **重新运行完整的评估**
   - 确保评估能够完整运行并生成日志
   - 建议使用较小的 `n_test` 值先测试

3. **清理空目录**
   - 可以考虑删除没有视频和日志的空目录
   - 保留有视频文件的目录（即使没有日志）

4. **监控评估进程**
   - 使用 `nohup` 或 `screen`/`tmux` 运行评估
   - 确保评估不会因为终端关闭而中断

---

## 📄 相关文件

- **详细分析报告**: `/home/lksjoif/policyconsensus/output/epoch600_eval_analysis.txt`
- **综合评估报告**: `/home/lksjoif/policyconsensus/output/eval_summary_report.txt`
- **分析脚本**: `/home/lksjoif/policyconsensus/archive/scripts/analyze_epoch600_eval.py`

---

**报告生成工具**: `archive/scripts/analyze_epoch600_eval.py`


