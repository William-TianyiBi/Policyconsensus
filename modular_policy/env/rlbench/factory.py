import numpy as np
from modular_policy.env.rlbench.env import RlbenchEnv
from typing import List, Optional

MT2_TASKS = [
    'close_box',
    'toilet_seat_down',
]

MT3_TASKS = [
    'close_box',
    'close_microwave',
    'toilet_seat_down',
]

MT4_TASKS = [
    "open_box",
    "toilet_seat_up",
    "open_drawer",
    "take_umbrella_out_of_umbrella_stand",
]

MT5_TASKS = [
    "open_box",
    "open_microwave",
    "toilet_seat_up",
    "open_drawer",
    "take_umbrella_out_of_umbrella_stand",
]

MT_TASKS = {
    'mt2': MT2_TASKS,
    'mt3': MT3_TASKS,
    'mt4': MT4_TASKS,
    'mt5': MT5_TASKS,
}


def is_multitask(task_name: str) -> bool:
    return task_name in MT_TASKS


def get_subtasks(task_name: str) -> List[str]:
    if is_multitask(task_name):
        subtasks = MT_TASKS[task_name]
        # 过滤掉已知有问题的任务（路径规划API失败）
        # 这些任务在CoppeliaSim 4.1.0上无法正常工作
        # 测试结果显示只有 open_box 可以正常工作
        problematic_tasks = {
            'toilet_seat_up', 
            'open_drawer', 
            'take_umbrella_out_of_umbrella_stand'
        }
        filtered_subtasks = [t for t in subtasks if t not in problematic_tasks]
        if filtered_subtasks != subtasks:
            import warnings
            removed = set(subtasks) - set(filtered_subtasks)
            warnings.warn(
                f"已过滤掉有问题的任务: {removed}。"
                f"这些任务在CoppeliaSim 4.1.0上路径规划API调用失败。"
                f"将使用剩余的任务: {filtered_subtasks}"
            )
        return filtered_subtasks if filtered_subtasks else subtasks  # 如果全部被过滤，至少返回原始列表
    else:
        return [task_name]


def take_a_glance(task_names: List[str], 
    camera_name: Optional[str]) -> List[np.ndarray]:
    env = RlbenchEnv(image_size=512)
    obs = []
    for task_name in task_names:
        env.set_task(task_name)
        if camera_name is None:
            obs.append(env.render())
        else:
            obs.append(env.reset()[0][camera_name + '_rgb'].transpose(1, 2, 0))
    env.close()
    return obs
