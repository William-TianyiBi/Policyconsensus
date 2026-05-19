#!/usr/bin/env python3
"""
论文数据整合图生成脚本

支持：
1. 从训练日志 logs.json.txt 读取真实数据
2. 使用示例数据生成演示图表
3. 生成多种论文常见图表类型

用法：
  # 从日志生成
  python scripts/plot_paper_figures.py --log_dir output/20260209/xxx --output figures/

  # 使用示例数据生成
  python scripts/plot_paper_figures.py --demo --output figures/
"""

import argparse
import json
import pathlib
from typing import Optional, Dict, List, Any

import matplotlib.pyplot as plt
import matplotlib
import numpy as np

# 统一风格：学术期刊常用（兼容无 seaborn 环境）
try:
    plt.style.use('seaborn-v0_8-whitegrid')
except OSError:
    try:
        plt.style.use('seaborn-whitegrid')
    except OSError:
        pass
matplotlib.rcParams['font.family'] = 'serif'
matplotlib.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'serif']
matplotlib.rcParams['font.size'] = 11
matplotlib.rcParams['axes.labelsize'] = 12
matplotlib.rcParams['axes.titlesize'] = 13
matplotlib.rcParams['legend.fontsize'] = 10
matplotlib.rcParams['xtick.labelsize'] = 10
matplotlib.rcParams['ytick.labelsize'] = 10
matplotlib.rcParams['axes.linewidth'] = 1.2
matplotlib.rcParams['axes.edgecolor'] = '#333333'

# 更精致的配色（色盲友好 + 印刷效果好）
COLORS = {
    'primary': '#0173B2',      # 蓝
    'secondary': '#DE8F05',    # 金橙
    'accent': '#E64B35',       # 红
    'success': '#029E73',      # 青绿
    'neutral': '#949494',      # 灰
    'palette': ['#0173B2', '#DE8F05', '#029E73', '#CC78BC', '#CA9161'],
}


def _apply_fancy_style(ax, hide_top_right=True):
    """应用简洁学术风格：隐藏顶/右边框，细网格"""
    if hide_top_right:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    ax.grid(True, alpha=0.25, linestyle='-', linewidth=0.6)


