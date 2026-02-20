#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTML报告生成器
读取分析结果并生成可视化HTML报告
"""

import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_html_report(hot_searches: List[Dict], analyses: List[Dict], output_path: str) -> str:
    """
    生成HTML分析报告

    Args:
        hot_searches: 热搜列表
        analyses: 分析结果列表
        output_path: 输出文件路径

    Returns:
        生成的HTML文件路径
    """
    html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微博热搜产品创意分析报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            background: white;
            border-radius: 20px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .header h1 {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 800;
        }}
        .header p {{
            color: #666;
            font-size: 1.1em;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .summary-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
            transition: transform 0.3s ease;
        }}
        .summary-card:hover {{
            transform: translateY(-5px);
        }}
        .summary-card h3 {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 2.5em;
            margin-bottom: 5px;
            font-weight: 800;
        }}
        .summary-card p {{
            color: #888;
            font-size: 0.95em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .hot-item {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            border-left: 6px solid #ddd;
            position: relative;
            overflow: hidden;
        }}
        .hot-item::before {{
            content: "";
            position: absolute;
            top: 0;
            right: 0;
            width: 150px;
            height: 150px;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
            border-radius: 0 0 0 100%;
        }}
        .hot-item:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }}
        .hot-item.excellent {{
            border-left-color: #10b981;
            background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
        }}
        .hot-item.excellent::after {{
            content: "🏆";
            position: absolute;
            top: 20px;
            right: 20px;
            font-size: 2em;
        }}
        .hot-item.good {{
            border-left-color: #3b82f6;
            background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
        }}
        .hot-item.normal {{
            border-left-color: #f59e0b;
        }}
        .hot-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            position: relative;
            z-index: 1;
        }}
        .hot-rank {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 55px;
            height: 55px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.4em;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }}
        .hot-title {{
            flex: 1;
            margin: 0 20px;
        }}
        .hot-title h2 {{
            color: #333;
            font-size: 1.6em;
            margin-bottom: 8px;
            font-weight: 700;
        }}
        .hot-meta {{
            display: flex;
            gap: 20px;
            color: #888;
            font-size: 0.9em;
            flex-wrap: wrap;
        }}
        .hot-meta span {{
            background: #f3f4f6;
            padding: 5px 12px;
            border-radius: 20px;
            display: inline-flex;
            align-items: center;
            gap: 5px;
        }}
        .score-badge {{
            padding: 12px 25px;
            border-radius: 30px;
            font-weight: bold;
            font-size: 1.3em;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        .score-excellent {{
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
        }}
        .score-good {{
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
            color: white;
        }}
        .score-normal {{
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            color: white;
        }}
        .section {{
            margin: 25px 0;
            position: relative;
            z-index: 1;
        }}
        .section-title {{
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            font-weight: 700;
        }}
        .section-title::before {{
            content: "";
            width: 5px;
            height: 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin-right: 12px;
            border-radius: 3px;
        }}
        .event-timeline {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            padding: 25px;
            border-radius: 15px;
            color: #495057;
            line-height: 1.9;
            border-left: 4px solid #667eea;
        }}
        .product-idea {{
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
            padding: 30px;
            border-radius: 15px;
            border: 2px solid #bae6fd;
            position: relative;
        }}
        .product-idea::before {{
            content: "💡";
            position: absolute;
            top: -15px;
            right: 20px;
            font-size: 2em;
        }}
        .product-name {{
            font-size: 1.5em;
            color: #0284c7;
            margin-bottom: 20px;
            font-weight: 800;
            padding-bottom: 15px;
            border-bottom: 2px solid #bae6fd;
        }}
        .product-features {{
            margin: 20px 0;
        }}
        .product-features ul {{
            list-style: none;
        }}
        .product-features li {{
            margin: 12px 0;
            padding-left: 35px;
            position: relative;
            transition: transform 0.2s ease;
        }}
        .product-features li:hover {{
            transform: translateX(5px);
        }}
        .product-features li::before {{
            content: "✓";
            position: absolute;
            left: 0;
            color: #10b981;
            font-weight: bold;
            font-size: 1.2em;
            width: 25px;
            height: 25px;
            background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .target-users {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-top: 20px;
            color: #666;
            border-left: 4px solid #3b82f6;
        }}
        .target-users strong {{
            color: #3b82f6;
            font-size: 1.1em;
        }}
        .unique-value {{
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            padding: 20px;
            border-radius: 12px;
            margin-top: 20px;
            color: #92400e;
            font-style: italic;
            border-left: 4px solid #f59e0b;
        }}
        .score-breakdown {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-top: 20px;
        }}
        .score-item {{
            text-align: center;
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            transition: transform 0.3s ease;
        }}
        .score-item:hover {{
            transform: translateY(-3px);
        }}
        .score-item .label {{
            font-size: 0.9em;
            color: #888;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .score-item .value {{
            font-size: 2em;
            font-weight: 800;
        }}
        .score-item .value.interesting {{
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        .score-item .value.useful {{
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        .score-item .value.total {{
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        .footer {{
            text-align: center;
            color: white;
            padding: 40px;
            font-size: 0.9em;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }}
        @media (max-width: 768px) {{
            .hot-header {{
                flex-direction: column;
                text-align: center;
            }}
            .hot-title {{
                margin: 15px 0;
            }}
            .score-breakdown {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔥 微博热搜产品创意分析报告</h1>
            <p>生成时间：{report_time}</p>
        </div>

        <div class="summary">
            <div class="summary-card">
                <h3>{total_count}</h3>
                <p>分析话题数</p>
            </div>
            <div class="summary-card">
                <h3>{excellent_count}</h3>
                <p>优秀创意 (>80分)</p>
            </div>
            <div class="summary-card">
                <h3>{good_count}</h3>
                <p>良好创意 (60-80分)</p>
            </div>
            <div class="summary-card">
                <h3>{avg_score:.1f}</h3>
                <p>平均评分</p>
            </div>
        </div>

        {items_html}

        <div class="footer">
            <p><strong>本报告由AI自动生成</strong></p>
            <p>评分标准：有趣度80% + 有用度20%</p>
            <p>生成时间：{report_time}</p>
        </div>
    </div>
</body>
</html>
"""

    items_html = ""
    excellent_count = 0
    good_count = 0
    total_score = 0

    for i, hot_item in enumerate(hot_searches):
        # 获取对应的分析结果
        if i < len(analyses):
            analysis = analyses[i]
        else:
            analysis = {}

        rank = hot_item.get('rank', i + 1)
        title = hot_item.get('word', '未知话题')
        hot_rank = hot_item.get('hot_rank', 0)
        category = hot_item.get('category', '综合')
        description = hot_item.get('description', '')

        # 从分析结果获取数据
        event_timeline = analysis.get('event_timeline', f'{title} - 这是一个热门话题，正在引发广泛关注和讨论。')
        product_idea = analysis.get('product_idea', {})
        scores = analysis.get('scores', {'interestingness': 50, 'usefulness': 10, 'total': 60})

        interestingness = scores.get('interestingness', 50)
        usefulness = scores.get('usefulness', 10)
        total = scores.get('total', 60)

        total_score += total

        # 确定等级和样式
        if total >= 80:
            level_class = "excellent"
            score_class = "score-excellent"
            excellent_count += 1
        elif total >= 60:
            level_class = "good"
            score_class = "score-good"
            good_count += 1
        else:
            level_class = "normal"
            score_class = "score-normal"

        # 构建产品功能列表
        features = product_idea.get('core_features', [])
        features_html = ""
        if features:
            features_html = "<div class='product-features'><ul>"
            for feature in features:
                features_html += f"<li>{feature}</li>"
            features_html += "</ul></div>"

        # 构建独特价值主张
        unique_value = product_idea.get('unique_value', '该产品紧扣热点话题，具有创新性和市场潜力。')
        unique_value_html = f"<div class='unique-value'><strong>💎 独特价值：</strong>{unique_value}</div>"

        items_html += f"""
        <div class="hot-item {level_class}">
            <div class="hot-header">
                <div class="hot-rank">#{rank}</div>
                <div class="hot-title">
                    <h2>{title}</h2>
                    <div class="hot-meta">
                        <span>🔥 热度: {hot_rank:,}</span>
                        <span>📊 类别: {category}</span>
                    </div>
                </div>
                <div class="score-badge {score_class}">{total}分</div>
            </div>

            <div class="section">
                <div class="section-title">📖 事件脉络</div>
                <div class="event-timeline">{event_timeline}</div>
            </div>

            <div class="section">
                <div class="section-title">💡 产品创意</div>
                <div class="product-idea">
                    <div class="product-name">{product_idea.get('name', title + ' 相关产品' if title else '待分析')}</div>
                    {features_html}
                    <div class="target-users">
                        <strong>👥 目标用户：</strong>{product_idea.get('target_users', '待进一步分析确定目标用户群体')}
                    </div>
                    {unique_value_html}
                </div>
            </div>

            <div class="section">
                <div class="section-title">📊 评分详情</div>
                <div class="score-breakdown">
                    <div class="score-item">
                        <div class="label">有趣度 (80%)</div>
                        <div class="value interesting">{interestingness}</div>
                    </div>
                    <div class="score-item">
                        <div class="label">有用度 (20%)</div>
                        <div class="value useful">{usefulness}</div>
                    </div>
                    <div class="score-item">
                        <div class="label">总分</div>
                        <div class="value total">{total}</div>
                    </div>
                </div>
            </div>
        </div>
        """

    avg_score = total_score / len(hot_searches) if hot_searches else 0

    html_content = html_template.format(
        report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_count=len(hot_searches),
        excellent_count=excellent_count,
        good_count=good_count,
        avg_score=avg_score,
        items_html=items_html
    )

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    return output_path

