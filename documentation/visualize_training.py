#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
训练结果可视化脚本
用于解析训练日志并生成PSNR和损失函数的可视化图表
"""

import re
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import os

def parse_training_log(log_file_path):
    """解析训练日志文件，提取PSNR和损失数据"""
    iterations = []
    psnr_values = []
    best_psnr_values = []
    best_iterations = []
    pixel_losses = []
    loss_iterations = []
    
    with open(log_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 逐行解析日志
    current_iter = None
    for i, line in enumerate(lines):
        # 提取训练迭代信息和损失
        iter_match = re.search(r'iter: ([\d,]+).*?l_pix: ([\d.e-]+)', line)
        if iter_match:
            current_iter = int(iter_match.group(1).replace(',', ''))
            pixel_loss = float(iter_match.group(2))
            loss_iterations.append(current_iter)
            pixel_losses.append(pixel_loss)
        
        # 提取PSNR数据 (格式: # psnr: 26.8886        Best: 26.8886 @ 432000 iter)
        psnr_match = re.search(r'# psnr: ([\d.]+)\s+Best: ([\d.]+) @ (\d+) iter', line)
        if psnr_match and current_iter:
            psnr = float(psnr_match.group(1))
            best_psnr = float(psnr_match.group(2))
            best_iter = int(psnr_match.group(3))
            
            iterations.append(current_iter)
            psnr_values.append(psnr)
            best_psnr_values.append(best_psnr)
            best_iterations.append(best_iter)
    
    return {
        'iterations': iterations,
        'psnr_values': psnr_values,
        'best_psnr_values': best_psnr_values,
        'best_iterations': best_iterations,
        'loss_iterations': loss_iterations,
        'pixel_losses': pixel_losses
    }

def create_visualization(data, output_dir):
    """创建可视化图表"""
    
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建图表
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('MambaIR 训练结果可视化分析', fontsize=16, fontweight='bold')
    
    # 1. PSNR变化曲线
    ax1.plot(data['iterations'], data['psnr_values'], 'b-', linewidth=1, alpha=0.7, label='验证PSNR')
    ax1.plot(data['iterations'], data['best_psnr_values'], 'r-', linewidth=2, label='历史最佳PSNR')
    ax1.set_xlabel('训练迭代次数')
    ax1.set_ylabel('PSNR (dB)')
    ax1.set_title('PSNR变化趋势')
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # 添加关键点标注
    max_psnr_idx = np.argmax(data['psnr_values'])
    max_psnr_iter = data['iterations'][max_psnr_idx]
    max_psnr_value = data['psnr_values'][max_psnr_idx]
    ax1.annotate(f'最高PSNR: {max_psnr_value:.4f}\n@{max_psnr_iter} iter', 
                xy=(max_psnr_iter, max_psnr_value), 
                xytext=(max_psnr_iter + 20000, max_psnr_value + 0.1),
                arrowprops=dict(arrowstyle='->', color='red'),
                fontsize=10, ha='center')
    
    # 2. PSNR分布直方图
    ax2.hist(data['psnr_values'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
    ax2.axvline(np.mean(data['psnr_values']), color='red', linestyle='--', 
                label=f'平均值: {np.mean(data["psnr_values"]):.4f}')
    ax2.axvline(np.median(data['psnr_values']), color='green', linestyle='--', 
                label=f'中位数: {np.median(data["psnr_values"]):.4f}')
    ax2.set_xlabel('PSNR (dB)')
    ax2.set_ylabel('频次')
    ax2.set_title('PSNR值分布')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. 像素损失变化曲线
    if data['pixel_losses']:
        ax3.plot(data['loss_iterations'], data['pixel_losses'], 'g-', linewidth=1, alpha=0.8)
        ax3.set_xlabel('训练迭代次数')
        ax3.set_ylabel('像素损失')
        ax3.set_title('像素损失变化趋势')
        ax3.set_yscale('log')  # 使用对数坐标
        ax3.grid(True, alpha=0.3)
    
    # 4. PSNR改进趋势（滑动平均）
    if len(data['psnr_values']) > 10:
        window_size = min(50, len(data['psnr_values']) // 10)
        psnr_smooth = np.convolve(data['psnr_values'], np.ones(window_size)/window_size, mode='valid')
        iterations_smooth = data['iterations'][window_size-1:]
        
        ax4.plot(data['iterations'], data['psnr_values'], 'b-', alpha=0.3, label='原始PSNR')
        ax4.plot(iterations_smooth, psnr_smooth, 'r-', linewidth=2, label=f'滑动平均 (窗口={window_size})')
        ax4.set_xlabel('训练迭代次数')
        ax4.set_ylabel('PSNR (dB)')
        ax4.set_title('PSNR平滑趋势')
        ax4.grid(True, alpha=0.3)
        ax4.legend()
    
    plt.tight_layout()
    
    # 保存图表
    output_path = os.path.join(output_dir, 'training_visualization.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"可视化图表已保存到: {output_path}")
    
    # 显示图表
    plt.show()
    
    return output_path

def generate_statistics_report(data, output_dir):
    """生成统计报告"""
    
    report = f"""
