# 编译 NeurIPS 风格 HW3 实验报告 PDF
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path "HW3_report.tex")) {
    Write-Host "未找到 HW3_report.tex，请先运行: python ../scripts/generate_hw3_latex_report.py"
    exit 1
}

foreach ($i in 1..2) {
    xelatex -interaction=nonstopmode HW3_report.tex
    if ($LASTEXITCODE -ne 0) {
        Write-Host "xelatex 第 $i 次编译失败，请检查 .log"
        exit $LASTEXITCODE
    }
}

Write-Host "已生成: $PSScriptRoot\HW3_report.pdf"