def load_json_log(log_path: pathlib.Path) -> Optional[List[Dict[str, float]]]:
    """读取 JSON-per-line 格式的训练日志，返回每行解析后的列表"""
    records = []
    try:
        with open(log_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                    # 仅保留数值型字段
                    rec = {k: float(v) if isinstance(v, (int, float)) else v
                           for k, v in d.items() if isinstance(v, (int, float))}
                    if rec:
                        records.append(rec)
                except json.JSONDecodeError:
                    continue
        return records if records else None
    except FileNotFoundError:
        return None


def get_demo_data() -> Dict[str, Dict[str, List]]:
    """生成用于演示的示例数据"""
    np.random.seed(42)
    n_epochs = 200

    # 模拟训练/验证 loss
    epochs = list(range(0, n_epochs + 1, 10))
    train_loss = 2.0 * np.exp(-np.linspace(0, 3, len(epochs))) + 0.05 * np.random.randn(len(epochs))
    val_loss = 1.8 * np.exp(-np.linspace(0, 2.8, len(epochs))) + 0.08 * np.random.randn(len(epochs))
    train_loss = np.clip(train_loss, 0.02, 2.5)
    val_loss = np.clip(val_loss, 0.03, 2.5)

    # 模拟成功率
    success_rate = 0.15 + 0.6 * (1 - np.exp(-np.linspace(0, 4, len(epochs)))) + 0.05 * np.random.randn(len(epochs))
    success_rate = np.clip(success_rate, 0, 0.95)

    return {
        'single_run': {
            'epoch': epochs,
            'train_loss': train_loss.tolist(),
            'val_loss': val_loss.tolist(),
            'mean_success_rate': success_rate.tolist(),
        },
        'multi_task': {
            'open_box': (success_rate * 0.95).tolist(),
            'close_drawer': (success_rate * 0.85 + 0.05).tolist(),
            'place_wine': (success_rate * 0.9 + 0.03).tolist(),
            'slide_block': (success_rate * 0.88).tolist(),
        },
        'ablation': {
            'methods': ['Ours (Full)', 'w/o DINO', 'w/o PCD', 'RGB Only', 'Baseline'],
            'success': [0.78, 0.72, 0.69, 0.61, 0.54],
            'std': [0.04, 0.05, 0.06, 0.07, 0.08],
        },
    }


# ==================== 图表生成函数 ====================

def plot_loss_curves(
    epochs: List[int],
    train_loss: List[float],
    val_loss: Optional[List[float]] = None,
    save_path: Optional[str] = None,
    smooth_window: int = 5,
):
    """训练/验证 Loss 曲线"""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    sw = min(smooth_window, len(train_loss))
    sw = max(1, sw)
    kernel = np.ones(sw) / sw

    if sw > 1 and len(train_loss) > sw:
        train_smooth = np.convolve(train_loss, kernel, mode='valid')
        ep_train = epochs[sw // 2 : len(train_smooth) + sw // 2]
    else:
        train_smooth, ep_train = np.array(train_loss), epochs
    ax.plot(ep_train, train_smooth, color=COLORS['primary'], lw=2.5, label='Train', zorder=3)
    ax.fill_between(ep_train, train_smooth, alpha=0.2, color=COLORS['primary'])

    if val_loss is not None and len(val_loss) == len(epochs):
        if sw > 1 and len(val_loss) > sw:
            val_smooth = np.convolve(val_loss, kernel, mode='valid')
            ep_val = epochs[sw // 2 : len(val_smooth) + sw // 2]
        else:
            val_smooth, ep_val = np.array(val_loss), epochs
        ax.plot(ep_val, val_smooth, color=COLORS['secondary'], lw=2.5, label='Validation', zorder=3)
        ax.fill_between(ep_val, val_smooth, alpha=0.2, color=COLORS['secondary'])

    ax.set_xlabel('Epoch', fontweight='medium')
    ax.set_ylabel('Loss', fontweight='medium')
    ax.set_title('Training and Validation Loss', fontweight='semibold', pad=10)
    ax.legend(loc='upper right', framealpha=0.9, edgecolor='none')
    ax.set_xlim(left=0)
    _apply_fancy_style(ax)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def plot_success_rate_curve(
    epochs: List[int],
    success_rate: List[float],
    save_path: Optional[str] = None,
    smooth_window: int = 5,
):
    """成功率随 Epoch 变化曲线"""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    sw = min(max(1, smooth_window), len(success_rate))
    if sw > 1 and len(success_rate) > sw:
        kernel = np.ones(sw) / sw
        sr_smooth = np.convolve(success_rate, kernel, mode='valid')
        ep_plot = epochs[sw // 2 : len(sr_smooth) + sw // 2]
    else:
        sr_smooth, ep_plot = np.array(success_rate), epochs

    ax.fill_between(ep_plot, sr_smooth, alpha=0.25, color=COLORS['success'])
    ax.plot(ep_plot, sr_smooth, color=COLORS['success'], lw=2.5, zorder=3)
    ax.axhline(y=0.5, color=COLORS['neutral'], linestyle='--', alpha=0.6, linewidth=1)
    ax.axhspan(0.5, 1.05, alpha=0.05, color=COLORS['success'])
    ax.set_xlabel('Epoch', fontweight='medium')
    ax.set_ylabel('Success Rate', fontweight='medium')
    ax.set_title('Success Rate over Training', fontweight='semibold', pad=10)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(left=0)
    _apply_fancy_style(ax)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def plot_multi_task_success(
    epochs: List[int],
    task_curves: Dict[str, List[float]],
    save_path: Optional[str] = None,
):
    """多任务成功率对比曲线"""
    fig, ax = plt.subplots(figsize=(6, 4))

    for i, (task_name, rates) in enumerate(task_curves.items()):
        color = COLORS['palette'][i % len(COLORS['palette'])]
        display_name = task_name.replace('_', ' ').title()
        ep = epochs[:len(rates)]
        ax.fill_between(ep, rates, alpha=0.15, color=color)
        ax.plot(ep, rates, color=color, lw=2.2, label=display_name, zorder=2 + i * 0.1)

    ax.set_xlabel('Epoch', fontweight='medium')
    ax.set_ylabel('Success Rate', fontweight='medium')
    ax.set_title('Per-Task Success Rate', fontweight='semibold', pad=10)
    ax.legend(loc='lower right', ncol=2, framealpha=0.9, edgecolor='none')
    ax.set_ylim(0, 1.05)
    ax.set_xlim(left=0)
    _apply_fancy_style(ax)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def plot_ablation_bar(
    methods: List[str],
    success: List[float],
    std: Optional[List[float]] = None,
    save_path: Optional[str] = None,
):
    """消融实验柱状图"""
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    x = np.arange(len(methods))
    colors = [COLORS['primary']] + COLORS['palette'][1:len(methods)]
    bars = ax.bar(x, success, color=colors, edgecolor='white', linewidth=1.2, width=0.65)

    if std is not None:
        ax.errorbar(x, success, yerr=std, fmt='none', color='#333', capsize=5, linewidth=1.5)

    for i, (bar, val) in enumerate(zip(bars, success)):
        offset = (std[i] + 0.02) if std and i < len(std) else 0.04
        ax.text(bar.get_x() + bar.get_width() / 2, val + offset,
                f'{val:.2f}', ha='center', va='bottom', fontsize=9, fontweight='medium')

    ax.set_ylabel('Success Rate', fontweight='medium')
    ax.set_title('Ablation Study', fontweight='semibold', pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=22, ha='right')
    ax.set_ylim(0, 1.15)
    ax.axhline(y=success[0], color=COLORS['primary'], linestyle='--', alpha=0.6, linewidth=1.2)
    _apply_fancy_style(ax)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def plot_combined_dashboard(
    epochs: List[int],
    train_loss: List[float],
    val_loss: Optional[List[float]],
    success_rate: List[float],
    save_path: Optional[str] = None,
):
    """组合仪表盘：Loss + 成功率"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.5, 5.5), sharex=True, constrained_layout=True)

    ax1.fill_between(epochs, train_loss, alpha=0.2, color=COLORS['primary'])
    ax1.plot(epochs, train_loss, color=COLORS['primary'], lw=2.2, label='Train')
    if val_loss and len(val_loss) == len(epochs):
        ax1.fill_between(epochs, val_loss, alpha=0.2, color=COLORS['secondary'])
        ax1.plot(epochs, val_loss, color=COLORS['secondary'], lw=2.2, label='Val')
    ax1.set_ylabel('Loss', fontweight='medium')
    ax1.set_title('Training Progress', fontweight='semibold', pad=8)
    ax1.legend(loc='upper right', framealpha=0.9)
    ax1.set_xlim(left=0)
    _apply_fancy_style(ax1)

    ax2.fill_between(epochs[:len(success_rate)], success_rate, alpha=0.25, color=COLORS['success'])
    ax2.plot(epochs[:len(success_rate)], success_rate, color=COLORS['success'], lw=2.2)
    ax2.set_xlabel('Epoch', fontweight='medium')
    ax2.set_ylabel('Success Rate', fontweight='medium')
    ax2.set_ylim(0, 1.05)
    _apply_fancy_style(ax2)

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def plot_loss_and_success_comparison(
    epochs: List[int],
    train_loss: List[float],
    val_loss: Optional[List[float]],
    success_rate: List[float],
    save_path: Optional[str] = None,
):
    """Epoch–Loss 与 Epoch–Success Rate 并排对比图"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)

    # 左：Loss
    ax1.fill_between(epochs, train_loss, alpha=0.2, color=COLORS['primary'])
    ax1.plot(epochs, train_loss, color=COLORS['primary'], lw=2.2, label='Train')
    if val_loss and len(val_loss) == len(epochs):
        ax1.fill_between(epochs, val_loss, alpha=0.2, color=COLORS['secondary'])
        ax1.plot(epochs, val_loss, color=COLORS['secondary'], lw=2.2, label='Val')
    ax1.set_xlabel('Epoch', fontweight='medium')
    ax1.set_ylabel('Loss', fontweight='medium')
    ax1.set_title('Training and Validation Loss', fontweight='semibold', pad=8)
    ax1.legend(loc='upper right', framealpha=0.9)
    ax1.set_xlim(left=0)
    _apply_fancy_style(ax1)

    # 右：Success Rate
    ax2.fill_between(epochs[:len(success_rate)], success_rate, alpha=0.25, color=COLORS['success'])
    ax2.plot(epochs[:len(success_rate)], success_rate, color=COLORS['success'], lw=2.2)
    ax2.axhline(y=0.5, color=COLORS['neutral'], linestyle='--', alpha=0.6)
    ax2.set_xlabel('Epoch', fontweight='medium')
    ax2.set_ylabel('Success Rate', fontweight='medium')
    ax2.set_title('Success Rate over Training', fontweight='semibold', pad=8)
    ax2.set_ylim(0, 1.05)
    ax2.set_xlim(left=0)
    _apply_fancy_style(ax2)

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


def main():
    parser = argparse.ArgumentParser(description='论文数据整合图生成')
    parser.add_argument('--log_dir', type=str, help='训练输出目录（含 logs.json.txt）')
    parser.add_argument('--output', '-o', type=str, default='figures', help='图片输出目录')
    parser.add_argument('--demo', action='store_true', help='使用示例数据生成演示图')
    parser.add_argument('--format', choices=['png', 'pdf', 'svg'], default='png', help='输出格式')
    args = parser.parse_args()

    out_dir = pathlib.Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = args.format

    if args.demo:
        data = get_demo_data()
        dr = data['single_run']
        mt = data['multi_task']
        ab = data['ablation']

        epochs = dr['epoch']
        plot_loss_curves(epochs, dr['train_loss'], dr['val_loss'],
                        save_path=str(out_dir / f'1_loss_curves.{ext}'))
        plot_success_rate_curve(epochs, dr['mean_success_rate'],
                                save_path=str(out_dir / f'2_success_rate.{ext}'))
        plot_multi_task_success(epochs, mt,
                                save_path=str(out_dir / f'3_multi_task_success.{ext}'))
        plot_ablation_bar(ab['methods'], ab['success'], ab['std'],
                          save_path=str(out_dir / f'4_ablation_study.{ext}'))
        plot_combined_dashboard(epochs, dr['train_loss'], dr['val_loss'], dr['mean_success_rate'],
                               save_path=str(out_dir / f'5_combined_dashboard.{ext}'))
        plot_loss_and_success_comparison(epochs, dr['train_loss'], dr['val_loss'], dr['mean_success_rate'],
                                         save_path=str(out_dir / f'loss_success_comparison.{ext}'))

        print(f'[Demo] 已生成 6 张示例图到 {out_dir}/')
        return

    if not args.log_dir:
        print('请指定 --log_dir 或使用 --demo 生成示例图')
        return

    log_path = pathlib.Path(args.log_dir) / 'logs.json.txt'
    records = load_json_log(log_path)
    if records is None:
        print(f'无法读取 {log_path}，请检查路径或使用 --demo')
        return

    key_epoch = 'epoch' if any('epoch' in r for r in records) else 'global_step'
    if not any(key_epoch in r for r in records):
        print('日志中未找到 epoch 或 global_step')
        return

    # 按 epoch 分组，取每组最后一条（end-of-epoch 含 val_loss, success_rate）
    epoch_to_rec = {}
    for r in records:
        if key_epoch in r:
            e = int(r[key_epoch])
            epoch_to_rec[e] = r

    unique_epochs = sorted(epoch_to_rec.keys())
    last_records = [epoch_to_rec[e] for e in unique_epochs]

    def pick(key):
        vals = [r.get(key) for r in last_records]
        return vals if any(v is not None for v in vals) else None

    train_loss = pick('train_loss')
    val_loss = pick('val_loss')
    success = pick('mean_success_rate')

    def filter_none(epochs, vals):
        if vals is None:
            return None, None
        ep, v = zip(*[(e, y) for e, y in zip(epochs, vals) if y is not None])
        return list(ep), list(v)

    ep_tl, tl = filter_none(unique_epochs, train_loss)
    _, vl = filter_none(unique_epochs, val_loss)
    ep_sr, sr = filter_none(unique_epochs, success)

    if tl:
        plot_loss_curves(ep_tl, tl, vl if vl else None,
                         save_path=str(out_dir / f'1_loss_curves.{ext}'))
    if sr:
        plot_success_rate_curve(ep_sr, sr,
                               save_path=str(out_dir / f'2_success_rate.{ext}'))
    if tl and sr:
        # 对齐 success 到 loss 的 epochs：用最近一次已知 success 前向填充
        sr_map = dict(zip(ep_sr, sr))
        last_sr = 0.0
        sr_aligned = []
        for e in ep_tl:
            last_sr = sr_map.get(e, last_sr)
            sr_aligned.append(last_sr)
        plot_combined_dashboard(ep_tl, tl, vl if vl else None, sr_aligned,
                               save_path=str(out_dir / f'5_combined_dashboard.{ext}'))
        plot_loss_and_success_comparison(ep_tl, tl, vl if vl else None, sr_aligned,
                                         save_path=str(out_dir / f'loss_success_comparison.{ext}'))

    # 多任务成功率（若存在）
    task_keys = set()
    for r in records:
        task_keys.update(k.replace('/mean_success_rate', '') for k in r if k.endswith('/mean_success_rate'))
    task_keys.discard('')
    if task_keys:
        task_curves = {}
        for name in sorted(task_keys):
            key = f"{name}/mean_success_rate"
            raw_vals = [r.get(key) for r in last_records]
            if any(v is not None for v in raw_vals):
                last = 0.0
                filled = []
                for v in raw_vals:
                    last = v if v is not None else last
                    filled.append(last)
                task_curves[name] = filled
        if task_curves:
            plot_multi_task_success(unique_epochs, task_curves,
                                    save_path=str(out_dir / f'3_multi_task_success.{ext}'))

    print(f'已从 {args.log_dir} 生成图表到 {out_dir}/')


if __name__ == '__main__':
    main()
