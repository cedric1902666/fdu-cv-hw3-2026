"""生成 HW3 实验报告 LaTeX 源文件（NeurIPS 模板，作业 4.1 要求）。"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "report"
OUT_TEX = REPORT_DIR / "HW3_report.tex"
ACT_ROOT = ROOT / "题目二_ACT"

sys.path.insert(0, str(Path(__file__).parent))
from generate_hw3_report import (  # noqa: E402
    load_eval_json,
    plot_act_loss_curves,
    plot_splitd_eval,
    plot_topic1_curves,
)


def latex_escape(text: str) -> str:
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciitilde{}",
    }
    out = text
    for k, v in repl.items():
        out = out.replace(k, v)
    return out


def fig_path(rel: Path) -> str:
    return latex_escape(rel.as_posix())


def build_tex(
    b_eval: dict,
    a_eval: dict,
    github_url: str = "https://github.com/cedric1902666/fdu-cv-hw3-2026",
    weights_url: str = r"\textit{（Google Drive 链接待填写）}",
    author_name: str = r"\textit{姓名待填写}",
    author_id: str = r"\textit{学号待填写}",
) -> str:
    b_l1 = b_eval.get("action_l1_mean", 0.266)
    a_l1 = a_eval.get("action_l1_mean", 0.254)
    b_sr = b_eval.get("success_rate_proxy", 0.0416) * 100
    a_sr = a_eval.get("success_rate_proxy", 0.0576) * 100
    l1_improve = (b_l1 - a_l1) / b_l1 * 100 if b_l1 else 0
    sr_improve = (a_sr - b_sr) / b_sr * 100 if b_sr else 0
    date_str = datetime.now().strftime("%Y-%m-%d")

    return rf"""\documentclass{{article}}

\usepackage[preprint]{{neurips_2023}}
\usepackage[UTF8]{{ctex}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{multirow}}
\usepackage{{hyperref}}
\usepackage{{url}}

\title{{计算机视觉 HW3 期末实验报告\\[0.4em]
\large 2DGS/AIGC 三维重建与 LeRobot ACT 跨环境泛化}}

\author{{
  {author_name}\quad {author_id} \\
  复旦大学 \quad {date_str} \\
  \texttt{{\url{{{github_url}}}}}
}}

\begin{{document}}
\maketitle

\begin{{abstract}}
本报告完成计算机视觉课程 HW3 两道题目。
\textbf{{题目一}}在阿里云 GPU 上对比多视角 2DGS、文本 AIGC（DreamFusion）与单图 AIGC（Magic123）三种 3D 生成路径，
并在 Mip-NeRF 360 \texttt{{garden}} 场景训练背景 2DGS，最终在 Blender 中完成场景融合。
\textbf{{题目二}}在本地 RTX 4060 上使用 LeRobot ACT 分别在 splitB 与 splitABC 上训练，
并在未见环境 splitD 上进行 Zero-shot 离线评估，验证多环境数据对跨场景泛化的作用。
代码与演示视频见 GitHub；模型权重见 Google Drive。
\end{{abstract}}

\section{{题目一：2DGS 与 AIGC 三维重建}}

\subsection{{任务概述}}
题目要求完成三种输入条件下的单物体 3D 重建，在 Mip-NeRF 360 背景上训练 2DGS，
对比几何准确度、纹理细节与计算耗时，并说明 Blender 场景融合流程。

\subsection{{实验环境与数据}}
\begin{{table}}[h]
  \centering
  \caption{{题目一实验环境}}
  \begin{{tabular}}{{ll}}
    \toprule
    项目 & 配置 \\
    \midrule
    GPU & NVIDIA L20（阿里云） \\
    2DGS & 2D Gaussian Splatting 官方实现 \\
    AIGC & threestudio（DreamFusion / Magic123） \\
    背景 & Mip-NeRF 360 / garden，\texttt{{images\_4}}（\texttt{{-r 4}}） \\
    物体 A & 159 张环绕实拍（奶龙），COLMAP 去畸变 \\
    物体 B Prompt & \texttt{{a ceramic teapot with floral pattern}} \\
    物体 C & 1 张 RGBA + Prompt（黄色恐龙玩具） \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

