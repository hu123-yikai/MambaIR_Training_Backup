#!/bin/bash

# MambaIR继续训练启动脚本
# 使用方法: ./start_training.sh

echo "🚀 启动MambaIR继续训练..."
echo "📋 配置文件: configs/train_continue.yml"
echo "⏰ 开始时间: $(date)"

# 激活conda环境（如果需要）
# source activate your_env_name

# 切换到训练目录
cd /root/autodl-tmp/MambaIR-main/MambaIR-main

# 启动训练
python basicsr/train.py -opt /root/autodl-tmp/MambaIR_Training_Backup_20251008/configs/train_continue.yml

echo "✅ 训练完成: $(date)"