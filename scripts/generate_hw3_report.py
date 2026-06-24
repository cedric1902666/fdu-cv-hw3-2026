"""生成 HW3 完整实验报告（题目一 + 题目二）Word 草稿。"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
ACT_ROOT = ROOT / "题目二_ACT"
ASSETS_T1 = ROOT / "report_assets" / "题目一"
ASSETS_T2 = ROOT / "report_assets" / "题目二"
OUT_DOCX = ROOT / "HW3_实验报告.docx"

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
    return xs, [buckets[k] for k in xs]


def parse_act_loss(log_path: Path, use_last_run: bool = True) -> tuple[list[int], list[float]]:
    """解析 LeRobot ACT train.log 中的 step / loss（支持 step:50K 格式）。"""
    if not log_path.exists():
        return [], []
    text = log_path.read_text(encoding="utf-8", errors="ignore")
    if use_last_run and "End of training" in text:
        text = text.rsplit("cfg.steps=50000", 1)[-1]
    pat = re.compile(r"step:(\d+)(K)?.*?loss:([\d.]+)")
    buckets: dict[int, float] = {}
    for m in pat.finditer(text):
        step = int(m.group(1)) * (1000 if m.group(2) else 1)
        loss = float(m.group(3))
        key = (step // 500) * 500
        buckets[key] = loss
    if not buckets:
        return [], []
    xs = sorted(buckets)
    return xs, [buckets[k] for k in xs]


def plot_topic1_curves() -> tuple[Path, Path, Path]:
    ASSETS_T1.mkdir(parents=True, exist_ok=True)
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
    ax.set_title("2DGS 训练 Loss 曲线")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig_loss = ASSETS_T1 / "fig_2dgs_loss_curves.png"
    fig.savefig(fig_loss, bbox_inches="tight")
    plt.close(fig)

    labels = ["物体 A\n(多视角 2DGS)", "物体 B\n(文本 AIGC)", "物体 C\n(单图 AIGC)"]
    minutes = [11, 34, 36]
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    bars = ax.bar(labels, minutes, color=["#4C78A8", "#F58518", "#54A24B"])
    ax.set_ylabel("核心训练耗时（分钟）")
    ax.set_title("三种 3D 生成路径计算耗时对比")
    for b, v in zip(bars, minutes):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v} min", ha="center", va="bottom")
    fig.tight_layout()
    fig_time = ASSETS_T1 / "fig_time_comparison.png"
    fig.savefig(fig_time, bbox_inches="tight")
    plt.close(fig)

    metrics = {"几何准确度": [5, 2, 3], "纹理细节": [5, 3, 4], "训练效率": [5, 2, 2]}
    x = np.arange(len(labels))
    width = 0.25
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for i, (name, vals) in enumerate(metrics.items()):
        ax.bar(x + (i - 1) * width, vals, width, label=name)
    ax.set_ylim(0, 5.5)
    ax.set_ylabel("相对评分（1–5）")
    ax.set_title("三种路径综合对比")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    fig.tight_layout()
    fig_quality = ASSETS_T1 / "fig_quality_radar_bars.png"
    fig.savefig(fig_quality, bbox_inches="tight")
    plt.close(fig)
    return fig_loss, fig_time, fig_quality


def plot_act_loss_curves() -> tuple[Path, Path]:
    ASSETS_T2.mkdir(parents=True, exist_ok=True)
    logs = [
        (ACT_ROOT / "results" / "train_act_b_only.log", "b_only（splitB）", "#E45756"),
        (ACT_ROOT / "results" / "train_act_abc.log", "abc（splitABC）", "#4C78A8"),
    ]

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for log_path, label, color in logs:
        xs, ys = parse_act_loss(log_path)
        if xs:
            ax.plot(xs, ys, color=color, linewidth=2, label=label)
    ax.set_xlabel("训练步数 (step)")
    ax.set_ylabel("Action L1 Loss")
    ax.set_title("题目二 — ACT 训练 Loss 曲线对比")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig_compare = ASSETS_T2 / "fig_act_loss_compare.png"
    fig.savefig(fig_compare, bbox_inches="tight")
    plt.close(fig)

    xs_b, ys_b = parse_act_loss(ACT_ROOT / "results" / "train_act_b_only.log")
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    if xs_b:
        ax.plot(xs_b, ys_b, color="#E45756", linewidth=2, label="splitB 单环境 ACT")
    ax.set_xlabel("训练步数 (step)")
    ax.set_ylabel("Action L1 Loss")
    ax.set_title("题目二 任务一 — ACT 训练 Loss 曲线（splitB）")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig_b_only = ASSETS_T2 / "fig_act_b_only_loss.png"
    fig.savefig(fig_b_only, bbox_inches="tight")
    plt.close(fig)
    return fig_b_only, fig_compare


def plot_splitd_eval(b_metrics: dict, a_metrics: dict) -> Path:
    ASSETS_T2.mkdir(parents=True, exist_ok=True)
    labels = ["b_only\n(仅环境 B)", "abc\n(A+B+C)"]
    l1_vals = [b_metrics["action_l1_mean"], a_metrics["action_l1_mean"]]
    sr_vals = [b_metrics["success_rate_proxy"] * 100, a_metrics["success_rate_proxy"] * 100]

    fig, axes = plt.subplots(1, 2, figsize=(9, 4), dpi=150)
    colors = ["#E45756", "#4C78A8"]

    bars0 = axes[0].bar(labels, l1_vals, color=colors)
    axes[0].set_ylabel("Action L1（越低越好）")
    axes[0].set_title("splitD Zero-shot Action L1")
    for b, v in zip(bars0, l1_vals):
        axes[0].text(b.get_x() + b.get_width() / 2, v + 0.003, f"{v:.3f}", ha="center", va="bottom")

    bars1 = axes[1].bar(labels, sr_vals, color=colors)
    axes[1].set_ylabel("成功率代理 (%)")
    axes[1].set_title(f"splitD 成功率代理（L1<{b_metrics['l1_threshold']}）")
    for b, v in zip(bars1, sr_vals):
        axes[1].text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v:.2f}%", ha="center", va="bottom")

    fig.suptitle("环境 D Zero-shot 评估对比", fontsize=13)
    fig.tight_layout()
    out = ASSETS_T2 / "fig_splitd_eval_compare.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def load_eval_json(name: str) -> dict:
    path = ACT_ROOT / "results" / f"{name}_splitD.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_para(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25


class FigureCounter:
    def __init__(self) -> None:
        self.n = 0

    def next_caption(self, text: str) -> str:
        self.n += 1
        return f"图 {self.n} {text}"


def add_figure(doc: Document, img: Path, caption: str, fig: FigureCounter, width_cm: float = 15.0) -> None:
    cap_text = fig.next_caption(caption)
    if img.exists():
        doc.add_picture(str(img), width=Cm(width_cm))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        add_para(doc, f"[待插入：{cap_text}]")
    cap = doc.add_paragraph(cap_text)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(10)


def add_topic1(doc: Document, fig: FigureCounter, fig_loss: Path, fig_time: Path, fig_quality: Path) -> None:
    doc.add_page_break()
    add_heading(doc, "第一部分  题目一：2DGS 与 AIGC 三维重建", 1)

    add_heading(doc, "1. 任务概述", 2)
    add_para(
        doc,
        "题目一要求完成三种不同输入条件下的单物体 3D 重建，并在 Mip-NeRF 360 背景上训练 2DGS，"
        "对比多视角重建、文本生成与单图生成在几何准确度、纹理细节与计算耗时上的差异，"
        "并说明与 Blender 场景融合的流程。"
    )

    add_heading(doc, "2. 实验环境与数据", 2)
    add_table(
        doc,
        ["项目", "配置"],
        [
            ["GPU", "NVIDIA L20（阿里云服务器）"],
            ["2DGS", "2D Gaussian Splatting 官方实现"],
            ["AIGC", "threestudio（DreamFusion / Magic123）"],
            ["背景", "Mip-NeRF 360 / garden，images_4 (-r 4)"],
            ["物体 A", "159 张环绕实拍（奶龙），COLMAP 去畸变"],
            ["物体 B Prompt", "a ceramic teapot with floral pattern"],
            ["物体 C", "1 张 RGBA + Prompt（黄色恐龙玩具）"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "3. 三种物体重建", 2)
    add_heading(doc, "3.1 物体 A：COLMAP + 2DGS", 3)
    add_para(doc, "环绕拍摄 → COLMAP → image_undistorter → 2DGS 30,000 iter。")
    add_table(
        doc,
        ["指标", "数值"],
        [
            ["训练迭代", "30,000"],
            ["训练耗时", "约 10 min（~50 it/s）"],
            ["L1（30K）", "0.0138"],
            ["PSNR（30K）", "33.57 dB"],
        ],
    )
    doc.add_paragraph()
    add_para(doc, "【插图占位】render vs gt、轨迹渲染关键帧。")

    add_heading(doc, "3.2 物体 B：DreamFusion + SDS", 3)
    add_table(
        doc,
        ["指标", "数值"],
        [
            ["训练步数", "10,000"],
            ["分辨率", "64×64"],
            ["耗时", "约 33 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "3.3 物体 C：Magic123", 3)
    add_table(
        doc,
        ["指标", "数值"],
        [
            ["训练步数", "10,000"],
            ["分辨率", "128×128"],
            ["耗时", "约 35 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "4. 背景 2DGS（garden）", 2)
    add_table(
        doc,
        ["指标", "iter 7K", "iter 30K"],
        [
            ["Test PSNR", "26.16 dB", "27.03 dB"],
            ["Test L1", "0.0323", "0.0288"],
            ["训练耗时", "—", "约 25 min"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "5. 对比分析与结果", 2)
    add_figure(doc, fig_time, "三种物体生成路径训练耗时对比", fig)
    add_figure(doc, fig_quality, "几何 / 纹理 / 效率定性对比", fig)
    add_figure(doc, fig_loss, "2DGS 训练 Loss 曲线（物体 A 与背景）", fig)
    add_table(
        doc,
        ["对比项", "物体 A", "物体 B", "物体 C"],
        [
            ["几何", "最高（PSNR 33.57）", "较低", "中等"],
            ["纹理", "最真实", "风格化", "接近参考图"],
            ["耗时", "~11 min", "~34 min", "~36 min"],
        ],
    )
    doc.add_paragraph()
    add_para(
        doc,
        "多视角 2DGS 在定量指标与真实感上最优；AIGC 路径输入更简单但几何不确定性更大，"
        "且因需加载 Stable Diffusion，耗时约为 2DGS 的 3.3–3.6 倍。"
    )

    add_heading(doc, "6. Blender 场景融合", 2)
    add_para(
        doc,
        "背景为 2DGS garden 导出 mesh（background_garden_post.ply）；物体 A 为 TSDF mesh，"
        "B/C 为 threestudio 导出带纹理 OBJ。在 Blender 中导入并对齐尺度与位姿后渲染融合漫游视频，"
        "文件见 GitHub：demo/topic1_blender_scene_fusion.mp4。"
    )

    add_heading(doc, "7. 题目一结论", 2)
    add_para(
        doc,
        "当可获得多视角实拍时，2DGS 重建最可靠且最快；AIGC 适合快速原型，"
        "但需接受几何不确定性与更长训练时间。"
    )


def add_topic2(
    doc: Document,
    fig: FigureCounter,
    fig_act_b_only: Path,
    fig_act_compare: Path,
    fig_splitd: Path,
    b_eval: dict,
    a_eval: dict,
) -> None:
    doc.add_page_break()
    add_heading(doc, "第二部分  题目二：LeRobot ACT 跨环境泛化", 1)

    add_heading(doc, "8. 任务概述", 2)
    add_para(
        doc,
        "题目二基于 CALVIN 任务的 LeRobot 数据集（xiaoma26/calvin-lerobot），使用 ACT"
        "（Action Chunking Transformer）学习 Franka 机械臂操作策略。实验分三步："
        "（1）仅在环境 B（splitB，6,115 episodes）上训练；"
        "（2）在环境 A+B+C 联合数据（splitABC，17,870 episodes）上训练；"
        "（3）在训练时未见过的环境 D（splitD，5,124 episodes）上进行 Zero-shot 离线评估，"
        "对比单环境与多环境训练的策略泛化能力。"
    )

    add_heading(doc, "9. 实验设置", 2)
    add_table(
        doc,
        ["项目", "配置"],
        [
            ["框架", "LeRobot 0.3.3，policy.type=act，ResNet18 视觉骨干"],
            ["GPU", "NVIDIA RTX 4060 Laptop（8 GB），联想 Y9000P"],
            ["数据集", "xiaoma26/calvin-lerobot（splitB / splitABC / splitD）"],
            ["观测", "第三人称 image (200×200) + 腕部 wrist_image (84×84) + state (15-d)"],
            ["动作", "7-DoF 关节/夹爪控制，chunk_size=100"],
            ["代码路径", "期末pj/题目二_ACT/"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "10. 任务一：仅环境 B 训练（splitB）", 2)
    add_para(
        doc,
        "在 splitB 演示数据（367,096 帧）上从零训练 ACT，使策略适应环境 B 的视觉与动力学分布。"
        "该模型作为 baseline，用于与 ABC 联合训练模型在 splitD 上对比泛化性能。"
    )

    add_heading(doc, "10.1 超参数", 3)
    add_table(
        doc,
        ["超参数", "取值", "说明"],
        [
            ["dataset", "splitB（local/calvin_b）", "仅环境 B"],
            ["batch_size", "4", "8 GB 显存适配"],
            ["steps", "50,000", "约 0.54 epoch（splitB）"],
            ["chunk_size / n_action_steps", "100 / 100", "ACT 动作块长度"],
            ["learning rate", "1×10⁻⁵", "LeRobot 默认"],
            ["log_freq / save_freq", "200 / 5000", "日志与 checkpoint"],
            ["device", "cuda", "本地 GPU 训练"],
        ],
    )
    doc.add_paragraph()

    add_heading(doc, "10.2 训练过程与结果", 3)
    add_para(
        doc,
        "训练于 2026-06-23 在本地完成，总耗时约 1 小时 18 分钟。"
        "Loss 从初始约 7.05 快速下降，50,000 step 时稳定在约 0.155。"
        "Checkpoint 保存在 outputs/act_b_only/checkpoints/050000/。"
    )
    add_table(
        doc,
        ["阶段", "step", "Loss", "备注"],
        [
            ["训练初期", "200", "7.046", "随机初始化"],
            ["中期", "10,000", "0.288", "快速收敛阶段"],
            ["训练结束", "50,000", "0.155", "epch≈0.54，End of training"],
        ],
    )
    doc.add_paragraph()
    add_figure(doc, fig_act_b_only, "任务一 ACT 训练 Action L1 Loss 曲线（splitB）", fig)

    add_heading(doc, "11. 任务二：A+B+C 联合训练（splitABC）", 2)
    add_para(
        doc,
        "将 splitA、splitB、splitC 合并为 splitABC（1,071,743 帧，389 任务），"
        "使用与任务一相同的超参数训练 50,000 step，使策略同时接触三种环境的视觉与动力学差异。"
        "训练于 2026-06-23 20:41 至 2026-06-24 00:15 完成，总耗时约 3 小时 35 分钟。"
    )
    add_table(
        doc,
        ["阶段", "step", "Loss", "备注"],
        [
            ["训练初期", "200", "7.125", "与单环境训练相近"],
            ["中期", "10,000", "0.287", "收敛速度与 b_only 相当"],
            ["训练结束", "50,000", "0.163", "epch≈0.19（数据量更大）"],
        ],
    )
    doc.add_paragraph()
    add_table(
        doc,
        ["对比项", "b_only（splitB）", "abc（splitABC）"],
        [
            ["训练帧数", "367,096", "1,071,743（≈2.9×）"],
            ["训练耗时", "≈1.3 h", "≈3.6 h"],
            ["最终训练 Loss", "0.155", "0.163"],
            ["50K step 对应 epoch", "≈0.54", "≈0.19"],
        ],
    )
    doc.add_paragraph()
    add_figure(doc, fig_act_compare, "两模型 ACT 训练 Loss 曲线对比", fig)
    add_para(
        doc,
        "两模型训练 Loss 曲线形态高度一致，说明相同超参数下 ACT 均能有效拟合演示数据。"
        "abc 最终 Loss 略高于 b_only，主要因为数据分布更复杂、单 epoch 内见到的样本更少。"
    )

    add_heading(doc, "12. 任务三：环境 D Zero-shot 评估", 2)
    add_para(
        doc,
        "使用 scripts/eval_split_d.py 在 splitD 全部 5,124 个 episode 上进行离线 Zero-shot 评估。"
        "对每个时间步，模型根据观测预测动作，与 ground-truth 动作计算 L1 误差；"
        "以 episode 平均 L1 < 0.15 作为成功率代理指标（success_rate_proxy）。"
        "评估在 RTX 4060 上完成，每个模型约 25 分钟。"
    )
    if b_eval and a_eval:
        b_l1 = b_eval["action_l1_mean"]
        a_l1 = a_eval["action_l1_mean"]
        b_sr = b_eval["success_rate_proxy"] * 100
        a_sr = a_eval["success_rate_proxy"] * 100
        l1_improve = (b_l1 - a_l1) / b_l1 * 100
        sr_improve = (a_sr - b_sr) / b_sr * 100 if b_sr > 0 else 0
        add_table(
            doc,
            ["模型", "训练数据", "splitD Action L1 ↓", "成功率代理 ↑", "episodes"],
            [
                ["act_b_only", "splitB", f"{b_l1:.4f}", f"{b_sr:.2f}%", str(b_eval.get("episodes", 5124))],
                ["act_abc", "splitABC", f"{a_l1:.4f}", f"{a_sr:.2f}%", str(a_eval.get("episodes", 5124))],
                ["相对变化", "—", f"abc 降低 {l1_improve:.1f}%", f"abc 提升 {sr_improve:.1f}%", "—"],
            ],
        )
    doc.add_paragraph()
    add_figure(doc, fig_splitd, "两模型在 splitD 上的 Zero-shot 评估对比", fig)
    add_para(
        doc,
        "abc 混合训练模型在未见环境 D 上的 Action L1 更低（0.254 vs 0.266），"
        "成功率代理更高（5.76% vs 4.16%），说明接触多种环境（A/B/C）有助于缓解 Visual Distribution Shift，"
        "提升跨环境泛化。绝对成功率仍较低，因为环境 D 的视觉与动力学与训练环境存在显著差异，"
        "且本评估为离线 L1 代理指标，未在仿真器中执行完整任务链。"
    )

    add_heading(doc, "13. 题目二结论", 2)
    add_para(
        doc,
        "（1）单环境 B 训练可在 splitB 上快速收敛（Loss 7.05→0.155），但 Zero-shot 迁移至环境 D 时"
        "Action L1 较高、成功率代理仅约 4.2%，存在明显的分布偏移问题。"
        "（2）A+B+C 联合训练在相同架构与超参数下，训练 Loss 同样收敛，且在 splitD 上"
        "Action L1 降低约 4.3%、成功率代理提升约 38%，验证了多环境数据对跨环境泛化的正向作用。"
        "（3）后续可尝试更长训练、数据增强、Domain Randomization 或在 splitD 上做少量微调，"
        "以进一步缩小 sim-to-real / cross-scene 差距。"
    )


def build_document(
    fig_loss: Path,
    fig_time: Path,
    fig_quality: Path,
    fig_act_b_only: Path,
    fig_act_compare: Path,
    fig_splitd: Path,
    b_eval: dict,
    a_eval: dict,
) -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(12)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("计算机视觉期末作业实验报告")
    r.bold = True
    r.font.size = Pt(18)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("题目一：2DGS 与 AIGC 三维重建　｜　题目二：LeRobot ACT 跨环境泛化\n").font.size = Pt(
        13
    )
    sub.add_run(
        f"（姓名：________　学号：________　日期：{datetime.now().strftime('%Y-%m-%d')}）"
    ).font.size = Pt(12)

    add_para(
        doc,
        "本报告包含 HW3 两道题目。题目一实验在阿里云 GPU 服务器完成；"
        "题目二（ACT 跨环境泛化）在本地 Y9000P（RTX 4060 8GB）完成训练与 splitD 评估。"
    )

    fig = FigureCounter()
    add_topic1(doc, fig, fig_loss, fig_time, fig_quality)
    add_topic2(doc, fig, fig_act_b_only, fig_act_compare, fig_splitd, b_eval, a_eval)

    add_heading(doc, "附录：提交清单", 1)
    add_table(
        doc,
        ["要求", "对应内容"],
        [
            ["PDF 报告", "report/HW3_report.pdf（NeurIPS LaTeX，见 scripts/generate_hw3_latex_report.py）"],
            ["训练曲线", "题目一图 1–3；题目二 Loss 对比图 + splitD 评估图"],
            ["超参数表", "各节表格"],
            ["GitHub + README", "Public 仓库 README.md + demo/topic1_blender_scene_fusion.mp4"],
            ["权重 Google Drive", "HW3_model_weights.zip（运行 scripts/pack_hw3_weights.py 生成）"],
        ],
    )

    doc.save(OUT_DOCX)


def main() -> None:
    fig_loss, fig_time, fig_quality = plot_topic1_curves()
    fig_act_b_only, fig_act_compare = plot_act_loss_curves()
    b_eval = load_eval_json("act_b_only")
    a_eval = load_eval_json("act_abc")
    fig_splitd = plot_splitd_eval(b_eval, a_eval) if b_eval and a_eval else ASSETS_T2 / "fig_splitd_eval_compare.png"
    build_document(fig_loss, fig_time, fig_quality, fig_act_b_only, fig_act_compare, fig_splitd, b_eval, a_eval)
    print(f"已生成: {OUT_DOCX}")
    print(f"题目一配图: {ASSETS_T1}")
    print(f"题目二配图: {ASSETS_T2}")


if __name__ == "__main__":
    main()
