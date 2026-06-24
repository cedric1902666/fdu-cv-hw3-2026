#!/usr/bin/env bash
# 打包背景建模 + 融合 + 写报告所需全部文件（不含原始 Mip-NeRF360 数据集）
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT_DIR="${TASK_ROOT}/packs/background_fusion_${STAMP}"
ARCHIVE="${TASK_ROOT}/packs/background_fusion_${STAMP}.tar.gz"

mkdir -p "${OUT_DIR}"/{background/scripts,background/logs,fusion/assets,report/samples}

echo "==> 复制背景脚本与文档..."
cp "${SCRIPT_DIR}"/{setup_env_cn.sh,activate_env.sh,download_data.sh,train.sh,render.sh,README_env.md,pack_for_local.sh} \
  "${OUT_DIR}/background/scripts/"
[[ -f "${SCRIPT_DIR}/train.log" ]] && cp "${SCRIPT_DIR}/train.log" "${OUT_DIR}/background/logs/"

echo "==> 复制背景训练输出 (garden)..."
mkdir -p "${OUT_DIR}/background/output"
cp -a "${SCRIPT_DIR}/output/garden" "${OUT_DIR}/background/output/"

echo "==> 复制融合用 mesh / obj..."
cp "${SCRIPT_DIR}/output/garden/train/ours_30000/fuse_unbounded_post.ply" \
  "${OUT_DIR}/fusion/assets/background_garden_post.ply"
cp "${SCRIPT_DIR}/output/garden/train/ours_30000/fuse_unbounded.ply" \
  "${OUT_DIR}/fusion/assets/background_garden_raw.ply"
cp "${TASK_ROOT}/object_a/output/train/ours_30000/fuse_post.ply" \
  "${OUT_DIR}/fusion/assets/object_a_fuse_post.ply"
cp -a "${TASK_ROOT}/object_b/export/it10000-export" \
  "${OUT_DIR}/fusion/assets/object_b_teapot/"
cp -a "${TASK_ROOT}/threestudio/outputs/magic123-coarse-sd/object_c_rgba.png-a_cute_yellow_dinosaur_toy_figure_with_a_round_belly@20260602-005406/save/it10000-export" \
  "${OUT_DIR}/fusion/assets/object_c_dinosaur/"

echo "==> 复制物体 A 参考渲染 (报告用)..."
mkdir -p "${OUT_DIR}/report/object_a"
[[ -f "${TASK_ROOT}/object_a/output/traj/ours_30000/render_traj_color.mp4" ]] && \
  cp "${TASK_ROOT}/object_a/output/traj/ours_30000/render_traj_color.mp4" "${OUT_DIR}/report/object_a/"
[[ -d "${TASK_ROOT}/object_a/output/test/ours_30000/renders" ]] && \
  cp -r "${TASK_ROOT}/object_a/output/test/ours_30000/renders" "${OUT_DIR}/report/object_a/test_renders"

echo "==> 复制背景测试渲染样本..."
BG_TEST="${SCRIPT_DIR}/output/garden/test/ours_30000/renders"
if [[ -d "${BG_TEST}" ]]; then
  mkdir -p "${OUT_DIR}/report/samples/background_test_renders"
  ls "${BG_TEST}" | head -8 | while read -r f; do
    cp "${BG_TEST}/${f}" "${OUT_DIR}/report/samples/background_test_renders/"
  done
fi

echo "==> 生成报告摘要与 Blender 说明..."
cat > "${OUT_DIR}/report/BACKGROUND_METRICS.txt" << 'EOF'
背景场景 2DGS 重建 — garden (Mip-NeRF 360)
==========================================
数据集: Mip-NeRF 360 / garden
训练分辨率: images_4 (-r 4)
depth_ratio: 0 (无界场景均值深度)
总迭代: 30000

评估指标 (训练日志):
  [ITER 7000]  test L1=0.0323  PSNR=26.16  |  train L1=0.0259  PSNR=28.53
  [ITER 30000] test L1=0.0288  PSNR=27.03  |  train L1=0.0207  PSNR=30.38

训练耗时: 约 25 分钟 (NVIDIA L20, ~20 it/s)

主要输出:
  background/output/garden/point_cloud/iteration_30000/point_cloud.ply  (2DGS 高斯)
  background/output/garden/train/ours_30000/fuse_unbounded_post.ply       (融合用 mesh)
  background/output/garden/test/ours_30000/renders/                       (测试渲染)
EOF

cat > "${OUT_DIR}/report/BLENDER_FUSION.md" << 'EOF'
# Blender 场景融合指南

## 导入文件 (fusion/assets/)

| 角色 | 文件 | 说明 |
|------|------|------|
| 背景 | background_garden_post.ply | 推荐，已去小簇 |
| 物体 A | object_a_fuse_post.ply | 真实多视角 2DGS mesh |
| 物体 B | object_b_teapot/model.obj + texture_kd.jpg | 文本生成 |
| 物体 C | object_c_dinosaur/model.obj + texture_kd.jpg | 单图生成 |

## 步骤

1. File → Import → PLY：先导入背景，再导入 A
2. File → Import → OBJ：导入 B、C（保持相对路径以加载贴图）
3. 选中各物体：G 移动 / R 旋转 / S 缩放
4. N 面板 → View → Clip End 调大 (如 10000)
5. 添加 Camera，Keyframe 绕场景动画
6. Render → Render Animation 导出 mp4

## 报告写法

说明：2DGS 背景与高斯物体导出为 TSDF mesh，AIGC 物体导出为带纹理 OBJ，
在 Blender 中手工对齐尺度与位姿后渲染融合漫游视频。
EOF

cat > "${OUT_DIR}/README.txt" << EOF
期末作业 — 背景建模 + 融合打包
生成时间: ${STAMP}

目录结构:
  background/scripts/     环境与训练脚本
  background/output/garden/  完整 2DGS 训练输出
  background/logs/        训练日志
  fusion/assets/          Blender 融合用 mesh/obj
  report/                 指标摘要、样本图、Blender 说明

本地解压:
  tar -xzf background_fusion_${STAMP}.tar.gz

不包含: Mip-NeRF 360 原始数据集 (已训练完毕，无需再传)
EOF

echo "==> 压缩打包..."
mkdir -p "${TASK_ROOT}/packs"
tar -czf "${ARCHIVE}" -C "${TASK_ROOT}/packs" "background_fusion_${STAMP}"

echo ""
echo "============================================================"
echo "打包完成!"
echo "  目录: ${OUT_DIR}"
echo "  压缩包: ${ARCHIVE}"
du -sh "${OUT_DIR}" "${ARCHIVE}"
echo "============================================================"
echo "本地下载:"
echo "  scp root@你的服务器IP:${ARCHIVE} ."
echo "============================================================"
