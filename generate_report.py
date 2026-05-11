#!/usr/bin/env python3
"""
A股收盘分析报告生成器 - 可复用版本
"""

import os
import sys
import json
import argparse
import datetime
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

# 添加工具路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'utils'))

class AShareReportGenerator:
    """A股收盘分析报告生成器"""
    
    def __init__(self, config_path: str = None):
        """初始化生成器"""
        self.base_dir = Path(__file__).parent
        self.config = self._load_config(config_path)
        self.template_path = self.base_dir / "template.html"
        
    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """加载配置文件"""
        if config_path is None:
            config_path = self.base_dir / "config.json"
        
        config_path = Path(config_path)
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # 默认配置
        return {
            "output": {
                "base_dir": "/Users/liumeng/Documents/AWIN"
            },
            "telegram": {
                "enabled": True,
                "user_id": "7619356738"
            },
            "data_sources": [
                "东方财富妙想数据库",
                "每日经济新闻", 
                "21世纪经济报道",
                "南方财经网"
            ],
            "chart_colors": {
                "up": "#4ECDC4",
                "down": "#FF6B6B",
                "neutral": "#95A5A6"
            }
        }
    
    def is_trading_day(self, date: datetime.date = None) -> bool:
        """判断是否为交易日"""
        if date is None:
            date = datetime.date.today()
        
        # 排除周末
        if date.weekday() >= 5:  # 5=周六, 6=周日
            return False
        
        # TODO: 添加节假日判断
        return True
    
    def fetch_market_data(self, date: datetime.date = None) -> Tuple[datetime.date, Dict[str, Any]]:
        """获取市场数据（调用MX技能）"""
        from utils.data_fetcher import MXDataFetcher

        fetcher = MXDataFetcher(self.config.get("data_sources", {}).get("em_api_key"))

        if date:
            print(f"获取 {date.strftime('%Y-%m-%d')} 市场数据...")
            trade_date, market_data = fetcher.fetch_index_data(date)
            _, additional_data = fetcher.fetch_market_data(date)
            market_data.update(additional_data)
        else:
            print("获取最新市场数据（自动确定交易日期）...")
            trade_date, market_data = fetcher.fetch_latest_data()

        print(f"交易日期: {trade_date.strftime('%Y-%m-%d')}")
        return trade_date, market_data
    
    def generate_html_report(self, date: datetime.date, market_data: Dict[str, Any]) -> str:
        """生成HTML报告 - 使用完整模板（29KB版本）"""
        # 直接使用完整模板 template.html（29KB版本）
        # 根据2026年3月19日修复记录，必须使用完整模板而非简化模板
        template_path = self.template_path  # 直接使用 template.html
        
        print(f"使用模板: {template_path} ({template_path.stat().st_size} 字节)")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()
        
        # 准备模板上下文
        from utils.template_renderer import TemplateRenderer
        context = TemplateRenderer.prepare_market_context(date, market_data)
        
        # 渲染模板
        html = TemplateRenderer.render(template, context)
        
        return html
    
    def save_report(self, date: datetime.date, html_content: str, output_dir: str = None) -> Path:
        """保存报告文件"""
        if output_dir is None:
            output_dir = self.config.get("output", {}).get("base_dir", "/Users/liumeng/Documents/AWIN")
        
        date_str = date.strftime("%Y-%m-%d")
        report_dir = Path(output_dir) / date_str
        report_dir.mkdir(parents=True, exist_ok=True)
        
        report_file = report_dir / f"A股收盘分析_{date_str}.html"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"报告已保存: {report_file}")
        print(f"文件大小: {report_file.stat().st_size / 1024:.1f} KB")
        
        return report_file
    
    def send_telegram_notification(self, report_file: Path, success: bool = True, error_msg: str = None):
        """发送Telegram通知"""
        if not self.config.get("telegram", {}).get("enabled", False):
            return
        
        try:
            date_str = datetime.date.today().strftime("%Y-%m-%d")
            
            if success:
                file_size = report_file.stat().st_size / 1024  # KB
                message = f"✅ A股收盘分析报告已生成\n\n📅 日期: {date_str}\n📁 文件: {report_file.name}\n📊 大小: {file_size:.1f} KB\n📍 路径: {report_file}"
            else:
                message = f"⚠️ A股分析报告生成失败\n\n📅 日期: {date_str}\n❌ 错误: {error_msg}"
            
            # 调用OpenClaw发送消息
            cmd = [
                "openclaw", "message", "send",
                "--channel", "telegram",
                "--to", self.config["telegram"]["user_id"],
                "--message", message
            ]
            
            subprocess.run(cmd, capture_output=True, text=True)
            print("Telegram通知已发送")
            
        except Exception as e:
            print(f"发送Telegram通知失败: {e}")
    
    def generate_daily_report(self, date: datetime.date = None, output_dir: str = None) -> Optional[Path]:
        """生成每日报告"""
        print("=" * 60)
        print("A股收盘分析报告生成")
        print("=" * 60)
        
        try:
            # 获取市场数据（自动确定交易日期）
            trade_date, market_data = self.fetch_market_data(date)
            
            print(f"使用交易日期: {trade_date.strftime('%Y-%m-%d')}")
            
            # 检查是否为交易日
            if not self.is_trading_day(trade_date):
                print(f"警告: {trade_date.strftime('%Y-%m-%d')} 不是交易日，但数据存在")
                # 继续生成报告，因为数据已经存在
            
            # 生成HTML报告
            html_content = self.generate_html_report(trade_date, market_data)
            
            # 保存报告
            report_file = self.save_report(trade_date, html_content, output_dir)
            
            # 发送通知
            self.send_telegram_notification(report_file, success=True)
            
            print("=" * 60)
            print("报告生成成功!")
            print(f"交易日期: {trade_date.strftime('%Y-%m-%d')}")
            print("=" * 60)
            
            return report_file
            
        except Exception as e:
            print(f"报告生成失败: {e}")
            self.send_telegram_notification(Path(""), success=False, error_msg=str(e))
            return None

def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description="A股收盘分析报告生成器")
    parser.add_argument("--date", help="报告日期 (格式: YYYY-MM-DD)，默认为今天")
    parser.add_argument("--output-dir", help="输出目录，默认为配置中的output_dir")
    parser.add_argument("--config", help="配置文件路径")
    parser.add_argument("--test", action="store_true", help="测试模式，不发送通知")
    
    args = parser.parse_args()
    
    # 解析日期
    if args.date:
        report_date = datetime.datetime.strptime(args.date, "%Y-%m-%d").date()
    else:
        report_date = datetime.date.today()
    
    # 创建生成器
    generator = AShareReportGenerator(args.config)
    
    # 测试模式
    if args.test:
        generator.config["telegram"]["enabled"] = False
    
    # 生成报告
    report_file = generator.generate_daily_report(report_date, args.output_dir)
    
    if report_file:
        print(f"\n✅ 报告生成完成: {report_file}")
        sys.exit(0)
    else:
        print("\n❌ 报告生成失败")
        sys.exit(1)

if __name__ == "__main__":
    main()