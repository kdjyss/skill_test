#!/usr/bin/env python3
"""PC 本地搜索模拟脚本 - 搜索文档/图库/备忘录/日历/会议记录"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MOCK_DATA_PATH = os.path.join(SCRIPT_DIR, "..", "references", "mock-data.json")

# 类别名称映射（中文 -> 英文key）
CATEGORY_ALIASES = {
    "文档": "documents",
    "documents": "documents",
    "doc": "documents",
    "图库": "gallery",
    "gallery": "gallery",
    "照片": "gallery",
    "图片": "gallery",
    "photo": "gallery",
    "备忘录": "notes",
    "notes": "notes",
    "笔记": "notes",
    "memo": "notes",
    "日历": "calendar",
    "calendar": "calendar",
    "日程": "calendar",
    "会议": "meetings",
    "会议记录": "meetings",
    "meetings": "meetings",
    "纪要": "meetings",
}


def parse_time_description(time_str: str) -> tuple[datetime, datetime]:
    """将中文时间描述解析为 (start_date, end_date) 范围"""
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # 今天/昨天/前天
    if time_str == "今天":
        return today, today + timedelta(days=1)
    if time_str == "昨天":
        return today - timedelta(days=1), today
    if time_str == "前天":
        return today - timedelta(days=2), today - timedelta(days=1)

    # 本周/上周/这周
    weekday = today.weekday()  # Monday=0
    week_start = today - timedelta(days=weekday)
    if time_str in ("本周", "这周"):
        return week_start, week_start + timedelta(days=7)
    if time_str == "上周":
        return week_start - timedelta(days=7), week_start

    # 本月/上月/上个月
    month_start = today.replace(day=1)
    if time_str == "本月":
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        return month_start, next_month
    if time_str in ("上月", "上个月"):
        if month_start.month == 1:
            prev_month_start = month_start.replace(year=month_start.year - 1, month=12)
        else:
            prev_month_start = month_start.replace(month=month_start.month - 1)
        return prev_month_start, month_start

    # 最近N天/周/月
    m = re.match(r"最近(\d+)(天|周|月)", time_str)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        if unit == "天":
            return today - timedelta(days=n), today + timedelta(days=1)
        elif unit == "周":
            return today - timedelta(weeks=n), today + timedelta(days=1)
        elif unit == "月":
            return today - timedelta(days=n * 30), today + timedelta(days=1)

    # 具体月份: "三月", "3月", "2026年3月", "2026年三月"
    cn_month_map = {
        "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
        "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12,
    }

    # 匹配 "2026年3月" 或 "2026年三月"
    m = re.match(r"(\d{4})年(\d{1,2}|[一二三四五六七八九十]+)月", time_str)
    if m:
        year = int(m.group(1))
        month_str = m.group(2)
        if month_str.isdigit():
            month = int(month_str)
        else:
            month = cn_month_map.get(month_str, None)
            if month is None:
                raise ValueError(f"无法解析月份: {month_str}")
        start = datetime(year, month, 1)
        if month == 12:
            end = datetime(year + 1, 1, 1)
        else:
            end = datetime(year, month + 1, 1)
        return start, end

    # 匹配 "3月" 或 "三月"
    m = re.match(r"(\d{1,2}|[一二三四五六七八九十]+)月$", time_str)
    if m:
        month_str = m.group(1)
        if month_str.isdigit():
            month = int(month_str)
        else:
            month = cn_month_map.get(month_str, None)
            if month is None:
                raise ValueError(f"无法解析月份: {month_str}")
        year = today.year
        start = datetime(year, month, 1)
        if month == 12:
            end = datetime(year + 1, 1, 1)
        else:
            end = datetime(year, month + 1, 1)
        return start, end

    raise ValueError(f"无法解析时间描述: {time_str}")


def calculate_score(item: dict, keywords: list[str]) -> int:
    """计算搜索相关度分数: title(3) > tags(2) > preview(1)"""
    score = 0
    title = item.get("title", "").lower()
    tags = [t.lower() for t in item.get("tags", [])]
    preview = item.get("preview", "").lower()

    for kw in keywords:
        kw_lower = kw.lower()
        if kw_lower in title:
            score += 3
        if any(kw_lower in tag for tag in tags):
            score += 2
        if kw_lower in preview:
            score += 1
    return score


def search(keyword: str, category: str = None, time_str: str = None, limit: int = None) -> dict:
    """执行搜索并返回结果"""
    # 加载数据
    with open(MOCK_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    categories = data.get("categories", {})

    # 解析时间范围
    time_range = None
    if time_str:
        try:
            time_range = parse_time_description(time_str)
        except ValueError as e:
            return {"query": keyword, "time_filter": time_str, "error": str(e), "total": 0, "results": {}}

    # 类别过滤
    if category:
        cat_key = CATEGORY_ALIASES.get(category.lower(), category.lower())
        if cat_key in categories:
            search_categories = {cat_key: categories[cat_key]}
        else:
            return {"query": keyword, "category_filter": category, "error": f"未知类别: {category}", "total": 0, "results": {}}
    else:
        search_categories = categories

    # 分词（简单按空格分割，支持多关键词）
    keywords = keyword.strip().split()

    results = {}
    total = 0

    for cat_key, cat_data in search_categories.items():
        matched_items = []
        for item in cat_data.get("items", []):
            score = calculate_score(item, keywords)
            if score <= 0:
                continue

            # 时间过滤
            if time_range:
                modified_str = item.get("modified", "")
                try:
                    modified_date = datetime.strptime(modified_str, "%Y-%m-%d")
                    if not (time_range[0] <= modified_date < time_range[1]):
                        continue
                except ValueError:
                    continue

            result_item = {**item, "score": score}
            matched_items.append(result_item)

        # 按 score 降序, modified 降序排列
        matched_items.sort(key=lambda x: (-x["score"], x.get("modified", "")), reverse=False)
        matched_items.sort(key=lambda x: -x["score"])

        if limit and len(matched_items) > limit:
            matched_items = matched_items[:limit]

        results[cat_key] = matched_items
        total += len(matched_items)

    response = {
        "query": keyword,
        "total": total,
        "results": results,
    }
    if time_str:
        response["time_filter"] = time_str
    if category:
        response["category_filter"] = category

    return response


def main():
    parser = argparse.ArgumentParser(description="PC 本地搜索模拟")
    parser.add_argument("--keyword", "-k", required=True, help="搜索关键词（多个关键词用空格分隔）")
    parser.add_argument("--category", "-c", default=None, help="类别过滤（documents/gallery/notes/calendar/meetings 或中文名）")
    parser.add_argument("--time", "-t", default=None, help="时间描述过滤（如：今天、上周、本月、最近三天、三月）")
    parser.add_argument("--limit", "-l", type=int, default=None, help="每类最大结果数")

    args = parser.parse_args()
    result = search(args.keyword, args.category, args.time, args.limit)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