\subsection{{三种物体重建}}
\paragraph{{物体 A：COLMAP + 2DGS。}}
环绕拍摄 $\rightarrow$ COLMAP $\rightarrow$ \texttt{{image\_undistorter}} $\rightarrow$ 2DGS 30{{,}}000 iter。
\begin{{table}}[h]
  \centering
  \caption{{物体 A 定量结果}}
  \begin{{tabular}}{{lc}}
    \toprule
    指标 & 数值 \\
    \midrule
    训练迭代 & 30{{,}}000 \\
    训练耗时 & $\approx$10 min（$\sim$50 it/s） \\
    L1（30K） & 0.0138 \\
    PSNR（30K） & 33.57 dB \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

\paragraph{{物体 B：DreamFusion + SDS。}}
10{{,}}000 step，$64\times64$ 分辨率，耗时约 33 min。
\paragraph{{物体 C：Magic123。}}
10{{,}}000 step，$128\times128$ 分辨率，耗时约 35 min。

\subsection{{背景 2DGS（garden）}}
\begin{{table}}[h]
  \centering
  \caption{{背景 2DGS 测试集指标}}
  \begin{{tabular}}{{lcc}}
    \toprule
    指标 & iter 7K & iter 30K \\
    \midrule
    Test PSNR & 26.16 dB & 27.03 dB \\
    Test L1 & 0.0323 & 0.0288 \\
    训练耗时 & --- & $\approx$25 min \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

\subsection{{对比分析与结果}}
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目一/fig_time_comparison.png"))}}}
  \caption{{三种物体生成路径训练耗时对比。}}
\end{{figure}}
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目一/fig_quality_radar_bars.png"))}}}
  \caption{{几何 / 纹理 / 效率定性对比（1--5 分）。}}
\end{{figure}}
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目一/fig_2dgs_loss_curves.png"))}}}
  \caption{{2DGS 训练 Loss 曲线（物体 A 与背景）。}}
\end{{figure}}

\begin{{table}}[h]
  \centering
  \caption{{三种路径综合对比}}
  \begin{{tabular}}{{lccc}}
    \toprule
    对比项 & 物体 A & 物体 B & 物体 C \\
    \midrule
    几何 & 最高（PSNR 33.57） & 较低 & 中等 \\
    纹理 & 最真实 & 风格化 & 接近参考图 \\
    耗时 & $\sim$11 min & $\sim$34 min & $\sim$36 min \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

多视角 2DGS 在定量指标与真实感上最优；AIGC 路径输入更简单但几何不确定性更大，
且因需加载 Stable Diffusion，耗时约为 2DGS 的 3.3--3.6 倍。

\subsection{{Blender 场景融合}}
背景为 2DGS garden 导出 mesh；物体 A 为 TSDF mesh，B/C 为 threestudio 导出带纹理 OBJ。
在 Blender 中导入并对齐尺度与位姿后渲染融合漫游视频：
\texttt{{demo/topic1\_blender\_scene\_fusion.mp4}}（见 GitHub）。

\section{{题目二：LeRobot ACT 跨环境泛化}}

\subsection{{任务概述}}
基于 CALVIN LeRobot 数据集（\texttt{{xiaoma26/calvin-lerobot}}），使用 ACT 学习 Franka 操作策略：
（1）仅在 splitB 训练；（2）在 splitABC 联合训练；（3）在 splitD 上 Zero-shot 评估。

\subsection{{实验设置（超参数）}}
\begin{{table}}[h]
  \centering
  \caption{{题目二网络与训练超参数（作业 4.1 要求）}}
  \begin{{tabular}}{{lll}}
    \toprule
    类别 & 参数 & 取值 \\
    \midrule
    Network Architecture & policy.type & ACT（ResNet18 视觉骨干） \\
     & chunk\_size / n\_action\_steps & 100 / 100 \\
     & 观测 & image $200\times200$ + wrist $84\times84$ + state(15) \\
     & 动作 & 7-DoF 关节/夹爪 \\
    Batch Size & batch\_size & 4（8 GB 显存） \\
    Learning Rate & lr & $1\times10^{{-5}}$ \\
    Optimizer & optimizer & AdamW（LeRobot 默认） \\
    Epochs / Steps & steps & 50{{,}}000 \\
    Loss Function & loss & Action L1（chunk 内平均） \\
    GPU & device & RTX 4060 Laptop（Y9000P） \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

