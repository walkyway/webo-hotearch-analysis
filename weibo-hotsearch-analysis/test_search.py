#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

db = DatabaseManager()

print("\n=== 测试检索功能 ===\n")

# 1. 列出所有日期
print("1. 所有日期:")
dates = db.get_all_dates()
for date in dates:
    stats = db.get_statistics(date)
    print(f"  {date}: {stats['total_count']}条, 平均{stats['avg_score']}分")

# 2. 按日期查询
print("\n2. 按日期查询 (今天):")
today = dates[0]
results = db.search_by_date(today)
print(f"  找到 {len(results)} 条结果")
for r in results[:2]:
    print(f"  - {r['topic']}: {r['product_name']} ({r['total_score']}分)")

# 3. 按关键字查询
print("\n3. 按关键字查询 (安全):")
results = db.search_by_keyword("安全")
print(f"  找到 {len(results)} 条结果")
for r in results[:3]:
    print(f"  - {r['topic']}: {r['product_name']} ({r['total_score']}分)")

# 4. 按分数查询
print("\n4. 按分数查询 (80-100分):")
results = db.search_by_score_range(80, 100, 5)
print(f"  找到 {len(results)} 条结果")
for r in results:
    print(f"  - {r['topic']}: {r['product_name']} ({r['total_score']}分)")

# 5. 总体统计
print("\n5. 总体统计:")
stats = db.get_statistics()
print(f"  总分析数: {stats['total_count']}")
print(f"  优秀创意: {stats['excellent_count']}")
print(f"  良好创意: {stats['good_count']}")
print(f"  平均分: {stats['avg_score']}")

print("\n=== 测试完成 ===")
