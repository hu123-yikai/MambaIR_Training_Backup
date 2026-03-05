#!/usr/bin/env python3
"""
详细的MambaIR训练分析脚本
重新评估训练状态和收敛情况
"""

import re
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def analyze_training_convergence():
    """分析训练收敛情况"""
    
    log_file = "/root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/MambaIR_Endo4IE_Overexp/train_MambaIR_Endo4IE_Overexp_20251007_125355.log"
    
    print("🔍 MambaIR训练收敛性分析")
    print("=" * 50)
    
    # 解析PSNR数据
    psnr_data = []
    iteration_data = []
    best_psnr_data = []
    
    with open(log_file, 'r') as f:
        for line in f:
            # 匹配PSNR行
            psnr_match = re.search(r'# psnr: ([\d.]+)\s+Best: ([\d.]+) @ (\d+) iter', line)
            if psnr_match:
                current_psnr = float(psnr_match.group(1))
                best_psnr = float(psnr_match.group(2))
                best_iter = int(psnr_match.group(3))
                
                # 从前面的行中提取迭代次数
                # 需要找到对应的迭代信息
                psnr_data.append(current_psnr)
                best_psnr_data.append(best_psnr)
    
    # 重新解析获取迭代次数
    iterations = []
    psnr_values = []
    best_psnr_values = []
    best_iterations = []
    
    with open(log_file, 'r') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines):
        # 查找验证行
        if "Validation Endo4IE_Overexp_val" in line:
            # 查找下一行的PSNR
            if i + 1 < len(lines):
                next_line = lines[i + 1]
                psnr_match = re.search(r'# psnr: ([\d.]+)\s+Best: ([\d.]+) @ (\d+) iter', next_line)
                if psnr_match:
                    current_psnr = float(psnr_match.group(1))
                    best_psnr = float(psnr_match.group(2))
                    best_iter = int(psnr_match.group(3))
                    
                    # 从前面的行中查找迭代次数
                    for j in range(max(0, i-10), i):
                        iter_match = re.search(r'iter:\s*(\d+,?\d*)', lines[j])
                        if iter_match:
                            iter_num = int(iter_match.group(1).replace(',', ''))
                            iterations.append(iter_num)
                            psnr_values.append(current_psnr)
                            best_psnr_values.append(best_psnr)
                            best_iterations.append(best_iter)
                            break
    
    if not iterations:
        print("❌ 无法解析迭代数据，使用序列号代替")
        iterations = list(range(len(psnr_data)))
        psnr_values = psnr_data
        best_psnr_values = best_psnr_data
    
    print(f"📊 解析到 {len(psnr_values)} 个验证点")
    
    if len(psnr_values) < 5:
        print("⚠️  数据点太少，无法进行有效分析")
        return
    
    # 转换为numpy数组进行分析
    iterations = np.array(iterations)
    psnr_values = np.array(psnr_values)
    best_psnr_values = np.array(best_psnr_values)
    
    # 分析收敛性
    print("\n🎯 收敛性分析:")
    print("-" * 30)
    
    # 1. 最后10个点的趋势
    last_10_psnr = psnr_values[-10:] if len(psnr_values) >= 10 else psnr_values
    last_10_iter = iterations[-10:] if len(iterations) >= 10 else iterations
    
    # 计算趋势
    if len(last_10_psnr) > 1:
        trend_slope = np.polyfit(range(len(last_10_psnr)), last_10_psnr, 1)[0]
        print(f"📈 最后10个点的趋势斜率: {trend_slope:.6f} dB/step")
        
        if abs(trend_slope) < 0.001:
            convergence_status = "✅ 已收敛 (趋势平稳)"
        elif trend_slope > 0.001:
            convergence_status = "📈 仍在上升 (未完全收敛)"
        else:
            convergence_status = "📉 性能下降"
    else:
        convergence_status = "❓ 数据不足"
    
    print(f"🔍 收敛状态: {convergence_status}")
    
    # 2. 最佳PSNR分析
    max_psnr = np.max(psnr_values)
    max_psnr_idx = np.argmax(psnr_values)
    final_psnr = psnr_values[-1]
    
    print(f"🏆 最高PSNR: {max_psnr:.4f} dB (第{max_psnr_idx+1}个验证点)")
    print(f"🎯 最终PSNR: {final_psnr:.4f} dB")
    print(f"📊 PSNR差距: {max_psnr - final_psnr:.4f} dB")
    
    # 3. 稳定性分析
    psnr_std = np.std(last_10_psnr)
    psnr_range = np.max(last_10_psnr) - np.min(last_10_psnr)
    
    print(f"📏 最后10点标准差: {psnr_std:.4f} dB")
    print(f"📐 最后10点范围: {psnr_range:.4f} dB")
    
    if psnr_std < 0.05:
        stability_status = "✅ 非常稳定"
    elif psnr_std < 0.1:
        stability_status = "✅ 相对稳定"
    else:
        stability_status = "⚠️  波动较大"
    
    print(f"🎯 稳定性评估: {stability_status}")
    
    # 4. 训练建议
    print(f"\n💡 训练状态评估:")
    print("-" * 30)
    
    # 检查最佳PSNR出现的位置
    best_psnr_global = np.max(best_psnr_values)
    best_iter_global = best_iterations[np.argmax(best_psnr_values)]
    final_iter = iterations[-1] if len(iterations) > 0 else 500000
    
    print(f"🏆 全局最佳PSNR: {best_psnr_global:.4f} dB @ {best_iter_global} iter")
    print(f"🏁 训练结束迭代: {final_iter} iter")
    
    iterations_since_best = final_iter - best_iter_global
    print(f"⏰ 距离最佳性能: {iterations_since_best} iterations")
    
    # 综合判断
    if iterations_since_best > 30000:  # 超过30k迭代没有改进
        if abs(trend_slope) < 0.001 and psnr_std < 0.1:
            training_status = "✅ 训练已收敛，可以结束"
        else:
            training_status = "⚠️  可能过拟合，建议早停"
    elif abs(trend_slope) > 0.001:
        training_status = "📈 仍有改进空间，建议继续训练"
    else:
        training_status = "✅ 训练状态良好"
    
    print(f"🎯 训练建议: {training_status}")
    
    # 生成详细的收敛图表
    create_convergence_plot(iterations, psnr_values, best_psnr_values, best_iterations)
    
    return {
        'convergence_status': convergence_status,
        'training_status': training_status,
        'max_psnr': max_psnr,
        'final_psnr': final_psnr,
        'trend_slope': trend_slope if 'trend_slope' in locals() else 0,
        'stability': stability_status,
        'iterations_since_best': iterations_since_best
    }

