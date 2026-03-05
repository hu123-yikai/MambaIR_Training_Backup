#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
训练结果查看器
用于显示生成的可视化图表
"""

import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import os

def display_training_visualization():
    """显示训练可视化图表"""
    
    # 图表文件路径
    viz_path = "/root/autodl-tmp/MambaIR_Training_Backup_20251008/documentation/training_visualization.png"
    
    if not os.path.exists(viz_path):
        print(f"错误: 找不到可视化图表文件 {viz_path}")
        return
    
    # 读取并显示图片
    try:
        img = mpimg.imread(viz_path)
        
        # 创建图形窗口
        plt.figure(figsize=(20, 15))
        plt.imshow(img)
        plt.axis('off')  # 不显示坐标轴
        plt.title('MambaIR 训练结果可视化', fontsize=16, pad=20)
        
        # 显示图片
        plt.tight_layout()
        plt.show()
        
        print("可视化图表已显示")
        print(f"图表文件位置: {viz_path}")
        
    except Exception as e:
        print(f"显示图表时出错: {e}")

def print_training_summary():
    """打印训练结果摘要"""
    
    stats_path = "/root/autodl-tmp/MambaIR_Training_Backup_20251008/documentation/training_statistics.md"
    
    if os.path.exists(stats_path):
        print("\n" + "="*60)
        print("训练统计摘要")
        print("="*60)
        
        with open(stats_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    else:
        print("统计报告文件不存在")

def main():
    """主函数"""
    print("MambaIR 训练结果查看器")
    print("-" * 40)
    
    # 显示统计摘要
    print_training_summary()
    
    # 显示可视化图表
    print("\n正在显示可视化图表...")
    display_training_visualization()

if __name__ == "__main__":
    main()