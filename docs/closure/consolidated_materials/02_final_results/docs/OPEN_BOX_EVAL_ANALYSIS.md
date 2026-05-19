# Open Box 任务评估流程分析

## 概述
本文档详细说明评估流程中对于 `open_box` 任务的数据处理和可视化计算过程。

## 1. 评估流程入口

### 主要评估脚本
- **`scripts/eval_policy.py`**: 评估入口脚本
- **`modular_policy/workspace/eval_policy_sim.py`**: 仿真环境评估实现

### 评估配置
评估配置在 `modular_policy/config/task/rlbench/open_box.yaml` 中定义：
- `n_test: 20`: 评估运行20个episode
- `n_test_vis: 5`: 其中5个episode会录制视频
- `max_episode_steps: 250`: 每个episode最大步数
- `fps: 10`: 视频帧率

## 2. 数据收集和处理

### 2.1 环境运行器 (`RlbenchParallelRunner`)

位置：`modular_policy/env_runner/rlbench_runner.py`

#### 关键数据收集步骤：

1. **初始化环境** (第86-156行)
   - 根据任务名获取子任务列表
   - 为每个episode分配seed（从 `test_start_seed` 开始递增）
   - 为前 `n_test_vis` 个episode启用视频录制

2. **运行评估循环** (第183-283行)
   ```python
   # 主要数据结构
   all_video_paths = [None] * n_inits  # 存储视频路径
   all_success = [False] * n_inits     # 存储成功标志
   all_avg_weights = [None] * n_inits   # 存储平均权重（组合策略）
   ```

3. **每个episode的处理**：
   - **观察数据收集** (第232-236行)
     ```python
     obs_dict = dict_apply(
         merge_obs_dicts(obs),
         lambda x: torch.from_numpy(x).to(device=device, dtype=dtype)
     )
     obs_dict = obs_dropout(obs_dict, self.obs_to_drop)
     ```
     - 合并多个环境的观察数据
     - 转换为PyTorch张量
     - 应用观察dropout（用于消融实验）

   - **策略推理** (第239-249行)
     ```python
     policy_output = policy.predict_action({
         port: obs_dict[port] 
         for port in policy.get_observation_ports()
     })
     action = policy_output['action'].detach().cpu().numpy()
     raw_weights = policy_output.get('weights', None)  # 组合策略的权重
     ```

   - **环境步进** (第255-265行)
     ```python
     obs, reward, done, _, _ = self.env.step(action)
     # reward >= 1 表示成功
     all_success[this_global_slice] = np.logical_or(
         all_success[this_global_slice],
         [r >= 1 for r in reward[this_local_slice]]
     )
     ```

   - **权重记录** (第246-249行)
     - 如果是组合策略，记录每个时间步的权重
     - 用于分析策略组合的行为

4. **权重计算** (第271-279行)
   ```python
   # 计算每个episode的平均权重
   for weights_list in chunk_episode_weights:
       if weights_list:
           avg_w = np.mean(np.stack(weights_list, axis=0), axis=0)
       else:
           avg_w = None
       avg_weights.append(avg_w)
   ```

## 3. 数据计算和统计

### 3.1 成功率计算

位置：`modular_policy/env_runner/rlbench_runner.py` 第291-309行

```python
for task_name in set(self.env_task_names):
    task_indices = [i for i, name in enumerate(self.env_task_names) if name == task_name]
    
    task_success = [all_success[i] for i in task_indices]
    task_weights = [all_avg_weights[i] for i in task_indices if all_avg_weights[i] is not None]
    
    # 计算任务平均成功率
    log_data[f"{task_name}/mean_success_rate"] = np.mean(task_success)
    
    # 如果是组合策略，计算平均权重
    if task_weights:
        mean_weight = np.mean(np.stack(task_weights, axis=0), axis=0)
        softmaxed = np.exp(mean_weight) / np.exp(mean_weight).sum()
        # 记录原始权重和softmax后的权重
        log_data.update({
            f"{task_name}/avg_raw_weight_{j}": w
            for j, w in enumerate(mean_weight)
        })
        log_data.update({
            f"{task_name}/avg_softmax_weight_{j}": w
            for j, w in enumerate(softmaxed)
        })
```

**对于 open_box 任务**：
- 计算所有 open_box episode 的成功率
- 如果使用组合策略，计算每个组件的平均权重
- 记录原始权重和softmax归一化后的权重

### 3.2 总体成功率

位置：第322行
```python
log_data['mean_success_rate'] = np.mean(all_success)
```
计算所有任务（包括open_box）的总体平均成功率。

## 4. 可视化数据

### 4.1 视频录制

位置：`modular_policy/env_runner/rlbench_runner.py` 第148-154行

```python
if enable_render:
    filename = pathlib.Path(output_dir).joinpath(
        f'media/{task_name}', wandb_video.util.generate_id() + '.mp4'
    )
    filename.parent.mkdir(parents=True, exist_ok=True)
    filename = str(filename)
    env.env.file_path = filename
```

