"""
日期处理工具
"""

import datetime
from typing import List, Optional

class TradingDayChecker:
    """交易日检查器"""
    
    # 中国节假日（示例，需要更新）
    CHINA_HOLIDAYS = {
        2026: [
            "2026-01-01",  # 元旦
            "2026-01-28", "2026-01-29", "2026-01-30",  # 春节
            "2026-04-04", "2026-04-05", "2026-04-06",  # 清明节
            "2026-05-01", "2026-05-02", "2026-05-03",  # 劳动节
            "2026-06-08", "2026-06-09", "2026-06-10",  # 端午节
            "2026-09-15", "2026-09-16", "2026-09-17",  # 中秋节
            "2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04",  # 国庆节
            "2026-10-05", "2026-10-06", "2026-10-07"
        ]
    }
    
    @classmethod
    def is_trading_day(cls, date: datetime.date = None) -> bool:
        """判断是否为交易日"""
        if date is None:
            date = datetime.date.today()
        
        # 1. 排除周末
        if date.weekday() >= 5:  # 5=周六, 6=周日
            return False
        
        # 2. 排除节假日
        date_str = date.strftime("%Y-%m-%d")
        year = date.year
        
        if year in cls.CHINA_HOLIDAYS:
            if date_str in cls.CHINA_HOLIDAYS[year]:
                return False
        
        # 3. 排除调休工作日（这里需要更复杂的逻辑）
        # 暂时返回True
        
        return True
    
    @classmethod
    def get_next_trading_day(cls, date: datetime.date = None, days: int = 1) -> datetime.date:
        """获取下一个交易日"""
        if date is None:
            date = datetime.date.today()
        
        current = date
        found = 0
        
        while found < days:
            current += datetime.timedelta(days=1)
            if cls.is_trading_day(current):
                found += 1
        
        return current
    
    @classmethod
    def get_previous_trading_day(cls, date: datetime.date = None, days: int = 1) -> datetime.date:
        """获取上一个交易日"""
        if date is None:
            date = datetime.date.today()
        
        current = date
        found = 0
        
        while found < days:
            current -= datetime.timedelta(days=1)
            if cls.is_trading_day(current):
                found += 1
        
        return current
    
    @classmethod
    def get_trading_days_in_range(cls, start_date: datetime.date, end_date: datetime.date) -> List[datetime.date]:
        """获取指定范围内的所有交易日"""
        trading_days = []
        current = start_date
        
        while current <= end_date:
            if cls.is_trading_day(current):
                trading_days.append(current)
            current += datetime.timedelta(days=1)
        
        return trading_days

def format_date_zh(date: datetime.date) -> str:
    """格式化中文日期"""
    return date.strftime("%Y年%-m月%-d日")

def format_date_en(date: datetime.date) -> str:
    """格式化英文日期"""
    return date.strftime("%Y-%m-%d")

def parse_date(date_str: str) -> datetime.date:
    """解析日期字符串"""
    for fmt in ["%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"]:
        try:
            return datetime.datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"无法解析日期: {date_str}")