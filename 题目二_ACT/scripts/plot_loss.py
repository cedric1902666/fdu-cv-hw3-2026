"""从 train.log 提取 loss 并绘图（报告用）。"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt


def parse_log(log_path: Path) -> tuple[list[int], list[float]]:
    steps, losses = [], []
    pat = re.compile(r"step[:=\s]+(\d+).*?loss[:=\s]+([0-9.]+)", re.I)
    with log_path.open(encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = pat.search(line)
            if m:
                steps.append(int(m.group(1)))
                losses.append(float(m.group(2)))
    return steps, losses


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", type=Path, action="append", required=True)
    parser.add_argument("--label", action="append", default=[])
    parser.add_argument("--out", type=Path, default=Path("results/loss_compare.png"))
    args = parser.parse_args()

    plt.figure(figsize=(8, 4))
    for i, log in enumerate(args.log):
        steps, losses = parse_log(log)
        label = args.label[i] if i < len(args.label) else log.parent.name
        if steps:
            plt.plot(steps, losses, label=label)
    plt.xlabel("step")
    plt.ylabel("loss")
    plt.title("ACT Training Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(args.out, dpi=150)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