# MambaIR 训练统计报告

## 基本统计信息
- 总训练迭代次数: {max(data['iterations']) if data['iterations'] else 0:,}
- 验证次数: {len(data['psnr_values'])}
- 训练开始迭代: {min(data['iterations']) if data['iterations'] else 0:,}
- 训练结束迭代: {max(data['iterations']) if data['iterations'] else 0:,}

## PSNR性能分析
- 最高PSNR: {max(data['psnr_values']) if data['psnr_values'] else 0:.4f} dB
- 最低PSNR: {min(data['psnr_values']) if data['psnr_values'] else 0:.4f} dB
- 平均PSNR: {np.mean(data['psnr_values']) if data['psnr_values'] else 0:.4f} dB
- PSNR标准差: {np.std(data['psnr_values']) if data['psnr_values'] else 0:.4f} dB
- PSNR中位数: {np.median(data['psnr_values']) if data['psnr_values'] else 0:.4f} dB

## 历史最佳PSNR
- 最终最佳PSNR: {max(data['best_psnr_values']) if data['best_psnr_values'] else 0:.4f} dB

## 损失函数分析
"""
    
    if data['pixel_losses']:
        report += f"""- 最终像素损失: {data['pixel_losses'][-1]:.6e}
- 最低像素损失: {min(data['pixel_losses']):.6e}
- 平均像素损失: {np.mean(data['pixel_losses']):.6e}
"""
    else:
        report += "- 损失数据不可用\n"
    
    # 计算PSNR改进情况
    if len(data['psnr_values']) > 1:
        psnr_improvement = data['psnr_values'][-1] - data['psnr_values'][0]
        report += f"""
## 训练改进分析
- PSNR总改进: {psnr_improvement:.4f} dB
- 改进百分比: {(psnr_improvement / data['psnr_values'][0] * 100):.2f}%
"""
    
    report += f"""
## 生成时间
- 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    # 保存报告
    report_path = os.path.join(output_dir, 'training_statistics.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"统计报告已保存到: {report_path}")
    return report_path

def main():
    """主函数"""
    # 设置路径
    log_file = "/root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/MambaIR_Endo4IE_Overexp/train_MambaIR_Endo4IE_Overexp_20251007_125355.log"
    output_dir = "/root/autodl-tmp/MambaIR_Training_Backup_20251008/documentation"
    
    print("开始解析训练日志...")
    
    # 解析训练日志
    try:
        data = parse_training_log(log_file)
        print(f"成功解析 {len(data['psnr_values'])} 个PSNR数据点")
        print(f"成功解析 {len(data['pixel_losses'])} 个损失数据点")
        
        if not data['psnr_values']:
            print("警告: 未找到PSNR数据")
            return
        
        # 创建可视化图表
        print("生成可视化图表...")
        viz_path = create_visualization(data, output_dir)
        
        # 生成统计报告
        print("生成统计报告...")
        report_path = generate_statistics_report(data, output_dir)
        
        print("\n=== 可视化完成 ===")
        print(f"图表文件: {viz_path}")
        print(f"统计报告: {report_path}")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()