#!/usr/bin/env python3
"""
生成上一个交易日A股收盘分析报告
用于定时任务，确保使用正确的交易日期
"""

import os
import sys
import datetime
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from utils.date_utils import TradingDayChecker
from generate_report import AShareReportGenerator

def main():
    """主函数"""
    print("=" * 60)
    print("上一个交易日A股收盘分析报告生成")
    print("=" * 60)
    
    # 获取上一个交易日
    today = datetime.date.today()
    prev_trading_day = TradingDayChecker.get_previous_trading_day(today)
    
    print(f"今天: {today.strftime('%Y-%m-%d')}")
    print(f"上一个交易日: {prev_trading_day.strftime('%Y-%m-%d')}")
    
    # 检查数据是否可用（简单检查：如果是今天或未来，数据可能不可用）
    if prev_trading_day >= today:
        print("错误: 无法获取今天或未来的交易数据")
        print("请等待收盘后再运行此脚本")
        sys.exit(1)
    
    # 创建生成器
    generator = AShareReportGenerator()
    
    # 生成报告
    report_file = generator.generate_daily_report(prev_trading_day)
    
    if report_file:
        print(f"\n✅ 报告生成完成: {report_file}")
        print(f"📅 交易日期: {prev_trading_day.strftime('%Y-%m-%d')}")
        sys.exit(0)
    else:
        print("\n❌ 报告生成失败")
        sys.exit(1)

if __name__ == "__main__":
    main()