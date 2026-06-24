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
