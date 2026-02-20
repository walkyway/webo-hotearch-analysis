#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

OUTPUT_DIR = SCRIPT_DIR / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)

db = DatabaseManager()

print("\n=== 生成HTML报告 ===\n")

# 获取TOP 10高分创意
results = db.search_by_score_range(80, 100, 10)
print(f"获取 {len(results)} 条高分创意")

# 生成HTML
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = OUTPUT_DIR / f'report_top10_{timestamp}.html'

# 简单的HTML
html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>微博热搜创意分析 - TOP 10</title>
    <style>
        body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 20px; }}
        h1 {{ text-align: center; color: #333; }}
        .item {{ border: 1px solid #ddd; padding: 20px; margin: 20px 0; border-radius: 10px; }}
        .item.excellent {{ border-left: 5px solid #10b981; }}
        .score {{ float: right; background: #10b981; color: white; padding: 10px 20px; border-radius: 20px; font-weight: bold; }}
        .product {{ color: #0284c7; font-size: 1.2em; font-weight: bold; margin: 10px 0; }}
        .features ul {{ list-style: none; padding: 0; }}
        .features li {{ padding: 5px 0; padding-left: 25px; position: relative; }}
        .features li:before {{ content: "✓"; position: absolute; left: 0; color: #10b981; }}
        .timeline {{ background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔥 微博热搜创意分析 - TOP 10 高分创意</h1>
        <p style="text-align:center">生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
'''

for i, r in enumerate(results, 1):
    features = ''.join(f'<li>{f}</li>' for f in r.get('core_features', []))
    html += f'''
        <div class="item excellent">
            <span class="score">{r.get("total_score", 0)}分</span>
            <h2>{i}. {r.get("topic", "未知")}</h2>
            <div class="product">💡 {r.get("product_name", "待分析")}</div>
            <div class="features">
                <strong>⚙️ 核心功能:</strong>
                <ul>{features}</ul>
            </div>
            <div class="timeline">
                <strong>📖 事件脉络:</strong>
                <p>{r.get("event_timeline", "暂无")}</p>
            </div>
        </div>
    '''

html += '''
    </div>
</body>
</html>
'''

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"报告已保存: {output_path}")

# 打开报告
os.system(f'start "" "{output_path}"')

print("\n=== 完成 ===")
