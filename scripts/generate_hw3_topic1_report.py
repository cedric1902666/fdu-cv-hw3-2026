"""生成 HW3 题目一（2DGS + AIGC 3D）Word 实验报告草稿。"""
from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report_assets" / "题目一"
OUT_DOCX = ROOT / "HW3_题目一_实验报告.docx"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def set_cell(cell, text: str, bold: bool = False) -> None:
    cell.text = text
    for p in cell.paragraphs:
        for r in p.runs:
            r.font.size = Pt(10.5)
            r.bold = bold


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        set_cell(table.rows[0].cells[j], h, bold=True)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            set_cell(table.rows[i].cells[j], val)


def parse_2dgs_loss(log_path: Path, total: int = 30000, step: int = 500) -> tuple[list[int], list[float]]:
    if not log_path.exists():
        return [], []
    text = log_path.read_text(encoding="utf-8", errors="ignore")
    pat = re.compile(r"\| (\d+)/" + str(total) + r".*?Loss=([\d.]+)")
    buckets: dict[int, float] = {}
    for m in pat.finditer(text):
        it, loss = int(m.group(1)), float(m.group(2))
        key = (it // step) * step
        buckets[key] = loss
    if not buckets:
        return [], []
    xs = sorted(buckets)
    ys = [buckets[k] for k in xs]
    return xs, ys


def plot_training_curves() -> Path:
    bg_log = ROOT / "背景" / "background_fusion_20260602_101154" / "background" / "logs" / "train.log"
    a_log = ROOT / "物体A" / "object_a_deliverable" / "logs" / "train.log"
    xs_a, ys_a = parse_2dgs_loss(a_log)
    xs_b, ys_b = parse_2dgs_loss(bg_log)

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    if xs_a:
        ax.plot(xs_a, ys_a, label="物体 A（奶龙，2DGS）", linewidth=2)
    if xs_b:
        ax.plot(xs_b, ys_b, label="背景 garden（2DGS）", linewidth=2)
    ax.set_xlabel("迭代次数")
    ax.set_ylabel("训练 Loss")
    ax.set_title("2DGS 训练 Loss 曲线（由 train.log 解析）")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    out = ASSETS / "fig_2dgs_loss_curves.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_comparison_bars() -> tuple[Path, Path]:
    labels = ["物体 A\n(多视角 2DGS)", "物体 B\n(文本 AIGC)", "物体 C\n(单图 AIGC)"]
    minutes = [11, 34, 36]
    psnr = [33.57, np.nan, np.nan]

    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    bars = ax.bar(labels, minutes, color=["#4C78A8", "#F58518", "#54A24B"])
    ax.set_ylabel("核心训练耗时（分钟）")
    ax.set_title("三种 3D 生成路径计算耗时对比（NVIDIA L20）")
    for b, v in zip(bars, minutes):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v} min", ha="center", va="bottom")
    fig.tight_layout()
    p1 = ASSETS / "fig_time_comparison.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close(fig)

    metrics = {
        "几何准确度": [5, 2, 3],
        "纹理细节": [5, 3, 4],
        "训练效率": [5, 2, 2],
    }
    x = np.arange(len(labels))
    width = 0.25
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for i, (name, vals) in enumerate(metrics.items()):
        ax.bar(x + (i - 1) * width, vals, width, label=name)
    ax.set_ylim(0, 5.5)
    ax.set_ylabel("相对评分（1–5）")
    ax.set_title("三种路径综合对比（报告用定性评分）")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    fig.tight_layout()
    p2 = ASSETS / "fig_quality_radar_bars.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close(fig)
    return p1, p2


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_para(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25


def add_figure(doc: Document, img: Path, caption: str, width_cm: float = 15.0) -> None:
    if img.exists():
        doc.add_picture(str(img), width=Cm(width_cm))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        add_para(doc, f"[待插入图片：{caption}]")
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(10)


def build_document(fig_loss: Path, fig_time: Path, fig_quality: Path) -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(12)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("计算机视觉期末作业 — 题目一实验报告")
    r.bold = True
    r.font.size = Pt(18)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("2D Gaussian Splatting 与 AIGC 三维重建对比\n").font.size = Pt(14)
    sub.add_run("（姓名：________　学号：________　日期：2026-06-23）").font.size = Pt(12)

    add_heading(doc, "1. 任务概述", 1)
    add_para(
        doc,
        "本报告对应《HW3_计算机视觉.pdf》题目一。实验目标包括：（1）完成三种不同输入条件下的"
        "单物体 3D 重建：物体 A 采用真实多视角照片 + COLMAP + 2DGS；物体 B 采用 threestudio "
        "DreamFusion 文本生成；物体 C 采用 Magic123 单图生成；（2）在 Mip-NeRF 360 的 garden "
        "场景上使用 2DGS 重建背景；（3）对比三种生成路径在几何准确度、纹理细节与计算耗时上的差异；"
        "（4）说明 2DGS 背景与 AIGC/重建物体在 Blender 中的融合流程。"
    )

    add_heading(doc, "2. 实验环境与数据", 1)
    add_table(
        doc,
        ["项目", "配置"],
        [
            ["GPU", "NVIDIA L20（阿里云服务器）"],
            ["2DGS 代码", "2D Gaussian Splatting 官方实现"],
            ["AIGC 框架", "threestudio（DreamFusion / Magic123）"],
            ["背景数据", "Mip-NeRF 360 / garden，训练分辨率 images_4 (-r 4)"],
            ["物体 A 输入", "159 张环绕实拍照片（奶龙），COLMAP 去畸变后训练"],
            ["物体 B Prompt", "a ceramic teapot with floral pattern"],
            ["物体 C 输入", "1 张 RGBA 参考图 + Prompt（黄色恐龙玩具）"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "3. 三种物体重建方法", 1)

    add_heading(doc, "3.1 物体 A：多视角重建 + 2DGS", 2)
    add_para(
        doc,
        "流程：环绕拍摄 → COLMAP 稀疏重建与 image_undistorter 去畸变 → 2DGS 训练 30,000 iter。"
        "该方法在每个训练视角上都有光度监督，几何与纹理由真实像素直接约束。"
    )
    add_table(
        doc,
        ["超参数 / 指标", "数值"],
        [
            ["训练迭代", "30,000"],
            ["Checkpoint", "7,000 / 15,000 / 30,000"],
            ["训练耗时", "约 10 min（~50 it/s）"],
            ["L1（iter 30000）", "0.0138"],
            ["PSNR（iter 30000）", "33.57 dB"],
        ],
    )
    doc.add_paragraph()
    add_para(doc, "【插图占位】建议插入：render vs gt 对比图、render_traj_color.mp4 关键帧。")

    add_heading(doc, "3.2 物体 B：文本生成（DreamFusion + SDS）", 2)
    add_para(
        doc,
        "使用 Stable Diffusion 2.1 作为 2D 先验，通过 Score Distillation Sampling 将文本语义"
        "蒸馏到 NeRF 隐式场，再导出带纹理 Mesh。输入成本最低，但几何无真实 GT 约束。"
    )
    add_table(
        doc,
        ["超参数 / 指标", "数值"],
        [
            ["训练步数", "10,000 steps"],
            ["训练分辨率", "64×64"],
            ["训练耗时", "约 33 min（~5.0 it/s）"],
            ["Mesh 导出", "threestudio export，约 1 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "3.3 物体 C：单图生成（Magic123 coarse）", 2)
    add_para(
        doc,
        "在 SDS 基础上引入 Zero123 与参考图，使正面外观与输入对齐；背面仍依赖生成先验。"
        "相较纯文本生成，单图路径在正面几何与纹理上更稳定。"
    )
    add_table(
        doc,
        ["超参数 / 指标", "数值"],
        [
            ["训练步数", "10,000 steps"],
            ["训练分辨率", "128×128"],
            ["训练耗时", "约 35 min（~4.7 it/s）"],
            ["Mesh 导出", "约 1 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "4. 背景场景 2DGS 重建", 1)
    add_para(
        doc,
        "在 Mip-NeRF 360 的 garden 场景上训练 2DGS（无界场景 depth_ratio=0）。"
        "该背景后续与三种物体在 Blender 中融合。"
    )
    add_table(
        doc,
        ["指标", "iter 7,000", "iter 30,000"],
        [
            ["Test L1", "0.0323", "0.0288"],
            ["Test PSNR", "26.16 dB", "27.03 dB"],
            ["Train L1", "0.0259", "0.0207"],
            ["Train PSNR", "28.53 dB", "30.38 dB"],
            ["训练耗时", "—", "约 25 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "5. 实验结果与对比分析", 1)
    add_figure(doc, fig_time, "图 1 三种物体生成路径训练耗时对比")
    add_figure(doc, fig_quality, "图 2 几何 / 纹理 / 效率定性对比")
    add_figure(doc, fig_loss, "图 3 2DGS 训练 Loss 曲线（物体 A 与背景 garden）")

    add_table(
        doc,
        ["对比项", "物体 A（多视角 2DGS）", "物体 B（文本 AIGC）", "物体 C（单图 AIGC）"],
        [
            ["输入", "159 张实拍", "文本 Prompt", "1 张 RGBA + Prompt"],
            ["几何准确度", "最高（PSNR 33.57）", "较低，未观测区域靠想象", "中等，正面较准"],
            ["纹理细节", "最真实", "风格化、偏插画", "接近参考图"],
            ["训练耗时", "~11 min", "~34 min", "~36 min"],
            ["输入成本", "高（需拍摄）", "低", "中"],
        ],
    )
    doc.add_paragraph()

    add_para(
        doc,
        "分析：有真实多视角监督的 2DGS（物体 A）在定量指标与视觉真实感上明显优于两种 AIGC 路径。"
        "文本生成（B）输入最简但几何不确定性最大；单图生成（C）在参考图约束下正面更可信。"
        "两种 AIGC 均需加载 Stable Diffusion，显存与启动开销更大，耗时约为 2DGS 的 3.3–3.6 倍。"
    )

    add_heading(doc, "6. 场景融合（Blender）", 1)
    add_para(
        doc,
        "融合资产位于 background_fusion 包的 fusion/assets/：背景使用 background_garden_post.ply；"
        "物体 A 为 2DGS 导出的 TSDF mesh；物体 B/C 为 threestudio 导出的带纹理 OBJ。"
        "在 Blender 中先导入背景，再导入物体并手工对齐尺度与位姿，设置相机环绕渲染融合视频。"
    )
    add_para(doc, "【插图占位】建议插入：Blender 融合场景截图或 fusion 漫游视频关键帧。")

    add_heading(doc, "7. 结论", 1)
    add_para(
        doc,
        "本题完成了三种 3D 生成范式（多视角重建、文本生成、单图生成）及背景 2DGS 重建。"
        "实验表明：当可获得多视角实拍数据时，2DGS 重建在几何与纹理上最可靠且训练最快；"
        "AIGC 路径适合快速原型与创意生成，但需接受几何不确定性与更长训练时间。"
        "后续可在统一 Mesh 表达下完成背景—物体融合并进一步量化融合场景的视觉一致性。"
    )

    add_heading(doc, "8. 提交清单（对照作业要求）", 1)
    add_table(
        doc,
        ["要求", "本报告 / 仓库对应"],
        [
            ["实验报告 PDF", "由本 Word 导出 PDF"],
            ["NeurIPS/CVPR 风格排版", "可按模板进一步排版"],
            ["训练曲线", "图 3 + 可补充 WandB/TensorBoard"],
            ["超参数表", "第 3–4 节各表"],
            ["Public GitHub + README", "待填写仓库链接"],
            ["模型权重 Google Drive", "待填写网盘链接"],
        ],
    )

    doc.save(OUT_DOCX)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    fig_loss = plot_training_curves()
    fig_time, fig_quality = plot_comparison_bars()
    build_document(fig_loss, fig_time, fig_quality)
    print(f"已生成: {OUT_DOCX}")
    print(f"配图目录: {ASSETS}")


if __name__ == "__main__":
    main()
