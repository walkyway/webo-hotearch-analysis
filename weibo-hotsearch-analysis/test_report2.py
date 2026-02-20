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

html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微博热搜产品创意分析报告</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            line-height: 1.6;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: white;
            border-radius: 20px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }
        .header h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .summary-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        }
        .summary-card h3 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.5em;
        }
        .summary-card p { color: #888; font-size: 0.9em; }
        .hot-item {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.1);
            border-left: 6px solid #10b981;
        }}
        .hot-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        .hot-title h2 { color: #333; font-size: 1.6em; }
        .score-badge {
            padding: 12px 25px;
            border-radius: 30px;
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
            font-weight: bold;
            font-size: 1.3em;
        }
        .section { margin: 25px 0; }
        .section-title {
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 15px;
            font-weight: 700;
        }
        .event-timeline {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 15px;
            line-height: 1.9;
        }
        .product-idea {
            background: #f0f9ff;
            padding: 30px;
            border-radius: 15px;
            border: 2px solid #bae6fd;
        }
        .product-name {
            font-size: 1.5em;
            color: #0284c7;
            margin-bottom: 20px;
            font-weight: 800;
        }
        .feature-list { list-style: none; }
        .feature-list li {
            padding: 8px 0;
            padding-left: 30px;
            position: relative;
        }
        .feature-list li:before {
            content: "✓";
            position: absolute;
            left: 0;
            color: #10b981;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔥 微博热搜产品创意分析报告 - TOP 10</h1>
            <p>生成时间：{report_time}</p>
        </div>

        <div class="summary">
            <div class="summary-card">
                <h3>{total_count}</h3>
                <p>高分创意数</p>
            </div>
            <div class="summary-card">
                <h3>{avg_score:.1f}</h3>
                <p>平均评分</p>
            </div>
        </div>

        {items_html}
    </div>
</body>
</html>
"""

items_html = ""
total_score = 0

for i, result in enumerate(results, 1):
    topic = result.get('topic', '未知话题')
    product_name = result.get('product_name', '待分析')
    core_features = result.get('core_features', [])
    event_timeline = result.get('event_timeline', '')
    total = result.get('total_score', 60)
    total_score += total

    features_html = ""
    if core_features:
        features_html = "<ul class='feature-list'>"
        for feature in core_features:
            features_html += f"<li>{feature}</li>"
        features_html += "</ul>"

    items_html += f"""
    <div class="hot-item">
        <div class="hot-header">
            <div class="hot-title">
                <h2>{i}. {topic}</h2>
            </div>
            <div class="score-badge">{total}分</div>
        </div>

        <div class="section">
            <div class="section-title">💡 产品创意</div>
            <div class="product-idea">
                <div class="product-name">{product_name}</div>
                {features_html}
            </div>
        </div>

        <div class="section">
            <div class="section-title">📖 事件脉络</div>
            <div class="event-timeline">{event_timeline}</div>
        </div>
    </div>
    """

avg_score = total_score / len(results) if results else 0
html_content = html_template.format(
    report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    total_count=len(results),
    avg_score=avg_score,
    items_html=items_html
)

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"报告已保存: {output_path}")

# 打开报告
os.system(f'start "" "{output_path}"')

print("\n=== 完成 ===")
