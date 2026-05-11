# A股收盘分析报告模板库

这个目录包含用于生成每日A股收盘分析报告的可复用模板和脚本。

## 目录结构

```
a_share_report_templates/
├── README.md                    # 本文档
├── template.html                # 主HTML报告模板
├── generate_report.py           # Python报告生成脚本
├── generate_report.sh           # Shell报告生成脚本
├── config.json                  # 配置文件
├── utils/                       # 工具函数
│   ├── __init__.py
│   ├── date_utils.py           # 日期处理工具
│   ├── data_fetcher.py         # 数据获取工具
│   └── html_generator.py       # HTML生成工具
└── examples/                   # 示例文件
    └── sample_report_2026-03-17.html
```

## 使用方法

### 1. 快速生成报告
```bash
# 使用Python脚本
python3 generate_report.py --date 2026-03-18 --output-dir /Users/liumeng/Documents/AWIN

# 使用Shell脚本
./generate_report.sh 2026-03-18
```

### 2. 定时任务配置
定时任务应该调用这些可复用的脚本，而不是每次都重新生成所有内容。

## 模板变量

HTML模板支持以下变量替换：

| 变量 | 说明 | 示例 |
|------|------|------|
| {{DATE}} | 报告日期 | 2026-03-18 |
| {{DATE_ZH}} | 中文日期 | 2026年3月18日 |
| {{REPORT_ID}} | 报告编号 | OC-FR-20260318-2000 |
| {{GENERATED_AT}} | 生成时间 | 2026-03-18 20:00:00 |
| {{DATA_SOURCES}} | 数据来源 | 东方财富妙想数据库等 |
| {{INDEX_DATA}} | 指数数据JSON | {"sse": {"close": 4049.91, "change": -0.85}} |
| {{MARKET_DATA}} | 市场数据JSON | {"gainers": 800, "decliners": 4500} |

## 配置说明

编辑 `config.json` 文件可以配置：
- 数据源API密钥
- 输出目录
- Telegram通知设置
- 图表颜色方案
- 报告样式