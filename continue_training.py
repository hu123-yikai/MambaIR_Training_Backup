#!/usr/bin/env python3
"""
MambaIR继续训练脚本
包含早停策略和性能监控功能
"""

import os
import sys
import subprocess
import time
import re
from pathlib import Path
import argparse

class TrainingMonitor:
    def __init__(self, log_file, patience=10, min_delta=0.001):
        self.log_file = log_file
        self.patience = patience  # 连续多少次验证无改善则停止
        self.min_delta = min_delta  # 最小改善阈值
        self.best_psnr = 0.0
        self.no_improve_count = 0
        self.validation_count = 0
        
    def parse_latest_psnr(self):
        """从日志文件中解析最新的PSNR值"""
        if not os.path.exists(self.log_file):
            return None
            
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                
            # 从后往前查找最新的PSNR值
            for line in reversed(lines):
                if 'psnr:' in line.lower() and 'best:' in line.lower():
                    # 匹配格式: psnr: 27.0618 (Best: 27.1985 @ iter 468000)
                    match = re.search(r'psnr:\s*([\d.]+)', line, re.IGNORECASE)
                    if match:
                        return float(match.group(1))
            return None
        except Exception as e:
            print(f"解析PSNR时出错: {e}")
            return None
    
    def check_early_stopping(self):
        """检查是否应该早停"""
        current_psnr = self.parse_latest_psnr()
        if current_psnr is None:
            return False
            
        self.validation_count += 1
        
        # 检查是否有改善
        if current_psnr > self.best_psnr + self.min_delta:
            self.best_psnr = current_psnr
            self.no_improve_count = 0
            print(f"✅ 性能改善! 当前最佳PSNR: {self.best_psnr:.4f}")
        else:
            self.no_improve_count += 1
            print(f"⚠️  连续 {self.no_improve_count}/{self.patience} 次无改善 (当前PSNR: {current_psnr:.4f}, 最佳: {self.best_psnr:.4f})")
        
        # 判断是否需要早停
        if self.no_improve_count >= self.patience:
            print(f"🛑 触发早停! 连续 {self.patience} 次验证无改善")
            return True
            
        return False

def start_training(config_path, monitor_interval=300):
    """启动训练并监控"""
    print("🚀 开始继续训练 MambaIR...")
    print(f"📋 配置文件: {config_path}")
    print(f"⏰ 监控间隔: {monitor_interval}秒")
    
    # 构建训练命令
    train_script = "/root/autodl-tmp/MambaIR-main/MambaIR-main/basicsr/train.py"
    cmd = [sys.executable, train_script, "-opt", config_path]
    
    # 启动训练进程
    print(f"🔧 执行命令: {' '.join(cmd)}")
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        universal_newlines=True,
        bufsize=1
    )
    
    # 等待日志文件生成
    log_dir = "/root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/MambaIR_Endo4IE_Overexp_Continue"
    log_pattern = "train_MambaIR_Endo4IE_Overexp_Continue_*.log"
    
    print("⏳ 等待训练日志文件生成...")
    log_file = None
    for _ in range(60):  # 等待最多60秒
        log_files = list(Path(log_dir).glob(log_pattern))
        if log_files:
            log_file = str(sorted(log_files)[-1])  # 选择最新的日志文件
            break
        time.sleep(1)
    
    if not log_file:
        print("❌ 未找到训练日志文件，无法启用早停监控")
        # 仍然继续训练，但没有早停功能
        process.wait()
        return
    
    print(f"📄 找到日志文件: {log_file}")
    
    # 初始化监控器
    monitor = TrainingMonitor(log_file, patience=10, min_delta=0.001)
    
    print("🔍 开始监控训练进程...")
    try:
        while process.poll() is None:
            time.sleep(monitor_interval)
            
            # 检查早停条件
            if monitor.check_early_stopping():
                print("🛑 执行早停，终止训练进程...")
                process.terminate()
                process.wait()
                break
                
            print(f"📊 训练继续中... (验证次数: {monitor.validation_count})")
    
    except KeyboardInterrupt:
        print("\n⚠️  收到中断信号，正在停止训练...")
        process.terminate()
        process.wait()
    
    print("✅ 训练监控结束")

def main():
    parser = argparse.ArgumentParser(description="MambaIR继续训练脚本")
    parser.add_argument(
        "--config", 
        default="/root/autodl-tmp/MambaIR_Training_Backup_20251008/configs/train_continue.yml",
        help="训练配置文件路径"
    )
    parser.add_argument(
        "--monitor-interval", 
        type=int, 
        default=300,
        help="监控间隔（秒）"
    )
    
    args = parser.parse_args()
    
    # 检查配置文件是否存在
    if not os.path.exists(args.config):
        print(f"❌ 配置文件不存在: {args.config}")
        return 1
    
    # 检查训练脚本是否存在
    train_script = "/root/autodl-tmp/MambaIR-main/MambaIR-main/basicsr/train.py"
    if not os.path.exists(train_script):
        print(f"❌ 训练脚本不存在: {train_script}")
        return 1
    
    # 开始训练
    start_training(args.config, args.monitor_interval)
    return 0

if __name__ == "__main__":
    exit(main())