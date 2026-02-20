#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器模块
负责将分析结果生成为HTML格式的报告
"""

import json
from datetime import datetime
from typing import List, Dict, Any
import os


def generate_html_report(hot_searches: List[Dict], analyses: List[Dict], output_path: str = None) -> str:
    """
    生成HTML分析报告
    
    Args:
        hot_searches: 热搜列表
        analyses: 分析结果列表
        output_path: 输出文件路径
    
    Returns:
        报告文件路径
    """
    print("📊 生成HTML分析报告")
    
    # 如果未指定输出路径，生成默认路径
    if not output_path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"weibo_hot_analysis_{timestamp}.html")
    
    # HTML模板
    html_template = '''<!DOCTYPE html>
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
'''    
    
    # 生成报告内容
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
        
        # 构建目标用户和独特价值
        target_users_html = ""
        if 'target_users' in product_idea:
            target_users_html = f"<div class='target-users'>"
            target_users_html += f"<strong>👥 目标用户：</strong>{product_idea['target_users']}"
            if 'unique_value' in product_idea:
                target_users_html += f"<br><strong>💎 独特价值：</strong>{product_idea['unique_value']}"
            target_users_html += "</div>"
        
        # 添加到HTML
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
                    {target_users_html}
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
    
    # 计算统计数据
    total_count = len(hot_searches)
    avg_score = total_score / total_count if total_count > 0 else 0
    
    # 填充模板
    html_content = html_template.format(
        report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_count=total_count,
        excellent_count=excellent_count,
        good_count=good_count,
        avg_score=avg_score,
        items_html=items_html
    )
    
    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ 报告生成完成: {output_path}")
    return output_path


def save_analysis_data(hot_searches: List[Dict], analyses: List[Dict]) -> str:
    """
    保存分析数据到JSON文件
    
    Args:
        hot_searches: 热搜列表
        analyses: 分析结果列表
    
    Returns:
        数据文件路径
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # 保存原始热搜数据
    raw_data_path = os.path.join(output_dir, f"hot_search_raw_{timestamp}.json")
    with open(raw_data_path, 'w', encoding='utf-8') as f:
        json.dump(hot_searches, f, ensure_ascii=False, indent=2)
    
    # 保存分析结果
    analysis_data_path = os.path.join(output_dir, f"analysis_results_{timestamp}.json")
    with open(analysis_data_path, 'w', encoding='utf-8') as f:
        json.dump(analyses, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 数据保存完成")
    return raw_data_path


def main():
    """
    主函数，用于测试
    """
    # 模拟数据
    mock_hot_data = [
        {"rank": 1, "word": "AI技术突破", "hot_rank": 3500000, "category": "科技"},
        {"rank": 2, "word": "新能源汽车销量创新高", "hot_rank": 2800000, "category": "财经"},
    ]
    
    mock_analyses = [
        {
            "event_timeline": "AI技术突破是当前热门话题，引起了广泛关注和讨论。相关事件持续发酵，成为社交媒体的焦点。",
            "scores": {"interestingness": 75, "usefulness": 18, "total": 93},
            "product_idea": {
                "name": "AI创新助手",
                "core_features": ["智能创意生成", "技术趋势分析", "行业应用推荐"],
                "target_users": "产品经理、创业者、技术开发者",
                "unique_value": "基于最新AI技术，快速生成创意方案"
            }
        },
        {
            "event_timeline": "新能源汽车销量创新高是当前热门话题，引起了广泛关注和讨论。相关事件持续发酵，成为社交媒体的焦点。",
            "scores": {"interestingness": 65, "usefulness": 16, "total": 81},
            "product_idea": {
                "name": "新能源汽车助手",
                "core_features": ["车型对比", "充电地图", "购车指南"],
                "target_users": "购车者、车主、汽车爱好者",
                "unique_value": "提供全方位的新能源汽车使用体验"
            }
        }
    ]
    
    # 生成报告
    report_path = generate_html_report(mock_hot_data, mock_analyses)
    print(f"生成报告: {report_path}")
    
    # 保存数据
    data_path = save_analysis_data(mock_hot_data, mock_analyses)
    print(f"保存数据: {data_path}")


if __name__ == "__main__":
    main()
