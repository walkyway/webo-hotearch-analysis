#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

# 导入生成函数
from generate_report_from_db import generate_html_report

db = DatabaseManager()
OUTPUT_DIR = SCRIPT_DIR / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)

print("\n=== 生成HTML报告 ===\n")

# 获取TOP 10高分创意
results = db.search_by_score_range(80, 100, 10)
print(f"1. 获取 {len(results)} 条高分创意")

# 生成报告
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = OUTPUT_DIR / f'report_top10_{timestamp}.html'

print(f"2. 生成报告...")
generate_html_report(results, str(output_path))

print(f"3. 报告已保存: {output_path}")

# 在浏览器中打开
import subprocess
try:
    subprocess.run(['start', '', str(output_path)], shell=True)
    print(f"4. 已在浏览器中打开")
except:
    print(f"4. 请手动打开: {output_path}")

print("\n=== 完成 ===")