def create_convergence_plot(iterations, psnr_values, best_psnr_values, best_iterations):
    """创建收敛分析图表"""
    
    plt.style.use('default')
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('MambaIR训练收敛性详细分析', fontsize=16, fontweight='bold')
    
    # 1. PSNR趋势图
    ax1.plot(range(len(psnr_values)), psnr_values, 'b-', linewidth=2, label='当前PSNR', alpha=0.8)
    ax1.plot(range(len(best_psnr_values)), best_psnr_values, 'r--', linewidth=2, label='历史最佳PSNR', alpha=0.8)
    ax1.set_title('PSNR变化趋势', fontweight='bold')
    ax1.set_xlabel('验证次数')
    ax1.set_ylabel('PSNR (dB)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 标记最高点
    max_idx = np.argmax(psnr_values)
    ax1.annotate(f'最高: {psnr_values[max_idx]:.4f}', 
                xy=(max_idx, psnr_values[max_idx]), 
                xytext=(max_idx+2, psnr_values[max_idx]+0.05),
                arrowprops=dict(arrowstyle='->', color='red'),
                fontsize=10, color='red')
    
    # 2. 最后20个点的详细视图
    last_20_psnr = psnr_values[-20:] if len(psnr_values) >= 20 else psnr_values
    ax2.plot(range(len(last_20_psnr)), last_20_psnr, 'g-o', linewidth=2, markersize=4)
    ax2.set_title('最后20个验证点 (收敛性检查)', fontweight='bold')
    ax2.set_xlabel('最近验证次数')
    ax2.set_ylabel('PSNR (dB)')
    ax2.grid(True, alpha=0.3)
    
    # 添加趋势线
    if len(last_20_psnr) > 1:
        z = np.polyfit(range(len(last_20_psnr)), last_20_psnr, 1)
        p = np.poly1d(z)
        ax2.plot(range(len(last_20_psnr)), p(range(len(last_20_psnr))), "r--", alpha=0.8, linewidth=1)
        ax2.text(0.05, 0.95, f'趋势斜率: {z[0]:.6f}', transform=ax2.transAxes, 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7))
    
    # 3. PSNR分布直方图
    ax3.hist(psnr_values, bins=15, alpha=0.7, color='skyblue', edgecolor='black')
    ax3.axvline(np.mean(psnr_values), color='red', linestyle='--', linewidth=2, label=f'均值: {np.mean(psnr_values):.4f}')
    ax3.axvline(np.median(psnr_values), color='green', linestyle='--', linewidth=2, label=f'中位数: {np.median(psnr_values):.4f}')
    ax3.set_title('PSNR分布', fontweight='bold')
    ax3.set_xlabel('PSNR (dB)')
    ax3.set_ylabel('频次')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. 改进情况分析
    improvements = np.diff(psnr_values)
    ax4.plot(range(1, len(psnr_values)), improvements, 'purple', linewidth=1, alpha=0.7)
    ax4.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    ax4.fill_between(range(1, len(psnr_values)), improvements, 0, 
                     where=(improvements > 0), color='green', alpha=0.3, label='改进')
    ax4.fill_between(range(1, len(psnr_values)), improvements, 0, 
                     where=(improvements <= 0), color='red', alpha=0.3, label='退化')
    ax4.set_title('逐步改进情况', fontweight='bold')
    ax4.set_xlabel('验证次数')
    ax4.set_ylabel('PSNR变化 (dB)')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # 保存图表
    output_path = "/root/autodl-tmp/MambaIR_Training_Backup_20251008/documentation/convergence_analysis.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n📊 收敛分析图表已保存: {output_path}")
    
    return output_path

if __name__ == "__main__":
    try:
        result = analyze_training_convergence()
        print(f"\n✅ 分析完成!")
    except Exception as e:
        print(f"❌ 分析过程中出错: {e}")
        import traceback
        traceback.print_exc()