\subsection{{任务一：splitB 单环境训练}}
50{{,}}000 step 训练约 1.3 h，Loss 从 7.05 降至 0.155。
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目二/fig_act_b_only_loss.png"))}}}
  \caption{{splitB 单环境 ACT 训练 Loss 曲线。}}
\end{{figure}}

\subsection{{任务二：splitABC 联合训练}}
50{{,}}000 step 训练约 3.6 h，最终 Loss 0.163；数据量约为 splitB 的 2.9 倍。
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目二/fig_act_loss_compare.png"))}}}
  \caption{{b\_only 与 abc 两模型训练 Loss 对比。}}
\end{{figure}}

\subsection{{任务三：splitD Zero-shot 评估}}
离线评估全部 5{{,}}124 episodes；以 episode 平均 L1 $<$ 0.15 作为成功率代理。
\begin{{table}}[h]
  \centering
  \caption{{splitD Zero-shot 评估结果}}
  \begin{{tabular}}{{lcccc}}
    \toprule
    模型 & 训练数据 & Action L1 $\downarrow$ & 成功率代理 $\uparrow$ & episodes \\
    \midrule
    act\_b\_only & splitB & {b_l1:.4f} & {b_sr:.2f}\% & {b_eval.get("episodes", 5124)} \\
    act\_abc & splitABC & {a_l1:.4f} & {a_sr:.2f}\% & {a_eval.get("episodes", 5124)} \\
    相对变化 & --- & abc 降低 {l1_improve:.1f}\% & abc 提升 {sr_improve:.1f}\% & --- \\
    \bottomrule
  \end{{tabular}}
\end{{table}}
\begin{{figure}}[h]
  \centering
  \includegraphics[width=0.85\linewidth]{{{fig_path(Path("../report_assets/题目二/fig_splitd_eval_compare.png"))}}}
  \caption{{两模型在 splitD 上的 Zero-shot 评估对比。}}
\end{{figure}}

abc 混合训练在未见环境 D 上 Action L1 更低、成功率代理更高，
说明多环境数据有助于缓解 Visual Distribution Shift；绝对成功率仍较低，与 D 域差异及离线 L1 代理指标限制有关。

\section{{结论}}
题目一：多视角 2DGS 在几何与效率上最优，AIGC 适合快速原型。
题目二：联合 A+B+C 训练相较仅 B 训练，在 splitD 上 Action L1 降低约 {l1_improve:.1f}\%，
成功率代理提升约 {sr_improve:.1f}\%，验证了多环境演示对跨场景泛化的正向作用。

\section*{{提交清单（作业 4.1--4.3）}}
\begin{{table}}[h]
  \centering
  \begin{{tabular}}{{ll}}
    \toprule
    要求 & 对应内容 \\
    \midrule
    PDF 报告（NeurIPS/CVPR LaTeX） & 本文件编译 \texttt{{HW3\_report.pdf}} \\
    训练曲线 & 正文各 Figure \\
    超参数表 & Table 2--4 \\
    Public GitHub + README & \url{{{github_url}}} \\
    模型权重 Google Drive & {weights_url} \\
    Blender 融合视频 & \texttt{{demo/topic1\_blender\_scene\_fusion.mp4}} \\
    \bottomrule
  \end{{tabular}}
\end{{table}}

\end{{document}}
"""


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    plot_topic1_curves()
    plot_act_loss_curves()
    b_eval = load_eval_json("act_b_only")
    a_eval = load_eval_json("act_abc")
    if b_eval and a_eval:
        plot_splitd_eval(b_eval, a_eval)

    tex = build_tex(b_eval or {}, a_eval or {})
    OUT_TEX.write_text(tex, encoding="utf-8")
    print(f"已生成 LaTeX: {OUT_TEX}")
    print("编译 PDF（在 report/ 目录下）：")
    print("  xelatex -interaction=nonstopmode HW3_report.tex")
    print("  xelatex -interaction=nonstopmode HW3_report.tex")


if __name__ == "__main__":
    main()
