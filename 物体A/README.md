# 物体 A：奶龙（真实多视角 + COLMAP）

真实环绕视频 `奶龙环绕.mp4` → 抽帧 → COLMAP 稀疏重建（本地已完成）。

## 目录说明

| 路径 | 内容 |
|------|------|
| `images/` | 159 张抽帧图像（每 5 帧 1 张，长边 960px） |
| `sparse/0/` | COLMAP 结果：`cameras.bin`、`images.bin`、`points3D.bin`（159/159 注册） |
| `colmap/database.db` | COLMAP 数据库（可选，2DGS 一般不需要） |

## 与服务器对应

服务器路径：`~/final_task1/object_a/`

上传时只需 `images/` + `sparse/0/`（与 `nailong_colmap_for_2dgs.zip` 内容一致）。

## 下一步（2DGS）

在服务器上对 `object_a` 目录运行 2D Gaussian Splatting 训练即可。
