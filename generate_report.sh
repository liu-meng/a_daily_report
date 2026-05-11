#!/bin/bash

# A股收盘分析报告生成脚本 - 简化版
# 用于定时任务调用

set -e

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 获取今天日期
TODAY=$(date +%Y-%m-%d)
echo "========================================"
echo "A股收盘分析报告生成 - $TODAY"
echo "========================================"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到python3"
    exit 1
fi

# 检查模板文件
if [ ! -f "template.html" ]; then
    echo "错误: 模板文件不存在"
    exit 1
fi

# 执行Python脚本
echo "执行报告生成脚本..."
python3 generate_report.py --date "$TODAY"

# 检查执行结果
if [ $? -eq 0 ]; then
    echo "✅ 报告生成成功"
    exit 0
else
    echo "❌ 报告生成失败"
    exit 1
fi