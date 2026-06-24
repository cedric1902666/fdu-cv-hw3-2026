#!/bin/bash
# 物体 A 复现命令摘要

# 1. 去畸变（若 COLMAP 为 OPENCV 模型）
colmap image_undistorter \
  --image_path object_a/images \
  --input_path object_a/sparse/0 \
  --output_path object_a/undistorted \
  --output_type COLMAP
mkdir -p object_a/undistorted/sparse/0
mv object_a/undistorted/sparse/*.bin object_a/undistorted/sparse/0/

# 2. 训练
conda activate 2dgs_bg
cd object_a/2dgs
python train.py \
  -s ../undistorted \
  -m ../output \
  --iterations 30000 \
  --checkpoint_iterations 7000 15000 30000

# 3. 渲染 PNG
python render.py -m ../output -s ../undistorted --skip_mesh --skip_test

# 4. 漫游视频
python render.py -m ../output -s ../undistorted --skip_mesh --skip_train --skip_test --render_path
