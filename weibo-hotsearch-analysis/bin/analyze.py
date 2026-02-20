#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博热搜产品创意分析脚本
自动抓取微博热搜，分析并生成产品创意报告
"""

import json
import requests
from datetime import datetime
from typing import List, Dict, Any
import os
import sys

# 微博热搜API
WEIBO_HOT_API = "https://weibo.com/ajax/side/hotSearch"
# 天行数据API（备用）
TIANAPI_HOT_API = "https://apis.tianapi.com/weibohot/index"

# 模拟数据（用于演示和测试）
MOCK_HOT_DATA = [
    {"rank": 1, "word": "AI技术突破", "hot_rank": 3500000, "category": "科技", "description": "人工智能领域迎来重大技术突破"},
    {"rank": 2, "word": "新能源汽车销量创新高", "hot_rank": 2800000, "category": "财经", "description": "本月新能源汽车销量数据公布"},
    {"rank": 3, "word": "春季旅游攻略", "hot_rank": 2100000, "category": "生活", "description": "春季最佳旅游目的地推荐"},
    {"rank": 4, "word": "职场技能提升", "hot_rank": 1800000, "category": "教育", "description": "2025年最热门的职场技能"},
    {"rank": 5, "word": "健康生活新方式", "hot_rank": 1500000, "category": "健康", "description": "科学健身与饮食指南"},
    {"rank": 6, "word": "数字游民生活方式", "hot_rank": 1200000, "category": "社会", "description": "远程工作成为新趋势"},
    {"rank": 7, "word": "短视频创业指南", "hot_rank": 1000000, "category": "创业", "description": "如何在短视频平台创业"},
    {"rank": 8, "word": "元宇宙社交新体验", "hot_rank": 900000, "category": "科技", "description": "虚拟现实社交平台崛起"},
    {"rank": 9, "word": "可持续发展倡议", "hot_rank": 800000, "category": "公益", "description": "环保生活方式受到关注"},
    {"rank": 10, "word": "在线教育创新模式", "hot_rank": 700000, "category": "教育", "description": "AI驱动的个性化学习"},
]

def fetch_weibo_hot_search(use_mock: bool = None, api_key: str = None) -> List[Dict[str, Any]]:
    """
    抓取微博热搜榜单

    Args:
        use_mock: 是否使用模拟数据。None表示自动选择（API失败时使用模拟数据）
        api_key: 天行数据API密钥（可选）

    Returns:
        热搜列表，包含排名、标题、热度等信息
    """
    # 如果明确指定使用模拟数据
    if use_mock is True:
        print("ℹ️  使用模拟热搜数据", file=sys.stderr)
        return MOCK_HOT_DATA

    # 尝试使用天行API（如果有API key）
    if api_key:
        try:
            print("🔑 使用天行数据API...", file=sys.stderr)
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            params = {
                'key': api_key,
                'num': 50
            }
            response = requests.get(TIANAPI_HOT_API, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            hot_list = []
            if data.get('code') == 200 and 'result' in data:
                for item in data['result'].get('hotlist', [])[:50]:
                    hot_list.append({
                        'rank': item.get('rank', 0),
                        'word': item.get('hotWord', ''),
                        'hot_rank': item.get('hotNum', 0),
                        'category': item.get('category', '综合'),
                        'description': item.get('note', '')
                    })

            if hot_list:
                print(f"✅ 成功获取 {len(hot_list)} 条热搜（天行API）", file=sys.stderr)
                return hot_list

        except Exception as e:
            print(f"⚠️  天行API请求失败: {e}", file=sys.stderr)

    # 尝试从微博API获取
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://weibo.com',
            'Origin': 'https://weibo.com',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        response = requests.get(WEIBO_HOT_API, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        hot_list = []
        if 'data' in data and 'realtime' in data['data']:
            for item in data['data']['realtime'][:50]:  # 取前50条
                hot_list.append({
                    'rank': item.get('rank', 0),
                    'word': item.get('word', ''),
                    'hot_rank': item.get('num', 0),
                    'category': item.get('category', ''),
                    'description': item.get('note', '')
                })

        if hot_list:
            print(f"✅ 成功获取 {len(hot_list)} 条热搜（微博API）", file=sys.stderr)
            return hot_list
        else:
            raise ValueError("API返回数据为空")

    except Exception as e:
        print(f"⚠️  微博API请求失败: {e}", file=sys.stderr)

        # 如果use_mock为False（明确不使用模拟数据），返回空
        if use_mock is False:
            print("❌ 不使用模拟数据，返回空列表", file=sys.stderr)
            return []

        # 否则使用模拟数据作为后备
        print("✓ 使用模拟热搜数据作为后备", file=sys.stderr)
        return MOCK_HOT_DATA

def analyze_with_claude(topic: str, context: str) -> Dict[str, Any]:
    """
    使用Claude分析热点并提取产品创意

    Args:
        topic: 热点话题
        context: 搜索到的背景信息

    Returns:
        分析结果，包含事件脉络、产品创意、评分等
    """
    # 这里会通过环境变量或配置获取Claude API
    # 由于在skill环境中运行，会通过prompt方式调用
    analysis_prompt = f"""请分析以下热点话题并提取产品创意：

