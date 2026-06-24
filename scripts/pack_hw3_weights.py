"""打包 HW3 题目一 + 题目二提交用模型权重（不含数据集与 optimizer state）。"""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_ZIP = ROOT / "HW3_model_weights.zip"
STAGING = ROOT / "_pack_staging"


def copytree(src: Path, dst: Path) -> None:
    if not src.exists():
        print(f"SKIP missing: {src}")
        return
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"  + {dst.relative_to(STAGING)} ({src.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    if STAGING.exists():
        shutil.rmtree(STAGING)
    STAGING.mkdir()

    readme = STAGING / "README.txt"
    readme.write_text(
        "HW3 计算机视觉 — 模型权重包\n"
        "题目一：2DGS / AIGC 三维重建\n"
        "题目二：LeRobot ACT（act_b_only & act_abc，step 50000）\n"
        "Blender 融合演示视频见 GitHub demo/topic1_blender_scene_fusion.mp4\n",
        encoding="utf-8",
    )

    print("=== 题目一 ===")
    t1 = STAGING / "topic1"
    copytree(
        ROOT / "物体A" / "object_a_deliverable" / "models" / "chkpnt30000.pth",
        t1 / "object_a" / "chkpnt30000.pth",
    )
    copytree(
        ROOT / "背景" / "background_fusion_20260602_101154" / "background" / "output" / "garden" / "point_cloud" / "iteration_30000" / "point_cloud.ply",
        t1 / "background_garden" / "point_cloud_iter30000.ply",
    )
    copytree(ROOT / "物体B" / "export" / "it10000-export", t1 / "object_b" / "it10000-export")
    copytree(ROOT / "物体C" / "export" / "it10000-export", t1 / "object_c" / "it10000-export")
    fusion = ROOT / "背景" / "background_fusion_20260602_101154" / "fusion" / "assets"
    for name in ("background_garden_post.ply", "object_a_fuse_post.ply"):
        copytree(fusion / name, t1 / "blender_fusion_assets" / name)

    print("=== 题目二 ===")
    t2 = STAGING / "topic2"
    for tag in ("act_b_only", "act_abc"):
        ckpt = ROOT / "题目二_ACT" / "outputs" / tag / "checkpoints" / "050000" / "pretrained_model"
        copytree(ckpt / "model.safetensors", t2 / tag / "model.safetensors")
        copytree(ckpt / "config.json", t2 / tag / "config.json")
        copytree(ckpt / "train_config.json", t2 / tag / "train_config.json")

    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    print(f"\n压缩 -> {OUT_ZIP}")
    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
        for f in sorted(STAGING.rglob("*")):
            if f.is_file():
                arc = Path("HW3_model_weights") / f.relative_to(STAGING)
                zf.write(f, arc.as_posix())

    shutil.rmtree(STAGING)
    size_gb = OUT_ZIP.stat().st_size / 1e9
    print(f"完成: {OUT_ZIP} ({size_gb:.2f} GB)")


if __name__ == "__main__":
    main()
