# 多模态数据资产与算法原理

## 背景

本文档统一采用当前已归档的 17 个评估视频口径，所有输入描述都对应：

- `output/ep-0600_sr-0.750.ckpt`
- `open_box` 任务的 17 个评估视频

为避免口径混淆，下文只描述这 17 个视频实际使用的数据类型。

## 一、17 个视频对应的输入数据类型

当前评估输入由以下 7 类数据组成：

- `front_rgb`
- `wrist_rgb`
- `overhead_rgb`
- `fused_pointcloud`
- `fused_dino`
- `joint_positions`
- `gripper_joint_positions`

动作空间为：

- `action`: `[9]`
  - 7 维机械臂关节动作
  - 2 维夹爪动作

## 二、各输入类型的作用

- `front_rgb`
  - 提供任务整体场景布局
  - 用于判断盒体位置、朝向与周边障碍关系

- `wrist_rgb`
  - 提供末端执行器近距离视角
  - 用于接近阶段的局部对位与遮挡判断

- `overhead_rgb`
  - 提供俯视全局结构
  - 用于路径规划和整体空间关系判断

- `fused_pointcloud`
  - 提供融合后的三维几何信息
  - 用于补充深度与空间结构约束

- `fused_dino`
  - 提供高层视觉语义特征
  - 用于增强目标相关区域的语义表达

- `joint_positions`
  - 反映机械臂当前构型
  - 作为动作生成时的动力学上下文

- `gripper_joint_positions`
  - 反映夹爪开合状态
  - 影响接近、抓取与释放阶段的动作决策

## 三、Policy Consensus 的融合与策略一致性

### 1. 基线：`dp_unet`

`dp_unet` 是单模型联合编码路线：

- 所有观测模态先被编码成特征
- 特征与机器人状态拼接成全局条件向量
- 扩散模型在该条件下预测动作轨迹去噪过程

### 2. Policy Consensus：`dp_unets_spec`

Policy Consensus 采用“模态分专家 + 权重预测器”结构：

- 各模态先由各自编码器提取特征
- 机器人状态拼接进每个模态专家的条件向量
- 每个模态专家基于“该模态特征 + robot_state”输出噪声残差预测

这意味着系统保留了多路带模态偏好的子策略，而不是把全部输入压缩到单一路径。

### 3. `soft_gating` 与策略一致性

- 权重预测器输出各 expert 的 logits
- 对 logits 做 softmax 得到归一化权重
- 将所有专家噪声预测加权求和
- 得到最终用于更新动作轨迹的统一噪声方向

因此，策略一致性是在扩散过程每一步持续整合多模态专家方向，而不是后处理阶段再融合。

## 四、结题报告推荐写法

建议按以下顺序表述：

1. 先说明 17 个视频来自 `output/ep-0600_sr-0.750.ckpt` 的评估结果
2. 明确输入数据类型固定为 7 类：`front_rgb`、`wrist_rgb`、`overhead_rgb`、`fused_pointcloud`、`fused_dino`、`joint_positions`、`gripper_joint_positions`
3. 将视频作为行为展示材料，将成功率结论绑定到对应评估日志

这样可以保证“视频展示口径”和“实验输入口径”一致。
