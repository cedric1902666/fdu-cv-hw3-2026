# 物体 A 交付包 — 奶龙多视角 2DGS 重建

## 任务说明
- **方法**：手机多视角拍摄 → COLMAP 位姿 → 2D Gaussian Splatting
- **环境**：conda `2dgs_bg`
- **数据路径**：`undistorted/`（COLMAP OPENCV 已去畸变为 PINHOLE）

## 训练指标（iter 30000）
| 指标 | 数值 |
|------|------|
| L1 | 0.01384 |
| PSNR | 33.57 dB |

## 目录结构

```
object_a_deliverable/
├── README.md                 # 本说明
├── REPORT_METRICS.txt        # 指标与命令记录
├── logs/train.log            # 训练日志
├── data/
│   ├── images/               # 原始输入图 159 张
│   ├── sparse/0/             # 原始 COLMAP 稀疏重建
│   └── undistorted_sparse/0/ # 去畸变后 COLMAP（训练用）
├── models/
│   ├── point_cloud_30000.ply # 最终 2DGS 高斯模型
│   ├── fuse_post.ply         # TSDF mesh（后处理）
│   └── chkpnt30000.pth       # 训练 checkpoint（可续训）
├── results/
│   ├── renders/              # 各视角渲染图
│   ├── gt/                   # 对应真值图
│   ├── render_traj_color.mp4 # 环绕漫游视频
│   └── render_traj_depth.mp4
├── config/
│   ├── cfg_args
│   └── cameras.json
├── code/2dgs/                # 2DGS 代码（无 .git）
└── scripts/commands.sh       # 复现用命令
```

## 查看方式
- **PNG**：`results/renders/` 与 `results/gt/`
- **视频**：`results/*.mp4`
- **3D 高斯**：上传 `models/point_cloud_30000.ply` 至 https://superspl.at/editor
- **Mesh**：MeshLab / Blender 打开 `fuse_post.ply`

## 未打入包的内容（体积过大，服务器仍保留）
- `output/**/vis/` 中间可视化帧
- `chkpnt7000.pth`, `chkpnt15000.pth`
- `fuse.ply`（未后处理 mesh，已有 fuse_post）
- `point_cloud/iteration_7000/`

服务器原路径：`~/final_task1/object_a/`
