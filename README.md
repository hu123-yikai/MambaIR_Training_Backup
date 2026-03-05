# MambaIR 训练备份 - 2025年10月8日

## 📁 目录结构

```
MambaIR_Training_Backup_20251008/
├── README.md                    # 本说明文档
├── models/                      # 训练模型文件
│   ├── net_g_500000.pth        # 最终模型 (推荐)
│   ├── net_g_468000.pth        # 最佳PSNR模型 (27.1985 dB)
│   ├── net_g_latest.pth        # 最新模型
│   └── net_g_*.pth             # 其他检查点模型
├── training_states/             # 训练状态文件
│   ├── 500000.state            # 最终训练状态
│   └── *.state                 # 其他检查点状态
├── logs/                        # 训练日志
│   ├── train_MambaIR_Endo4IE_Overexp_20251007_125355.log  # 最终训练日志
│   └── *.log                   # 历史训练日志
├── configs/                     # 配置文件
│   ├── train_Endo4IE_Overexp.yml    # 训练配置
│   └── train_resume.yml             # 恢复训练配置
├── tensorboard/                 # TensorBoard日志
│   └── MambaIR_Endo4IE_Overexp/    # 训练可视化数据
└── documentation/               # 文档
    └── training_summary.md      # 详细训练报告
```

## 🎯 快速开始

### 使用训练好的模型
```bash
# 推荐使用最佳PSNR模型
model_path = "models/net_g_468000.pth"

# 或使用最终训练模型
model_path = "models/net_g_500000.pth"
```

### 恢复训练
```bash
# 从最终状态恢复
python train.py -opt configs/train_resume.yml --resume_state training_states/500000.state

# 从特定检查点恢复
python train.py -opt configs/train_resume.yml --resume_state training_states/468000.state
```

### 查看训练可视化
```bash
tensorboard --logdir tensorboard/MambaIR_Endo4IE_Overexp
```

## 📊 关键信息

- **最佳PSNR**: 27.1985 dB (468,000迭代)
- **训练完成**: 500,000迭代
- **训练时长**: 11小时25分03秒
- **数据集**: Endo4IE 过曝光数据集
- **性能提升**: 相比原始训练提升0.1175 dB

## 📝 注意事项

1. **模型文件较大**: 每个.pth文件约63.5MB，总计约6.4GB
2. **状态文件更大**: 每个.state文件约127MB，总计约12.7GB
3. **完整备份**: 包含所有训练数据，支持完全重现
4. **推荐模型**: 使用`net_g_468000.pth`获得最佳性能

## 🔗 相关文档

- 详细训练报告: `documentation/training_summary.md`
- 原始项目: `/root/autodl-tmp/MambaIR-main/MambaIR-main/`
- 训练配置: `configs/train_Endo4IE_Overexp.yml`

---
**备份创建时间**: 2025-10-08 00:21:00
**备份大小**: 约19GB (模型+状态+日志)
**状态**: 完整备份 ✅