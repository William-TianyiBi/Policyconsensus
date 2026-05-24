# 修复CoppeliaSim段错误（Signal 11）问题

## 问题描述

CoppeliaSim在无头模式下运行时出现段错误（signal 11），错误信息：
```
Error: signal 11
libcoppeliaSim.so.1(_ZN6oglExt19initDefaultGlValuesEv+0x4f)
```

这是因为CoppeliaSim需要OpenGL支持，但在无头模式下没有可用的显示服务器。

## 解决方案

### 方法1: 安装并使用Xvfb（推荐）

Xvfb是一个虚拟X服务器，可以在无头模式下提供显示支持。

#### 安装Xvfb

```bash
sudo apt-get update
sudo apt-get install -y xvfb
```

#### 使用更新后的脚本

脚本现在会自动检测并启动Xvfb：

```bash
./start_eval.sh output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/checkpoints/ep-0070_sr-0.140.ckpt 50
```

### 方法2: 手动启动Xvfb

如果脚本无法自动启动Xvfb，可以手动启动：

```bash
# 启动Xvfb
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99

# 运行评估
./start_eval.sh output/20251213/.../checkpoints/ep-0070_sr-0.140.ckpt 50

# 评估完成后，停止Xvfb
pkill Xvfb
```

### 方法3: 使用现有的DISPLAY

如果您有图形界面，可以设置DISPLAY环境变量：

```bash
export DISPLAY=:0
./start_eval.sh output/20251213/.../checkpoints/ep-0070_sr-0.140.ckpt 50
```

### 方法4: 使用EGL（如果系统支持）

某些系统支持EGL无头渲染：

```bash
export QT_QPA_PLATFORM=offscreen
export MESA_GL_VERSION_OVERRIDE=3.3
export LIBGL_ALWAYS_SOFTWARE=1
./start_eval.sh output/20251213/.../checkpoints/ep-0070_sr-0.140.ckpt 50
```

## 验证Xvfb是否工作

```bash
# 检查Xvfb是否运行
ps aux | grep Xvfb

# 测试虚拟显示
DISPLAY=:99 xdpyinfo 2>/dev/null && echo "Xvfb工作正常" || echo "Xvfb未运行"
```

## 故障排除

### 问题1: Xvfb启动失败

**解决方案**:
- 检查是否有其他进程占用显示端口: `lsof /tmp/.X11-unix/X*`
- 尝试使用不同的显示编号: `DISPLAY=:100`

### 问题2: 仍然出现段错误

**可能原因**:
- 显卡驱动问题
- CoppeliaSim版本不兼容

**解决方案**:
- 尝试使用软件渲染: `export LIBGL_ALWAYS_SOFTWARE=1`
- 更新显卡驱动
- 检查CoppeliaSim版本是否与系统兼容

### 问题3: 权限问题

如果无法安装Xvfb，可以：
1. 联系系统管理员安装
2. 使用conda环境中的Xvfb（如果可用）
3. 使用Docker容器运行评估

## 快速修复命令

```bash
# 一键安装Xvfb并运行评估
sudo apt-get install -y xvfb && \
Xvfb :99 -screen 0 1024x768x24 & \
DISPLAY=:99 ./start_eval.sh output/20251213/160220_train_spec_rgb_pcd_rb-mt4_M1_soft_gating_N50/checkpoints/ep-0070_sr-0.140.ckpt 50 && \
pkill Xvfb
```

## 更新后的脚本功能

`start_eval.sh` 现在会自动：
1. 检测是否有DISPLAY环境变量
2. 如果没有，尝试启动Xvfb
3. 如果Xvfb不可用，使用offscreen模式
4. 设置必要的环境变量

## 相关文件

- `start_eval.sh`: 更新后的评估脚本
- `modular_policy/common/virtual_display_util.py`: 虚拟显示工具（Python）


