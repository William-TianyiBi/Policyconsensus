# 训练重试卡顿问题分析

## 问题概述

训练时的重试机制会**卡顿住**，这与 `toilet_seat_up`、`open_drawer`、`take_umbrella_out_of_umbrella_stand` 这三个任务的API调用冲突**直接相关**。

## 根本原因

### 1. 路径规划API可能卡住（Hang）

路径规划API调用有两种失败模式：

#### 模式A：快速失败（返回错误）
```python
RuntimeError: The call failed on the V-REP side. Return value: -1
```
- 这种情况会立即抛出异常
- 重试机制可以正常工作

#### 模式B：卡住（Hang/无限等待）⚠️
- 路径规划算法尝试寻找可行路径
- 在某些复杂场景下，算法会**长时间运行**甚至**无限期等待**
- **没有超时机制**，会一直卡住
- 这是导致训练卡顿的主要原因

### 2. 重试机制的卡顿问题

对于这三个任务，重试机制的工作流程：

```python
# 在 env.py 的 set_task 方法中
max_retries = 3
retry_count = 0

while retry_count < max_retries:
    try:
        _, obs = self.task_env.reset()  # 调用路径规划API
        break  # 成功，退出循环
    except RuntimeError as e:
        # 如果是快速失败，会进入这里
        retry_count += 1
        continue
    # 如果是卡住，永远不会进入except，会一直等待！
```

**问题场景**：

1. **`toilet_seat_up` 和 `open_drawer`**（0%成功率）：
   - 第一次尝试：路径规划API卡住（hang），无限等待
   - 训练进程看起来完全卡住了
   - 永远不会抛出异常，所以重试机制无法触发

2. **`take_umbrella_out_of_umbrella_stand`**（~80%成功率）：
   - 约20%的情况下会卡住
   - 如果卡住，也会导致训练卡顿

### 3. 为什么会导致卡顿

```
训练流程：
├── 尝试初始化任务 (toilet_seat_up)
│   └── 调用 task_env.reset()
│       └── 调用 task.validate()
│           └── 调用路径规划API
│               └── ⚠️ 卡住！无限等待...
│                   └── 永远不会返回
│                       └── 训练进程卡住
```

**关键问题**：
- 路径规划API调用**没有超时机制**
- 如果算法无法找到可行路径，可能会**无限期尝试**
- 重试机制只有在抛出异常时才会工作
- 如果API卡住而不是抛出异常，重试机制**无法触发**

## 对训练的影响

### 1. 数据收集阶段

**如果使用这三个任务收集数据**：

```python
# gen_data.py 中的处理
try:
    env.set_task(task_name)  # 可能在这里卡住
except RuntimeError as e:
    # 如果API卡住，永远不会进入这里
    print("跳过任务")
    continue
```

- **`toilet_seat_up` 和 `open_drawer`**：几乎100%卡住
- **`take_umbrella_out_of_umbrella_stand`**：约20%卡住
- 数据收集进程会**完全卡住**，无法继续

### 2. 训练阶段

**如果训练时遇到这些任务**：

- 每个episode初始化时都会调用 `set_task` 或 `reset`
- 如果路径规划API卡住，整个训练进程会卡住
- 即使有重试机制，也无法工作（因为API卡住而不是抛出异常）

### 3. 为什么你的训练能完成

从你的checkpoint来看（`ep-0600_sr-0.750.ckpt`），训练是成功的。这是因为：

1. **任务过滤机制**：在 `factory.py` 中，这些任务被自动过滤掉了
   ```python
   # 在 get_subtasks 中
   problematic_tasks = {
       'toilet_seat_up', 
       'open_drawer', 
       'take_umbrella_out_of_umbrella_stand'
   }
   filtered_subtasks = [t for t in subtasks if t not in problematic_tasks]
   ```

2. **只使用 `open_box`**：训练时只使用了 `open_box` 任务，避免了这三个有问题的任务

## 解决方案

### 1. 添加超时机制（推荐）

为路径规划API调用添加超时机制：

```python
import signal
import time

def set_task_with_timeout(self, task_name: str, seed: Optional[int] = None, timeout: int = 30):
    """带超时的set_task方法"""
    def timeout_handler(signum, frame):
        raise TimeoutError(f"路径规划API调用超时（{timeout}秒）")
    
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout)
    
    try:
        self.set_task(task_name, seed)
    except TimeoutError:
        # 超时后重试
        signal.alarm(0)  # 取消超时
        raise RuntimeError("路径规划API调用超时")
    finally:
        signal.alarm(0)  # 确保取消超时
```

### 2. 使用线程超时（更安全）

```python
import threading
import queue

def set_task_with_thread_timeout(self, task_name: str, seed: Optional[int] = None, timeout: int = 30):
    """使用线程实现超时"""
    result_queue = queue.Queue()
    exception_queue = queue.Queue()
    
    def worker():
        try:
            self.set_task(task_name, seed)
            result_queue.put(True)
        except Exception as e:
            exception_queue.put(e)
    
    thread = threading.Thread(target=worker)
    thread.daemon = True
    thread.start()
    thread.join(timeout)
    
    if thread.is_alive():
        # 超时了
        raise RuntimeError(f"路径规划API调用超时（{timeout}秒）")
    
    if not exception_queue.empty():
        raise exception_queue.get()
    
    return result_queue.get()
```

### 3. 在数据收集中跳过这些任务

已经在 `gen_data.py` 中实现了：

```python
try:
    env.set_task(task_name)
except RuntimeError as e:
    if "路径规划API错误" in str(e) or "V-REP side" in str(e):
        print(f"跳过任务 {task_name}")
        continue
```

### 4. 在训练时过滤这些任务

已经在 `factory.py` 中实现了自动过滤。

## 总结

**训练重试卡顿的原因**：

1. ✅ **与这三个任务的API调用冲突直接相关**
2. ✅ 路径规划API可能**卡住**而不是抛出异常
3. ✅ 重试机制无法处理卡住的情况（只能处理异常）
4. ✅ 对于 `toilet_seat_up` 和 `open_drawer`，几乎100%会卡住

**当前状态**：

- ✅ 训练时已经通过过滤机制避免了这些任务
- ✅ 数据收集时会跳过这些任务
- ⚠️ 但如果直接使用这些任务，仍然会卡住
- ⚠️ 需要添加超时机制来彻底解决这个问题

