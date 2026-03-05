# MambaIR 继续训练指南

## 📋 概述

基于之前的训练分析，模型在500,000次迭代后尚未完全收敛，PSNR曲线仍呈上升趋势。本指南提供了继续训练的完整方案。

## 🎯 训练目标

- **目标迭代数**: 700,000次 (增加200,000次)
- **早停策略**: 连续20,000次迭代无改善则停止
- **学习率调度**: 在550,000、600,000、650,000次迭代时衰减

## 📁 文件结构

```
MambaIR_Training_Backup_20251008/
├── configs/
│   └── train_continue.yml          # 继续训练配置文件
├── continue_training.py            # 智能训练脚本（含早停）
├── start_training.sh              # 简单启动脚本
├── monitor_training.py            # 训练监控脚本
└── README_继续训练.md             # 本文档
```

## 🚀 启动方法

### 方法1: 使用智能训练脚本（推荐）

```bash
cd /root/autodl-tmp/MambaIR_Training_Backup_20251008
python continue_training.py
```

**特点:**
- ✅ 自动早停策略
- ✅ 实时PSNR监控
- ✅ 智能性能跟踪
- ✅ 异常处理

### 方法2: 使用简单启动脚本

```bash
cd /root/autodl-tmp/MambaIR_Training_Backup_20251008
./start_training.sh
```

**特点:**
- ✅ 简单直接
- ❌ 无早停功能
- ❌ 需手动监控

### 方法3: 直接命令行

```bash
cd /root/autodl-tmp/MambaIR-main/MambaIR-main
python basicsr/train.py -opt /root/autodl-tmp/MambaIR_Training_Backup_20251008/configs/train_continue.yml
```

## 📊 训练监控

### 独立监控脚本

在另一个终端中运行监控脚本：

```bash
cd /root/autodl-tmp/MambaIR_Training_Backup_20251008
python monitor_training.py
```

**监控功能:**
- 📈 实时PSNR趋势图
- 📊 性能统计分析
- 🔍 收敛状态检测
- 💾 自动保存图表

### 监控参数

- **检查间隔**: 60秒
- **趋势分析**: 最近5个验证点
- **图表更新**: 每次检测时自动更新

## ⚙️ 配置详情

### 主要配置变更

```yaml
# 训练迭代数
total_iter: 700000  # 从500000增加到700000

# 恢复检查点
resume_state: training_states/500000.state

# 学习率调度
lr_scheduler:
  milestones: [250000, 400000, 450000, 475000, 550000, 600000, 650000]
  gamma: 0.5

# 早停参数（在脚本中实现）
early_stopping:
  patience: 10        # 连续10次验证无改善
  min_delta: 0.001    # 最小改善阈值
  monitor: 'psnr'     # 监控指标
  mode: 'max'         # 最大化PSNR
```

## 📈 预期结果

### 性能预期

- **当前最佳PSNR**: 27.1985 dB
- **预期改善**: 0.5-1.0 dB
- **目标PSNR**: 28.0+ dB

### 训练时间估算

- **剩余迭代**: 200,000次
- **预计时间**: 约8-12小时（取决于硬件）
- **检查点保存**: 每10,000次迭代

## 🔧 故障排除

### 常见问题

1. **内存不足**
   ```bash
   # 减少batch_size或使用梯度累积
   # 在train_continue.yml中调整
   ```

2. **CUDA错误**
   ```bash
   # 检查GPU状态
   nvidia-smi
   # 重启训练
   ```

3. **日志文件未找到**
   ```bash
   # 检查实验目录
   ls /root/autodl-tmp/MambaIR-main/MambaIR-main/experiments/
   ```

### 紧急停止

```bash
# 查找训练进程
ps aux | grep train.py
# 终止进程
kill -9 <PID>
```

## 📋 检查清单

训练前确认：

- [ ] 配置文件语法正确
- [ ] 检查点文件存在 (500000.state)
- [ ] GPU内存充足
- [ ] 磁盘空间充足 (>10GB)
- [ ] Python环境正常

训练中监控：

- [ ] PSNR是否持续改善
- [ ] 内存使用是否稳定
- [ ] 日志文件正常写入
- [ ] 检查点正常保存

## 🎯 成功标准

训练成功的标志：

1. **收敛达成**: PSNR曲线趋于平稳
2. **性能提升**: 超越当前最佳27.1985 dB
3. **稳定训练**: 无异常中断或错误
4. **早停触发**: 自动检测到收敛并停止

## 📞 支持

如遇问题，请检查：

1. 训练日志文件
2. 系统资源使用情况
3. 配置文件设置
4. 环境依赖完整性

---

**祝训练顺利！** 🚀