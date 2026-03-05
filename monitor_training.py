#!/usr/bin/env python3
"""
MambaIR训练监控脚本
实时跟踪PSNR变化和收敛状态
"""

import os
import time
import re
import matplotlib.pyplot as plt
from pathlib import Path
import argparse
from datetime import datetime

class PSNRMonitor:
    def __init__(self, log_file, output_dir="monitoring_output"):
        self.log_file = log_file
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.psnr_history = []
        self.iteration_history = []
        self.best_psnr = 0.0
        self.best_iteration = 0
        
    def parse_log_file(self):
        """解析日志文件，提取PSNR数据"""
        if not os.path.exists(self.log_file):
            return False
            
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
            
            new_data = False
            for line in lines:
                if 'psnr:' in line.lower() and 'best:' in line.lower():
                    # 匹配格式: 2025-01-08 00:18:59,XXX INFO: [MambaIR_Endo4IE_Overexp][epoch:  1, iter:499,700, lr:(1.000e-05,)] psnr: 27.0618 (Best: 27.1985 @ iter 468000)
                    
                    # 提取当前迭代次数
                    iter_match = re.search(r'iter:\s*(\d+(?:,\d+)*)', line)
                    if iter_match:
                        current_iter = int(iter_match.group(1).replace(',', ''))
                        
                        # 检查是否是新数据
                        if not self.iteration_history or current_iter > max(self.iteration_history):
                            # 提取当前PSNR
                            psnr_match = re.search(r'psnr:\s*([\d.]+)', line, re.IGNORECASE)
                            if psnr_match:
                                current_psnr = float(psnr_match.group(1))
                                
                                self.iteration_history.append(current_iter)
                                self.psnr_history.append(current_psnr)
                                
                                # 更新最佳PSNR
                                if current_psnr > self.best_psnr:
                                    self.best_psnr = current_psnr
                                    self.best_iteration = current_iter
                                
                                new_data = True
            
            return new_data
            
        except Exception as e:
            print(f"解析日志文件时出错: {e}")
            return False
    
    def generate_plot(self):
        """生成PSNR趋势图"""
        if len(self.psnr_history) < 2:
            return
            
        plt.figure(figsize=(12, 8))
        plt.plot(self.iteration_history, self.psnr_history, 'b-', linewidth=2, label='PSNR')
        plt.axhline(y=self.best_psnr, color='r', linestyle='--', alpha=0.7, label=f'最佳PSNR: {self.best_psnr:.4f}')
        
        plt.xlabel('迭代次数')
        plt.ylabel('PSNR (dB)')
        plt.title('MambaIR训练PSNR变化趋势')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # 保存图片
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plot_path = self.output_dir / f"psnr_trend_{timestamp}.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return plot_path
    
    def print_status(self):
        """打印当前状态"""
        if not self.psnr_history:
            print("📊 暂无PSNR数据")
            return
            
        current_psnr = self.psnr_history[-1]
        current_iter = self.iteration_history[-1]
        
        print(f"\n📊 训练状态更新 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   当前迭代: {current_iter:,}")
        print(f"   当前PSNR: {current_psnr:.4f} dB")
        print(f"   最佳PSNR: {self.best_psnr:.4f} dB (@ iter {self.best_iteration:,})")
        print(f"   总验证点: {len(self.psnr_history)}")
        
        # 分析最近趋势
        if len(self.psnr_history) >= 5:
            recent_trend = self.psnr_history[-5:]
            if recent_trend[-1] > recent_trend[0]:
                trend_status = "📈 上升"
            elif recent_trend[-1] < recent_trend[0]:
                trend_status = "📉 下降"
            else:
                trend_status = "➡️  稳定"
            print(f"   最近趋势: {trend_status}")
        
        print("-" * 50)

def monitor_training(log_pattern, check_interval=60, max_wait_time=300):
    """监控训练进程"""
    print("🔍 开始监控MambaIR训练...")
    print(f"📄 日志模式: {log_pattern}")
    print(f"⏰ 检查间隔: {check_interval}秒")
    
    # 等待日志文件出现
    print("⏳ 等待训练日志文件...")
    log_file = None
    wait_time = 0
    
    while wait_time < max_wait_time:
        log_files = list(Path().glob(log_pattern))
        if log_files:
            log_file = str(sorted(log_files)[-1])  # 选择最新的日志文件
            break
        time.sleep(5)
        wait_time += 5
        print(f"   等待中... ({wait_time}/{max_wait_time}秒)")
    
    if not log_file:
        print(f"❌ 在{max_wait_time}秒内未找到日志文件")
        return
    
    print(f"✅ 找到日志文件: {log_file}")
    
    # 初始化监控器
    monitor = PSNRMonitor(log_file)
    
    try:
        while True:
            # 解析日志文件
            if monitor.parse_log_file():
                monitor.print_status()
                
                # 生成趋势图
                plot_path = monitor.generate_plot()
                if plot_path:
                    print(f"📈 已更新趋势图: {plot_path}")
            
            time.sleep(check_interval)
            
    except KeyboardInterrupt:
        print("\n⚠️  监控已停止")
        
        # 生成最终报告
        if monitor.psnr_history:
            final_plot = monitor.generate_plot()
            print(f"📊 最终趋势图已保存: {final_plot}")

def main():
    parser = argparse.ArgumentParser(description="MambaIR训练监控脚本")
    parser.add_argument(
        "--log-pattern",
        default="/root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/MambaIR_Endo4IE_Overexp_Continue/train_*.log",
        help="训练日志文件模式"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="检查间隔（秒）"
    )
    parser.add_argument(
        "--wait-time",
        type=int,
        default=300,
        help="等待日志文件的最大时间（秒）"
    )
    
    args = parser.parse_args()
    
    monitor_training(args.log_pattern, args.interval, args.wait_time)

if __name__ == "__main__":
    main()