def main():
    """主函数"""
    print("📊 HTML报告生成器", file=sys.stderr)
    print("="*50, file=sys.stderr)

    # 检查输入文件
    hot_search_path = os.path.join(OUTPUT_DIR, 'hot_search_raw.json')
    analysis_path = os.path.join(OUTPUT_DIR, 'analysis_results.json')

    if not os.path.exists(hot_search_path):
        print(f"❌ 错误: 找不到热搜数据文件 {hot_search_path}", file=sys.stderr)
        print("请先运行主脚本获取热搜数据", file=sys.stderr)
        return 1

    # 读取热搜数据
    print("📖 读取热搜数据...", file=sys.stderr)
    with open(hot_search_path, 'r', encoding='utf-8') as f:
        hot_searches = json.load(f)

    # 读取分析结果
    analyses = []
    if os.path.exists(analysis_path):
        print("📖 读取分析结果...", file=sys.stderr)
        with open(analysis_path, 'r', encoding='utf-8') as f:
            analyses = json.load(f)
    else:
        print("⚠️  未找到分析结果，将生成默认报告", file=sys.stderr)
        # 创建默认分析
        for item in hot_searches:
            analyses.append({
                "event_timeline": f"{item.get('word', '')} - 正在分析中",
                "scores": {"interestingness": 50, "usefulness": 10, "total": 60},
                "product_idea": {
                    "name": "待分析",
                    "core_features": ["功能分析中"],
                    "target_users": "待确定",
                    "unique_value": "等待AI分析"
                }
            })

    # 生成HTML报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"weibo_hot_analysis_{timestamp}.html")

    print(f"\n🎨 生成HTML报告...", file=sys.stderr)
    generate_html_report(hot_searches, analyses, output_path)

    print(f"\n✅ 报告生成成功!", file=sys.stderr)
    print(f"📁 文件路径: {output_path}", file=sys.stderr)
    print(f"🌐 请在浏览器中打开查看", file=sys.stderr)

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n❌ 发生错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