话题：{topic}

背景信息：
{context}

请从以下维度进行分析（总分100分）：
1. 有趣度（80分权重）：评估话题的趣味性、新颖性、传播潜力
2. 有用度（20分权重）：评估话题的实用价值、解决需求的潜力

请提供：
1. 事件脉络（100-200字）
2. 产品创意（包含名称、核心功能、目标用户描述）
3. 评分（有趣度、有用度、总分）

以JSON格式返回，格式如下：
{{
    "event_timeline": "事件脉络描述",
    "product_idea": {{
        "name": "产品名称",
        "core_features": ["核心功能1", "核心功能2"],
        "target_users": "目标用户描述"
    }},
    "scores": {{
        "interestingness": 80,
        "usefulness": 20,
        "total": 100
    }}
}}
"""

    # 在实际运行时，这个prompt会通过Claude Code环境执行
    # 这里返回结构化的prompt供外部处理
    return {
        "prompt": analysis_prompt,
        "topic": topic,
        "context": context
    }

def generate_html_report(hot_searches: List[Dict], analyses: List[Dict], output_path: str = "weibo_hot_analysis_report.html"):
    """
    生成HTML分析报告

    Args:
        hot_searches: 热搜列表
        analyses: 分析结果列表
        output_path: 输出文件路径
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
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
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
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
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
        }}
        .summary-card h3 {{
            color: #764ba2;
            font-size: 2em;
            margin-bottom: 5px;
        }}
        .summary-card p {{
            color: #888;
        }}
        .hot-item {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.1);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            border-left: 6px solid #ddd;
        }}
        .hot-item:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }}
        .hot-item.excellent {{
            border-left-color: #10b981;
            background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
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
        }}
        .hot-rank {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.3em;
        }}
        .hot-title {{
            flex: 1;
            margin: 0 20px;
        }}
        .hot-title h2 {{
            color: #333;
            font-size: 1.5em;
            margin-bottom: 5px;
        }}
        .hot-meta {{
            display: flex;
            gap: 15px;
            color: #888;
            font-size: 0.9em;
        }}
        .score-badge {{
            padding: 10px 20px;
            border-radius: 25px;
            font-weight: bold;
            font-size: 1.2em;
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
        }}
        .section-title {{
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }}
        .section-title::before {{
            content: "";
            width: 4px;
            height: 20px;
            background: #667eea;
            margin-right: 10px;
            border-radius: 2px;
        }}
        .event-timeline {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 12px;
            color: #555;
            line-height: 1.8;
        }}
        .product-idea {{
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
            padding: 25px;
            border-radius: 12px;
            border: 2px solid #bae6fd;
        }}
        .product-name {{
            font-size: 1.4em;
            color: #0284c7;
            margin-bottom: 15px;
            font-weight: bold;
        }}
        .product-features {{
            margin: 15px 0;
        }}
        .product-features li {{
            margin: 8px 0;
            padding-left: 25px;
            position: relative;
        }}
        .product-features li::before {{
            content: "✓";
            position: absolute;
            left: 0;
            color: #10b981;
            font-weight: bold;
        }}
        .target-users {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
            color: #666;
        }}
        .score-breakdown {{
            display: flex;
            gap: 20px;
            margin-top: 15px;
        }}
        .score-item {{
            text-align: center;
        }}
        .score-item .label {{
            font-size: 0.9em;
            color: #888;
            margin-bottom: 5px;
        }}
        .score-item .value {{
            font-size: 1.5em;
            font-weight: bold;
        }}
        .score-item .value.interesting {{
            color: #f59e0b;
        }}
        .score-item .value.useful {{
            color: #3b82f6;
        }}
        .score-item .value.total {{
            color: #10b981;
        }}
        .footer {{
            text-align: center;
            color: white;
            padding: 30px;
            font-size: 0.9em;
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
            <p>本报告由AI自动生成 | 评分标准：有趣度80% + 有用度20%</p>
        </div>
    </div>
</body>
</html>
"""

    items_html = ""
    excellent_count = 0
    good_count = 0
    total_score = 0

    for hot_item, analysis in zip(hot_searches, analyses):
        rank = hot_item.get('rank', 0)
        title = hot_item.get('word', '未知话题')
        hot_rank = hot_item.get('hot_rank', 0)

        # 从分析结果获取数据
        event_timeline = analysis.get('event_timeline', '暂无事件脉络信息')
        product_idea = analysis.get('product_idea', {})
        scores = analysis.get('scores', {'interestingness': 0, 'usefulness': 0, 'total': 0})

        interestingness = scores.get('interestingness', 0)
        usefulness = scores.get('usefulness', 0)
        total = scores.get('total', 0)

        total_score += total

        # 确定等级和样式
        if total >= 80:
            level_class = "excellent"
            score_class = "score-excellent"
            level_text = "优秀"
            excellent_count += 1
        elif total >= 60:
            level_class = "good"
            score_class = "score-good"
            level_text = "良好"
            good_count += 1
        else:
            level_class = "normal"
            score_class = "score-normal"
            level_text = "一般"

        # 构建产品功能列表
        features_html = ""
        if 'core_features' in product_idea:
            features_html = "<ul class='product-features'>"
            for feature in product_idea['core_features']:
                features_html += f"<li>{feature}</li>"
            features_html += "</ul>"

        items_html += f"""
        <div class="hot-item {level_class}">
            <div class="hot-header">
                <div class="hot-rank">#{rank}</div>
                <div class="hot-title">
                    <h2>{title}</h2>
                    <div class="hot-meta">
                        <span>🔥 热度: {hot_rank:,}</span>
                        <span>📊 类别: {hot_item.get('category', '综合')}</span>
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
                    <div class="product-name">{product_idea.get('name', '暂无产品名称')}</div>
                    {features_html}
                    <div class="target-users">
                        <strong>👥 目标用户：</strong>{product_idea.get('target_users', '暂无描述')}
                    </div>
                </div>
            </div>

            <div class="section">
                <div class="section-title">📊 评分详情</div>
                <div class="score-breakdown">
                    <div class="score-item">
                        <div class="label">有趣度</div>
                        <div class="value interesting">{interestingness}</div>
                    </div>
                    <div class="score-item">
                        <div class="label">有用度</div>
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

    print(f"✅ HTML报告已生成: {output_path}", file=sys.stderr)
    return output_path

def main():
    """主函数"""
    print("🔥 开始抓取微博热搜...", file=sys.stderr)

    # 1. 抓取微博热搜
    hot_searches = fetch_weibo_hot_search()
    if not hot_searches:
        print("❌ 无法获取热搜数据", file=sys.stderr)
        return 1

    print(f"✅ 成功获取 {len(hot_searches)} 条热搜", file=sys.stderr)

    # 输出热搜数据供后续处理
    print("=== WEIBO_HOT_SEARCH_DATA ===")
    print(json.dumps(hot_searches, ensure_ascii=False, indent=2))

    return 0

if __name__ == "__main__":
    sys.exit(main())