**视频保存位置**：
- 路径格式：`output/eval_results/{eval_dir}/media/open_box/{video_id}.mp4`
- 每个视频对应一个episode
- 只有前 `n_test_vis` 个episode会录制视频

### 4.2 视频日志记录

位置：第311-319行
```python
for i in range(n_inits):
    seed = self.env_seeds[i]
    task_name = self.env_task_names[i]
    
    video_path = all_video_paths[i]
    if video_path is not None:
        video = wandb.Video(video_path)
        log_data[f"{task_name}/video_{seed}"] = video
```

**对于 open_box 任务**：
- 视频以 `open_box/video_{seed}` 的格式记录到日志
- 视频路径保存到 `eval_log.json` 文件中

### 4.3 评估日志保存

位置：`modular_policy/workspace/eval_policy_sim.py` 第219-234行

```python
json_log = {
    'checkpoint': ckpt,
    'num_exp': 1,
    'dropout_obs': ','.join(dropout_obs),
}

for key, value in runner_log.items():
    if isinstance(value, list):
        for i, video in enumerate(value):
            json_log[f'{key}_{i}'] = video._path
    else:
        json_log[key] = value

json_safe_log = make_json_safe(json_log)
json.dump(json_safe_log, open(os.path.join(output_dir, 'eval_log.json'), 'w'), indent=2, sort_keys=True)
```

**eval_log.json 示例**：
```json
{
    "checkpoint": "path/to/checkpoint.ckpt",
    "num_exp": 1,
    "dropout_obs": "",
    "mean_success_rate": 0.5,
    "open_box/mean_success_rate": 0.0,
    "open_box/video_1000_0": "output/eval_results/.../media/open_box/xxx.mp4"
}
```

## 5. 数据流程总结

### 5.1 数据流

```
评估开始
  ↓
初始化环境 (n_test=20个episode, n_test_vis=5个视频)
  ↓
对每个episode:
  ├─ 收集观察数据 (RGB图像、关节位置等)
  ├─ 策略推理 (生成动作，可能包含权重)
  ├─ 环境步进 (执行动作，获得奖励)
  ├─ 记录成功标志 (reward >= 1)
  └─ 记录权重 (如果是组合策略)
  ↓
计算统计数据:
  ├─ open_box/mean_success_rate (open_box任务成功率)
  ├─ open_box/avg_raw_weight_{j} (原始权重)
  ├─ open_box/avg_softmax_weight_{j} (softmax权重)
  └─ mean_success_rate (总体成功率)
  ↓
保存视频 (前5个episode)
  ↓
生成eval_log.json
```

### 5.2 关键数据指标

对于 **open_box** 任务，评估流程计算和记录以下数据：

1. **成功率指标**：
   - `open_box/mean_success_rate`: open_box任务的平均成功率
   - `mean_success_rate`: 所有任务的总体平均成功率

2. **权重指标**（组合策略）：
   - `open_box/avg_raw_weight_{j}`: 第j个组件的平均原始权重
   - `open_box/avg_softmax_weight_{j}`: 第j个组件的平均softmax权重

3. **可视化数据**：
   - `open_box/video_{seed}`: 每个episode的视频文件路径
   - 视频保存在 `media/open_box/` 目录下

4. **元数据**：
   - `checkpoint`: 使用的检查点路径
   - `num_exp`: 评估的episode数量
   - `dropout_obs`: 被dropout的观察端口

## 6. 可视化分析脚本

位置：`archive/scripts/analyze_eval_videos.py`

该脚本用于分析评估结果：
- 读取所有 `eval_log.json` 文件
- 统计每个任务的成功率和视频数量
- 按任务汇总统计数据
- 计算总体成功率

## 7. 关键代码位置总结

| 功能 | 文件位置 | 行号 |
|------|---------|------|
| 评估主流程 | `modular_policy/workspace/eval_policy_sim.py` | 58-247 |
| 环境运行器 | `modular_policy/env_runner/rlbench_runner.py` | 36-329 |
| 成功率计算 | `modular_policy/env_runner/rlbench_runner.py` | 291-309 |
| 视频录制 | `modular_policy/env_runner/rlbench_runner.py` | 148-154 |
| 日志保存 | `modular_policy/workspace/eval_policy_sim.py` | 219-234 |
| 结果分析 | `archive/scripts/analyze_eval_videos.py` | 全部 |

## 8. 注意事项

1. **视频录制**：只有前 `n_test_vis` 个episode会录制视频，其他episode只记录成功率
2. **权重计算**：仅在使用组合策略时才会计算和记录权重
3. **成功率判断**：`reward >= 1` 表示任务成功
4. **并行评估**：默认使用并行环境运行器以提高效率
5. **观察dropout**：可以通过 `--dropout_obs` 参数进行消融实验


