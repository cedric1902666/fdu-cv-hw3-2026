# 题目一 — 背景场景重建（2DGS + Mip-NeRF 360）

从 Mip-NeRF 360 数据集中选取场景，使用 **2D Gaussian Splatting (2DGS)** 重建统一背景环境，供后续与物体 A/B/C 融合渲染使用。

## 目录结构

```
background/
├── 2dgs/              -> ../object_a/2dgs（2DGS 官方代码）
├── data/mipnerf360/   # 下载的数据集
│   └── garden/
├── output/            # 训练输出（点云、checkpoint、mesh）
├── setup_env_cn.sh    # 一键安装 conda 环境 2dgs_bg
├── download_data.sh   # 下载 Mip-NeRF 360
├── train.sh           # 训练背景
├── render.sh          # 渲染与 mesh 导出
└── activate_env.sh    # 激活环境
```

## 快速开始

```bash
cd /root/final_task1/background

# 1. 安装专用环境（需 NVIDIA GPU + CUDA）
bash setup_env_cn.sh

# 2. 下载数据集（默认 garden，约需下载 12GB 后仅保留单场景）
bash download_data.sh garden
# 也可选: bicycle counter bonsai kitchen room stump

# 3. 训练（-r 4 使用 images_4 降采样，约 6–8GB 显存）
bash train.sh garden 4

# 4. 渲染与导出 mesh
bash render.sh garden
```

## 环境说明

| 项目 | 值 |
|------|-----|
| Conda 环境名 | `2dgs_bg` |
| Python | 3.8 |
| PyTorch | 2.0.1+cu118 |
| 与 object_a 隔离 | 独立环境，代码共用 `object_a/2dgs` |

## 场景选择建议

| 场景 | 特点 | 显存建议 |
|------|------|----------|
| **garden**（默认） | 室外花园，无界场景，适合融合演示 | `-r 4` |
| bicycle | 室外，细节丰富 | `-r 4` |
| counter | 室内台面，范围较小 | `-r 2` 或 `-r 4` |

## 训练参数说明

- `--depth_ratio 0`：无界/大场景使用均值深度，减少 disk-aliasing（2DGS 官方建议）
- `-r 4`：使用 `images_4` 目录（1/4 分辨率），平衡质量与显存
- `--eval`：按 Mip-NeRF 360 标准划分 train/test

## 输出物（供融合阶段使用）

训练完成后 `output/garden/` 包含：

- `point_cloud/iteration_*/point_cloud.ply` — 2DGS 高斯面片，可直接用于代码级拼接
- `cameras.json` / `cfg_args` — 相机与训练配置
- `fuse.ply`（render.sh 后）— 无界 TSDF 融合 mesh

## 常见问题

**Q: 显存不足？**  
增大 `-r`（如 8），或使用 `train.sh garden 8`。

**Q: 无 GPU 能否安装？**  
CUDA 扩展编译需要 GPU 驱动；可在 AutoDL 等云平台运行 `setup_env_cn.sh`。

**Q: 如何换场景？**  
`bash download_data.sh bicycle && bash train.sh bicycle 4`
