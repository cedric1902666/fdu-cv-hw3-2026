# 题目二：LeRobot ACT 跨环境泛化

对应 `HW3_计算机视觉.pdf` 题目二。

## 任务对照

| 步骤 | 脚本 | 说明 |
|------|------|------|
| 1. 仅环境 B 训练 | `scripts/train.sh b_only` | splitB → `outputs/act_b_only` |
| 2. A+B+C 联合训练 | `scripts/train.sh abc` | splitABC → `outputs/act_abc` |
| 3. 环境 D Zero-shot | `scripts/eval.sh` | 对比两模型 Action L1 / 成功率代理 |

## 数据集

- 助教划分（推荐）：https://huggingface.co/datasets/xiaoma26/calvin-lerobot  
  - `splitA` / `splitB` / `splitC` / `splitD`
- PDF 原始链接：https://huggingface.co/datasets/huiwon/calvin_task_ABC_D/tree/main

下载后目录：

```text
data/
├── splitA/
├── splitB/
├── splitC/
├── splitD/
└── splitABC/    # preprocess 自动生成
```

## 本机 Y9000P（4060 8GB）— 全部放 D 盘

**不要再用 C 盘。** 脚本已把虚拟环境、pip/HuggingFace/torch 缓存都指到 D 盘。

| 内容 | 路径 |
|------|------|
| 项目代码 | `D:\2026\ds26spring\计算机视觉\期末pj\题目二_ACT\` |
| 虚拟环境 | `题目二_ACT\.venv\` |
| 数据集 | `题目二_ACT\data\splitA~D\` |
| 统一缓存 | `D:\lerobot_cache\`（pip / HF / torch / 临时文件） |

清理完 C 盘空间后，在 PowerShell 中：

```powershell
cd "D:\2026\ds26spring\计算机视觉\期末pj\题目二_ACT"

# 每次新开终端先加载 D 盘环境变量
. .\scripts\env_d_drive.ps1

# 1. 安装（仅首次，venv 在 D 盘项目内）
.\scripts\setup_env.ps1

# 2. 下载数据（写入 data/，HF 缓存走 D:\lerobot_cache）
.\scripts\download_data.ps1

# 3. 预处理
.\scripts\preprocess.ps1

# 4. 训练（8GB 显存 batch_size=4）
.\scripts\train.ps1 b_only
.\scripts\train.ps1 abc

# 5. 评估 splitD
.\scripts\eval.ps1
```

### 若 C 盘已被占满，可手动删这些（可选）

- `C:\Users\Cedric\.cache\huggingface\`（旧 HF 缓存）
- `C:\Users\Cedric\AppData\Local\pip\Cache\`
- 全局 Python 包不影响本项目（我们用 `.venv`）

---

## Linux 服务器（可选，当前不用可忽略）

```bash
cd 题目二_ACT
bash run_all.sh
```

或分步：

```bash
bash scripts/setup_env.sh
conda activate act_hw

bash scripts/download_data.sh   # 下载四个 split（体积较大，需耐心）
bash scripts/preprocess.sh      # patch stats + 合并 ABC

bash scripts/train.sh b_only    # 任务 1
bash scripts/train.sh abc       # 任务 2

bash scripts/eval.sh            # 任务 3：splitD zero-shot
```

## 输出

```text
outputs/act_b_only/     # 仅 B 训练日志 + checkpoint
outputs/act_abc/        # ABC 联合训练
results/
├── act_b_only_splitD.json
└── act_abc_splitD.json
```

## 报告可用内容

- 训练日志 `outputs/*/train.log` 中的 **Action L1 Loss** 曲线（可接 WandB）
- `results/*.json` 中 splitD 的 **action_l1_mean** 与 **success_rate_proxy**
- 对比：单环境 B vs 多环境 ABC 在环境 D 上的泛化差异

## 注意事项

1. 数据集为 **LeRobot v2.1**，需 `lerobot==0.3.3`（已写入 `setup_env.sh`）。
2. 首次使用需运行 `patch_episodes_stats.py`（已包含在 `preprocess.sh`）。
3. 完整数据集体积大，建议在 **aliyun GPU 服务器** 上训练；本地 8GB 显存可减小 `--batch_size` 做调试。
4. `eval_split_d.py` 为**离线** Zero-shot 评估（在 splitD 演示数据上比较预测动作与 GT），报告可结合 CALVIN 任务语义分析 Visual Distribution Shift。

## 上传到服务器

```powershell
scp -r "D:\2026\ds26spring\计算机视觉\期末pj\题目二_ACT" aliyun:~/final_task1/
```

服务器上：

```bash
cd ~/final_task1/题目二_ACT
bash run_all.sh
```
