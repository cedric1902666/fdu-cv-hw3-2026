# 计算机视觉 HW3 期末作业

复旦大学 2026 春 — 2DGS/AIGC 三维重建（题目一）+ LeRobot ACT 跨环境泛化（题目二）。

**GitHub**：https://github.com/cedric1902666/fdu-cv-hw3-2026

## 仓库结构

```text
期末pj/
├── demo/                          # 演示视频（作业要求）
│   └── topic1_blender_scene_fusion.mp4
├── scripts/                       # 报告生成、权重打包
├── report_assets/                 # 报告配图
├── 物体A/ 物体B/ 物体C/ 背景/    # 题目一代码与说明
├── 题目二_ACT/                    # 题目二 ACT 训练与评估
├── report/                        # NeurIPS LaTeX 实验报告（作业 4.1 要求）
│   ├── HW3_report.tex             # 由脚本生成
│   ├── HW3_report.pdf             # 编译后提交
│   └── neurips_2023.sty           # NeurIPS 官方模板
└── HW3_model_weights.zip          # 权重包（本地生成，上传 Google Drive）
```

## 题目一：2DGS + AIGC + Blender 融合

| 物体 | 方法 | 关键路径 |
|------|------|----------|
| A 奶龙 | COLMAP + 2DGS | `物体A/object_a_deliverable/` |
| B 茶壶 | DreamFusion (threestudio) | `物体B/` |
| C 恐龙 | Magic123 (threestudio) | `物体C/` |
| 背景 | Mip-NeRF 360 garden + 2DGS | `背景/background_fusion_*/` |

**Blender 场景融合视频**：[`demo/topic1_blender_scene_fusion.mp4`](demo/topic1_blender_scene_fusion.mp4)  
（2DGS 背景 + 物体 A/B/C mesh，Blender 对齐渲染）

## 题目二：LeRobot ACT 跨环境泛化

详见 [`题目二_ACT/README.md`](题目二_ACT/README.md)。

| 步骤 | 命令 | 说明 |
|------|------|------|
| 训练 B-only | `.\scripts\train.ps1 b_only` | splitB |
| 训练 ABC | `.\scripts\train.ps1 abc` | splitABC |
| 评估 D | `.\scripts\eval.ps1` | Zero-shot splitD |

**splitD 结果**（`题目二_ACT/results/`）：

| 模型 | Action L1 | Success Rate 代理 |
|------|-----------|-------------------|
| b_only | 0.266 | 4.16% |
| abc | 0.254 | 5.76% |

## 环境

- **题目一**：阿里云 GPU 服务器（2DGS / threestudio）
- **题目二**：本地 Y9000P，RTX 4060 8GB，`lerobot==0.3.3`

## 复现

### 打包提交权重（题目一 + 题目二）

```powershell
cd 期末pj
python scripts/pack_hw3_weights.py
# 生成 HW3_model_weights.zip → 上传 Google Drive，链接写入报告
```

### 生成实验报告（NeurIPS LaTeX → PDF，作业 4.1 要求）

```powershell
cd 期末pj
python scripts/generate_hw3_latex_report.py   # 生成 report/HW3_report.tex + 配图
cd report
.\compile_report.ps1                          # xelatex 编译 → HW3_report.pdf
```

请在 `scripts/generate_hw3_latex_report.py` 中填写姓名、学号、Google Drive 权重链接后再生成。

（可选）Word 草稿：`python scripts/generate_hw3_report.py` → `HW3_实验报告.docx`

## 提交清单（对应 PDF 4.1–4.3）

- [ ] PDF 实验报告（`report/HW3_report.pdf`，NeurIPS LaTeX 模板）
- [ ] 本 GitHub 仓库（Public + README）
- [ ] Google Drive：`HW3_model_weights.zip`
- [ ] Blender 融合视频：`demo/topic1_blender_scene_fusion.mp4`
