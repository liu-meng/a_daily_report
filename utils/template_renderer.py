"""
模板渲染器 - 用于动态生成HTML报告
"""

import re
from typing import Dict, Any
import datetime


class TemplateRenderer:
    """简单的模板渲染器"""

    @staticmethod
    def render(template: str, context: Dict[str, Any]) -> str:
        """渲染模板"""
        html = template
        html = TemplateRenderer._process_conditionals(html, context)
        html = TemplateRenderer._process_loops(html, context)
        html = TemplateRenderer._replace_variables(html, context)
        return html

    @staticmethod
    def _replace_variables(html: str, context: Dict[str, Any]) -> str:
        """替换变量 {{variable}}"""
        for key, value in context.items():
            if isinstance(value, (str, int, float)):
                placeholder = f"{{{{{key}}}}}"
                html = html.replace(placeholder, str(value))
        return html

    @staticmethod
    def _process_conditionals(html: str, context: Dict[str, Any]) -> str:
        pattern = r'\{%\s*if\s+(\w+)\s*%\}(.*?)\{%\s*endif\s*%\}'

        def replace_match(match):
            var_name = match.group(1)
            content = match.group(2)
            if var_name in context and context[var_name]:
                return content
            return ""

        return re.sub(pattern, replace_match, html, flags=re.DOTALL)

    @staticmethod
    def _process_loops(html: str, context: Dict[str, Any]) -> str:
        pattern = r'\{%\s*for\s+(\w+)\s+in\s+(\w+)\s*%\}(.*?)\{%\s*endfor\s*%\}'

        def replace_match(match):
            item_var = match.group(1)
            list_var = match.group(2)
            content = match.group(3)
            if list_var in context and isinstance(context[list_var], list):
                result = []
                for item in context[list_var]:
                    sub_context = context.copy()
                    sub_context[item_var] = item
                    rendered = TemplateRenderer._replace_variables(content, sub_context)
                    result.append(rendered)
                return "".join(result)
            return ""

        return re.sub(pattern, replace_match, html, flags=re.DOTALL)

    @staticmethod
    def prepare_market_context(date: datetime.date, market_data: Dict[str, Any]) -> Dict[str, Any]:
        indices = market_data.get("indices", {})
        sse = indices.get("sse", {})
        szse = indices.get("szse", {})
        chi_next = indices.get("chi_next", {})

        market_breadth = market_data.get("market_breadth", {})
        sectors = market_data.get("sectors", [])
        capital_flow = market_data.get("capital_flow", {})

        generated_at_dt = datetime.datetime.now()
        generated_at = generated_at_dt.strftime("%Y-%m-%d %H:%M:%S")

        gainers = int(market_breadth.get("gainers", 0) or 0)
        decliners = int(market_breadth.get("decliners", 0) or 0)
        flat_count = int(market_breadth.get("flat_count", 0) or 0)
        limit_up = int(market_breadth.get("limit_up", 0) or 0)
        limit_down = int(market_breadth.get("limit_down", 0) or 0)
        is_excluding_st = bool(market_breadth.get("is_excluding_st", False))
        total_stocks = int(market_breadth.get("total_stocks", gainers + decliners + flat_count) or (gainers + decliners + flat_count))
        if total_stocks <= 0:
            total_stocks = gainers + decliners if (gainers + decliners) > 0 else 1

        up_percent_val = (gainers / total_stocks) * 100 if total_stocks else 0
        flat_percent_val = (flat_count / total_stocks) * 100 if total_stocks else 0
        down_percent_val = (decliners / total_stocks) * 100 if total_stocks else 0
        up_angle = round(up_percent_val * 3.6, 1)

        sse_change = float(sse.get("change", 0) or 0)
        szse_change = float(szse.get("change", 0) or 0)
        chi_next_change = float(chi_next.get("change", 0) or 0)

        max_abs_change = max(abs(sse_change), abs(szse_change), abs(chi_next_change), 1)
        base_height = 100
        min_height = 10
        sse_bar_height = max(base_height * (abs(sse_change) / max_abs_change), min_height)
        szse_bar_height = max(base_height * (abs(szse_change) / max_abs_change), min_height)
        chi_next_bar_height = max(base_height * (abs(chi_next_change) / max_abs_change), min_height)

        sse_volume = float(sse.get("volume", 0) or 0)
        szse_volume = float(szse.get("volume", 0) or 0)
        chi_next_volume = float(chi_next.get("volume", 0) or 0)
        total_turnover_num = float(capital_flow.get("total_volume", 0) or 0)
        if total_turnover_num <= 0:
            total_turnover_num = sse_volume + szse_volume + chi_next_volume
        max_volume = max(sse_volume, szse_volume, chi_next_volume, 1)
        sse_volume_height = max(180 * sse_volume / max_volume, 20)
        szse_volume_height = max(180 * szse_volume / max_volume, 20)
        chi_next_volume_height = max(180 * chi_next_volume / max_volume, 20)

        max_limit = max(limit_up, limit_down, 1)
        limit_up_height = max(220 * limit_up / max_limit, 20)
        limit_down_height = max(220 * limit_down / max_limit, 20)

        def get_trend(change: float) -> str:
            if change > 0:
                return "positive"
            if change < 0:
                return "negative"
            return "neutral"

        def trend_class(trend: str) -> str:
            return "up" if trend == "positive" else "down" if trend == "negative" else "neutral"

        def fmt_percent(val: float) -> str:
            return f"{val:.2f}"

        def fmt_volume_label(val: float) -> str:
            if val >= 10000:
                return f"{val/10000:.2f}万亿"
            return f"{val:.0f}亿"

        def fmt_total_turnover(val: float) -> str:
            if val >= 10000:
                return f"{val/10000:.2f}万亿"
            return f"{val:.0f}亿"

        def sector_at(i: int):
            if i < len(sectors) and isinstance(sectors[i], dict):
                name = str(sectors[i].get("name", f"板块{i+1}"))
                change = float(sectors[i].get("change", 0) or 0)
                return name, change, get_trend(change)
            return f"板块{i+1}", 0.0, "neutral"

        sector1_name, sector1_val, sector1_trend = sector_at(0)
        sector2_name, sector2_val, sector2_trend = sector_at(1)
        sector3_name, sector3_val, sector3_trend = sector_at(2)
        sector4_name, sector4_val, sector4_trend = sector_at(3)

        main_outflow = float(capital_flow.get("main_outflow", 0) or 0)
        capital_flow_trend = "negative" if main_outflow > 0 else "positive" if main_outflow < 0 else "neutral"
        capital_flow_label = f"流出{abs(main_outflow):.1f}亿元" if main_outflow > 0 else f"流入{abs(main_outflow):.1f}亿元" if main_outflow < 0 else "基本持平"

        breadth_summary = (
            f"市场偏强，上涨家数占比 {up_percent_val:.1f}%" if up_percent_val >= 55
            else f"市场偏弱，下跌家数占比 {down_percent_val:.1f}%" if up_percent_val <= 45
            else "市场分化明显，涨跌家数相对均衡"
        )
        limit_summary = (
            "涨停家数明显多于跌停，情绪存在活跃度" if limit_up > limit_down
            else "跌停家数偏多，短线情绪承压" if limit_down > limit_up
            else "涨跌停数量接近，情绪分歧较大"
        )
        limit_note = "（不含ST股）" if is_excluding_st else "（含ST股）"
        turnover_comment = f"全市场成交额约 {fmt_total_turnover(total_turnover_num)}"
        capital_flow_comment = "当前口径下主力净流出，机构风险偏好下降" if capital_flow_trend == "negative" else "当前口径下主力净流入，风险偏好有所修复" if capital_flow_trend == "positive" else "当前口径下主力资金基本持平"
        sector_overview = f"{sector1_name} / {sector2_name} / {sector3_name} / {sector4_name}"
        sector_comment = f"板块轮动围绕 {sector1_name}、{sector2_name} 等方向展开"

        feature_1 = f"市场广度方面，上涨 {gainers} 只、平盘 {flat_count} 只、下跌 {decliners} 只，{breadth_summary}。"
        feature_2 = f"指数表现上，上证 {fmt_percent(sse_change)}%、深成指 {fmt_percent(szse_change)}%、创业板 {fmt_percent(chi_next_change)}%，分化特征清晰。"
        feature_3 = f"成交层面，全市场成交额约 {fmt_total_turnover(total_turnover_num)}，资金博弈仍然激烈。"

        strategy_1 = "若市场仍处于弱势环境，优先控制仓位，避免情绪化追涨。"
        strategy_2 = f"关注相对强势的 {sector1_name}、{sector2_name} 等方向，但只做前排与有承接的标的。"
        strategy_3 = "若是超短线交易，优先等待分歧后的回踩承接，而不是追高。"
        strategy_4 = "若指数连续缩量企稳，再考虑逐步提高风险暴露。"

        flow_1 = f"主力资金口径显示：{capital_flow_label}。"
        flow_2 = f"当前板块热度主要集中在 {sector1_name}、{sector2_name}。"
        flow_3 = f"总成交额约 {fmt_total_turnover(total_turnover_num)}，说明活跃资金仍在，但偏好更聚焦。"
        flow_4 = "若后续出现放量与主力回流共振，市场修复质量会更高。"

        tech_1 = f"上证指数收于 {sse.get('close', 0):.2f} 点，深证成指收于 {szse.get('close', 0):.2f} 点。"
        tech_2 = f"创业板指收于 {chi_next.get('close', 0):.2f} 点，对风险偏好变化最敏感。"
        tech_3 = "短线观察重点在于放量突破还是缩量反抽，二者含义完全不同。"
        tech_4 = f"当前市场涨跌停比为 {limit_up}:{limit_down}，可作为情绪温度计。"

        market_state = '普涨修复' if up_percent_val > 55 else '普跌承压' if up_percent_val < 45 else '结构分化'
        follow_up_view = (
            f"市场广度占优，短线情绪明显回暖。" if up_percent_val >= 70 and capital_flow_trend == "positive"
            else f"指数走强但情绪已偏热，后续更要看承接质量。" if up_percent_val >= 70
            else f"市场仍偏弱，后续先看修复持续性。" if up_percent_val <= 45 and capital_flow_trend == "negative"
            else f"市场分歧仍在，后续重点看主线板块是否继续扩散。"
        )
        core_view = (
            f"{date.strftime('%Y年%-m月%-d日')}A股收盘后，市场整体呈现{market_state}格局。"
            f"三大指数分别录得上证 {fmt_percent(sse_change)}%、深成指 {fmt_percent(szse_change)}%、创业板 {fmt_percent(chi_next_change)}%。"
            f"盘面焦点集中在 {sector1_name}、{sector2_name} 等方向，主力资金{capital_flow_label}。"
            f"{follow_up_view}"
        )

        context = {
            "date_str": date.strftime("%Y-%m-%d"),
            "date_zh": date.strftime("%Y年%-m月%-d日"),
            "generated_at": generated_at,
            "report_id": f"OC-FR-{date.strftime('%Y%m%d')}-{generated_at_dt.strftime('%H%M%S')}",
            "sse_change": fmt_percent(sse_change),
            "sse_close": f"{float(sse.get('close', 0) or 0):.2f}",
            "sse_volume": f"{sse_volume:.0f}",
            "sse_volume_label": fmt_volume_label(sse_volume),
            "sse_trend": get_trend(sse_change),
            "sse_trend_class": trend_class(get_trend(sse_change)),
            "sse_bar_height": int(sse_bar_height),
            "szse_change": fmt_percent(szse_change),
            "szse_close": f"{float(szse.get('close', 0) or 0):.2f}",
            "szse_volume": f"{szse_volume:.0f}",
            "szse_volume_label": fmt_volume_label(szse_volume),
            "szse_trend": get_trend(szse_change),
            "szse_trend_class": trend_class(get_trend(szse_change)),
            "szse_bar_height": int(szse_bar_height),
            "chi_next_change": fmt_percent(chi_next_change),
            "chi_next_close": f"{float(chi_next.get('close', 0) or 0):.2f}",
            "chi_next_volume": f"{chi_next_volume:.0f}",
            "chi_next_volume_label": fmt_volume_label(chi_next_volume),
            "chi_next_trend": get_trend(chi_next_change),
            "chi_next_trend_class": trend_class(get_trend(chi_next_change)),
            "chi_next_bar_height": int(chi_next_bar_height),
            "gainers": gainers,
            "decliners": decliners,
            "flat_count": flat_count,
            "flat_percent": f"{flat_percent_val:.1f}",
            "limit_up": limit_up,
            "limit_down": limit_down,
            "limit_note": limit_note,
            "total_stocks": total_stocks,
            "up_percent": f"{up_percent_val:.1f}",
            "down_percent": f"{down_percent_val:.1f}",
            "up_angle": up_angle,
            "sectors": sectors,
            "capital_flow": f"{main_outflow:.1f}",
            "capital_flow_label": capital_flow_label,
            "capital_flow_trend": capital_flow_trend,
            "capital_flow_trend_class": trend_class(capital_flow_trend),
            "total_turnover": fmt_total_turnover(total_turnover_num),
            "axis_top": f"{max_abs_change:.0f}%",
            "axis_mid1": f"{max_abs_change * 0.67:.1f}%",
            "axis_mid2": f"{max_abs_change * 0.33:.1f}%",
            "axis_bottom": "0%",
            "vol_axis_top": fmt_volume_label(max_volume),
            "vol_axis_mid1": fmt_volume_label(max_volume * 0.67),
            "vol_axis_mid2": fmt_volume_label(max_volume * 0.33),
            "vol_axis_bottom": "0",
            "sse_volume_height": int(sse_volume_height),
            "szse_volume_height": int(szse_volume_height),
            "chi_next_volume_height": int(chi_next_volume_height),
            "limit_up_height": int(limit_up_height),
            "limit_down_height": int(limit_down_height),
            "breadth_summary": breadth_summary,
            "limit_summary": limit_summary,
            "turnover_comment": turnover_comment,
            "capital_flow_comment": capital_flow_comment,
            "sector_overview": sector_overview,
            "sector_comment": sector_comment,
            "sector1_name": sector1_name,
            "sector1_change": f"{sector1_val:+.2f}%",
            "sector1_trend": sector1_trend,
            "sector2_name": sector2_name,
            "sector2_change": f"{sector2_val:+.2f}%",
            "sector2_trend": sector2_trend,
            "sector3_name": sector3_name,
            "sector3_change": f"{sector3_val:+.2f}%",
            "sector3_trend": sector3_trend,
            "sector4_name": sector4_name,
            "sector4_change": f"{sector4_val:+.2f}%",
            "sector4_trend": sector4_trend,
            "feature_1": feature_1,
            "feature_2": feature_2,
            "feature_3": feature_3,
            "strategy_1": strategy_1,
            "strategy_2": strategy_2,
            "strategy_3": strategy_3,
            "strategy_4": strategy_4,
            "flow_1": flow_1,
            "flow_2": flow_2,
            "flow_3": flow_3,
            "flow_4": flow_4,
            "tech_1": tech_1,
            "tech_2": tech_2,
            "tech_3": tech_3,
            "tech_4": tech_4,
            "core_view": core_view,
        }
        return context
