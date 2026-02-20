#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从数据库生成HTML报告
"""

import sys
import os
import argparse
from datetime import datetime
from pathlib import Path

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

# 输出目录
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_html_report(results, output_path, date=None):
    """
    生成HTML分析报告

    Args:
        results: 分析结果列表
        output_path: 输出文件路径
        date: 报告日期(可选)
    """
    if not results:
        print("❌ 没有数据可生成报告", file=sys.stderr)
        return None

    html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微博热搜产品创意分析报告{date_suffix}</title>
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
            <h1>🔥 微博热搜产品创意分析报告{date_suffix}</h1>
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
            <p>数据来源：SQLite数据库 | 评分标准：有趣度80% + 有用度20%</p>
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

    for i, result in enumerate(results):
        topic = result.get('topic', result.get('word', '未知话题'))
        hot_rank = result.get('hot_rank', 0)
        category = result.get('category', '综合')

        event_timeline = result.get('event_timeline', '暂无事件脉络信息')
        product_name = result.get('product_name', '待分析')
        core_features = result.get('core_features', [])
        target_users = result.get('target_users', '暂无描述')
        unique_value = result.get('unique_value', '该产品紧扣热点话题，具有创新性和市场潜力。')

        interestingness = result.get('interestingness', 50)
        usefulness = result.get('usefulness', 10)
        total = result.get('total_score', 60)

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
        features_html = ""
        if core_features:
            features_html = "<div class='product-features'><ul>"
            for feature in core_features:
                features_html += f"<li>{feature}</li>"
            features_html += "</ul></div>"

        items_html += f"""
        <div class="hot-item {level_class}">
            <div class="hot-header">
                <div class="hot-rank">#{i + 1}</div>
                <div class="hot-title">
                    <h2>{topic}</h2>
                    <div class="hot-meta">
                        <span>🔥 热度: {hot_rank:,}</span>
                        <span>📊 类别: {category}</span>
                        <span>📅 日期: {result.get('crawl_date', '')}</span>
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
                    <div class="product-name">{product_name}</div>
                    {features_html}
                    <div class="target-users">
                        <strong>👥 目标用户：</strong>{target_users}
                    </div>
                    <div class="unique-value">
                        <strong>💎 独特价值：</strong>{unique_value}
                    </div>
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

    avg_score = total_score / len(results) if results else 0

    date_suffix = f" - {date}" if date else ""
    html_content = html_template.format(
        date_suffix=date_suffix,
        report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_count=len(results),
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
    parser = argparse.ArgumentParser(description='从数据库生成HTML报告')
    parser.add_argument('--date', '-d', help='指定日期 (YYYY-MM-DD)')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--keyword', '-k', help='按关键字搜索并生成报告')
    parser.add_argument('--min-score', type=int, help='最低分')
    parser.add_argument('--max-score', type=int, help='最高分')
    parser.add_argument('--top', '-t', type=int, help='生成TOP N高分报告')
    parser.add_argument('--db', help='指定数据库路径')

    args = parser.parse_args()

    # 初始化数据库
    print("🗄️  连接数据库...", file=sys.stderr)
    db = DatabaseManager(args.db)
    print(f"✅ 数据库已连接: {db.db_path}\n", file=sys.stderr)

    results = []
    title_suffix = ""

    # 根据参数获取数据
    if args.date:
        print(f"📅 查询日期: {args.date}", file=sys.stderr)
        results = db.search_by_date(args.date)
        title_suffix = f" - {args.date}"
    elif args.keyword:
        print(f"🔍 关键字: {args.keyword}", file=sys.stderr)
        results = db.search_by_keyword(args.keyword)
        title_suffix = f" - 关键字: {args.keyword}"
    elif args.min_score is not None and args.max_score is not None:
        print(f"📊 分数范围: {args.min_score} - {args.max_score}", file=sys.stderr)
        results = db.search_by_score_range(args.min_score, args.max_score)
        title_suffix = f" - {args.min_score}-{args.max_score}分"
    elif args.top:
        print(f"🏆 TOP {args.top} 高分创意", file=sys.stderr)
        results = db.search_by_score_range(80, 100, args.top)
        title_suffix = f" - TOP {args.top}"
    else:
        # 默认获取所有数据，按日期排序
        print("📊 获取所有数据...", file=sys.stderr)
        results = db.get_recent_analyses(100)
        title_suffix = " - 全部"

    if not results:
        print("\n❌ 没有找到数据", file=sys.stderr)
        return 1

    print(f"✅ 找到 {len(results)} 条分析结果\n", file=sys.stderr)

    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if args.date:
            output_path = os.path.join(OUTPUT_DIR, f'report_{args.date}.html')
        elif args.keyword:
            output_path = os.path.join(OUTPUT_DIR, f'report_keyword_{timestamp}.html')
        elif args.top:
            output_path = os.path.join(OUTPUT_DIR, f'report_top{args.top}_{timestamp}.html')
        else:
            output_path = os.path.join(OUTPUT_DIR, f'report_all_{timestamp}.html')

    # 生成HTML报告
    print(f"🎨 生成HTML报告...", file=sys.stderr)
    generate_html_report(results, output_path, args.date)

    print(f"\n✅ 报告生成成功!", file=sys.stderr)
    print(f"📁 文件路径: {output_path}", file=sys.stderr)
    print(f"🌐 请在浏览器中打开查看", file=sys.stderr)

    # 保存报告记录到数据库
    if args.date:
        stats = db.get_statistics(args.date)
        db.save_report(args.date, output_path, stats)
        print(f"💾 报告记录已保存到数据库", file=sys.stderr)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  操作已中断", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
