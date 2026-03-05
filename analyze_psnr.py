#!/usr/bin/env python3
"""
PSNR趋势分析脚本
"""

import re
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def parse_psnr_data(log_file):
    """解析日志文件中的PSNR数据"""
    psnr_data = []
    iterations = []
    best_psnr_data = []
    
    with open(log_file, 'r') as f:
        for line in f:
            # 匹配格式: # psnr: 27.0945        Best: 27.0945 @ 502000 iter
            if '# psnr:' in line and 'Best:' in line:
                # 提取当前PSNR
                psnr_match = re.search(r'# psnr:\s*([\d.]+)', line)
                if psnr_match:
                    current_psnr = float(psnr_match.group(1))
                    
                    # 提取最佳PSNR和迭代次数
                    best_match = re.search(r'Best:\s*([\d.]+)\s*@\s*(\d+)', line)
                    if best_match:
                        best_psnr = float(best_match.group(1))
                        iteration = int(best_match.group(2))
                        
                        iterations.append(iteration)
                        psnr_data.append(current_psnr)
                        best_psnr_data.append(best_psnr)
    
    return iterations, psnr_data, best_psnr_data

def analyze_psnr_trend(iterations, psnr_data, best_psnr_data):
    """分析PSNR趋势"""
    print("=== PSNR趋势分析 ===")
    print(f"总验证次数: {len(psnr_data)}")
    print(f"迭代范围: {min(iterations):,} - {max(iterations):,}")
    print(f"当前PSNR: {psnr_data[-1]:.4f} dB")
    print(f"最佳PSNR: {max(best_psnr_data):.4f} dB")
    print(f"平均PSNR: {np.mean(psnr_data):.4f} dB")
    print(f"PSNR标准差: {np.std(psnr_data):.4f} dB")
    
    # 分析最近的趋势
    recent_count = min(20, len(psnr_data))
    recent_psnr = psnr_data[-recent_count:]
    recent_mean = np.mean(recent_psnr)
    
    print(f"\n最近{recent_count}次验证:")
    print(f"平均PSNR: {recent_mean:.4f} dB")
    print(f"最高PSNR: {max(recent_psnr):.4f} dB")
    print(f"最低PSNR: {min(recent_psnr):.4f} dB")
    
    # 检查是否停滞
    if len(psnr_data) >= 10:
        last_10 = psnr_data[-10:]
        trend = np.polyfit(range(len(last_10)), last_10, 1)[0]
        print(f"最近10次验证趋势斜率: {trend:.6f}")
        
        if abs(trend) < 0.001:
            print("⚠️  PSNR可能已经停滞")
        elif trend > 0:
            print("📈 PSNR呈上升趋势")
        else:
            print("📉 PSNR呈下降趋势")
    
    return recent_mean, max(best_psnr_data)

def plot_psnr_trend(iterations, psnr_data, best_psnr_data):
    """绘制PSNR趋势图"""
    plt.figure(figsize=(12, 8))
    
    # 转换迭代次数为千次
    iter_k = [i/1000 for i in iterations]
    
    plt.subplot(2, 1, 1)
    plt.plot(iter_k, psnr_data, 'b-', alpha=0.7, label='当前PSNR')
    plt.plot(iter_k, best_psnr_data, 'r-', linewidth=2, label='最佳PSNR')
    plt.xlabel('迭代次数 (K)')
    plt.ylabel('PSNR (dB)')
    plt.title('PSNR变化趋势')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 最近的趋势
    plt.subplot(2, 1, 2)
    recent_count = min(50, len(psnr_data))
    recent_iter = iter_k[-recent_count:]
    recent_psnr = psnr_data[-recent_count:]
    
    plt.plot(recent_iter, recent_psnr, 'g-o', markersize=3, label=f'最近{recent_count}次验证')
    plt.xlabel('迭代次数 (K)')
    plt.ylabel('PSNR (dB)')
    plt.title('最近PSNR变化')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('psnr_analysis.png', dpi=150, bbox_inches='tight')
    print(f"\n📊 PSNR趋势图已保存为: psnr_analysis.png")
    
    return 'psnr_analysis.png'

def main():
    log_file = "/root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/MambaIR_Endo4IE_Overexp/train_MambaIR_Endo4IE_Overexp_20251014_095944.log"
    
    print("🔍 解析训练日志...")
    iterations, psnr_data, best_psnr_data = parse_psnr_data(log_file)
    
    if not psnr_data:
        print("❌ 未找到PSNR数据")
        return
    
    print(f"✅ 找到 {len(psnr_data)} 个PSNR数据点")
    
    # 分析趋势
    recent_mean, best_psnr = analyze_psnr_trend(iterations, psnr_data, best_psnr_data)
    
    # 绘制图表
    plot_file = plot_psnr_trend(iterations, psnr_data, best_psnr_data)
    
    # 给出建议
    print("\n=== 训练建议 ===")
    if best_psnr > 27.2:
        print("✅ 模型性能已经很好 (PSNR > 27.2 dB)")
    elif best_psnr > 27.0:
        print("🔶 模型性能良好 (PSNR > 27.0 dB)")
    else:
        print("🔴 模型性能有待提升 (PSNR < 27.0 dB)")
    
    # 检查最近的表现
    if len(psnr_data) >= 10:
        last_10_std = np.std(psnr_data[-10:])
        if last_10_std < 0.05:
            print("⚠️  最近10次验证PSNR波动很小，可能已收敛")
        elif last_10_std > 0.1:
            print("📊 PSNR波动较大，训练可能不稳定")

if __name__ == "__main__":
    main()