#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整分析流程 - 使用天行API和AI分析生成产品创意报告(支持数据库)
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SCRIPT_DIR, 'bin'))

from analyze import fetch_weibo_hot_search
from db_manager import DatabaseManager

# 输出目录
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# API配置
TIANAPI_KEY = 'f126fdf54bc068a4554f7ff86f7c885f'
MAX_ANALYZE = 10  # 分析前10个热搜

def main():
    print("="*70)
    print("  微博热搜产品创意分析 - 完整流程 (数据库版)")
    print("="*70)
    print(f"\n开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 获取今天的日期
    today = datetime.now().strftime('%Y-%m-%d')
    print(f"📅 分析日期: {today}\n")

    # 初始化数据库
    print("🗄️  初始化数据库...")
    db = DatabaseManager()
    print(f"✅ 数据库已就绪: {db.db_path}\n")

    # 步骤1: 获取热搜数据
    print("🔥 步骤 1/5: 获取微博热搜榜单")
    print("-" * 70)

    hot_searches = fetch_weibo_hot_search(api_key=TIANAPI_KEY)

    if not hot_searches:
        print("❌ 无法获取热搜数据")
        return 1

    print(f"✅ 成功获取 {len(hot_searches)} 条热搜\n")

    # 保存到数据库
    print("💾 保存热搜数据到数据库...")
    count = db.save_hot_searches(today, hot_searches)
    print(f"✅ 已保存 {count} 条热搜数据到数据库\n")

    # 同时保存为JSON(备份)
    hot_search_path = os.path.join(OUTPUT_DIR, f'hot_search_{today}.json')
    with open(hot_search_path, 'w', encoding='utf-8') as f:
        json.dump(hot_searches, f, ensure_ascii=False, indent=2)
    print(f"💾 原始数据已备份: {hot_search_path}\n")

    # 步骤2: 生成分析任务
    print("📋 步骤 2/5: 生成分析任务")
    print("-" * 70)

    topics_to_analyze = hot_searches[:MAX_ANALYZE]
    print(f"📊 将分析前 {len(topics_to_analyze)} 个热点话题\n")

    # 生成分析任务列表
    analysis_tasks = []
    for i, item in enumerate(topics_to_analyze, 1):
        topic = item.get('word', '')
        hot_rank = item.get('hot_rank', 0)
        category = item.get('category', '')

        print(f"{i}. {topic}")
        print(f"   热度: {hot_rank:,} | 类别: {category}")

        analysis_tasks.append({
            'rank': i,
            'topic': topic,
            'hot_rank': hot_rank,
            'category': category
        })

    # 保存分析任务
    tasks_path = os.path.join(OUTPUT_DIR, f'analysis_tasks_{today}.json')
    with open(tasks_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_tasks, f, ensure_ascii=False, indent=2)
    print(f"\n💾 分析任务已保存: {tasks_path}\n")

    # 步骤3: 生成AI分析提示
    print("🤖 步骤 3/5: 生成AI分析提示")
    print("-" * 70)

    analysis_prompts = []
    for task in analysis_tasks:
        prompt = f"""请为以下热点话题生成产品创意分析：

**话题**: {task['topic']}
**热度**: {task['hot_rank']:,}
**类别**: {task['category']}

请按以下JSON格式返回分析结果：

{{
    "event_timeline": "事件脉络（150-250字，描述事件的起因、经过和影响）",
    "product_idea": {{
        "name": "产品名称（简洁有力）",
        "core_features": [
            "核心功能1：具体描述",
            "核心功能2：具体描述",
            "核心功能3：具体描述"
        ],
        "target_users": "目标用户描述（年龄、职业、需求等）",
        "unique_value": "独特价值主张"
    }},
    "scores": {{
        "interestingness": 有趣度得分(0-80),
        "usefulness": 有用度得分(0-20),
        "total": 总分(0-100)
    }}
}}

评分标准：
- 有趣度(80%): 趣味性25分 + 新颖性25分 + 传播潜力15分 + 情感共鸣15分
- 有用度(20%): 实用价值8分 + 市场需求7分 + 商业潜力5分
"""
        analysis_prompts.append({
            'task': task,
            'prompt': prompt
        })

    # 保存分析提示
    prompts_path = os.path.join(OUTPUT_DIR, f'analysis_prompts_{today}.json')
    with open(prompts_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_prompts, f, ensure_ascii=False, indent=2)
    print(f"✅ 已生成 {len(analysis_prompts)} 个AI分析提示")
    print(f"💾 分析提示已保存: {prompts_path}\n")

    # 步骤4: 模拟AI分析结果(实际使用时需要调用真实的AI)
    print("🤖 步骤 4/5: AI分析")
    print("-" * 70)
    print("\n⚠️  注意: 当前使用示例分析数据")
    print("   实际使用时，请使用Web Search获取背景信息，然后调用AI进行分析\n")

    # 这里使用之前创建的示例数据
    sample_analyses = [
        {
            "topic": analysis_tasks[0]['topic'] if len(analysis_tasks) > 0 else "示例话题",
            "event_timeline": "这是示例事件脉络。实际使用时需要通过Web Search获取真实背景信息，然后由AI生成详细的事件脉络描述。",
            "product_idea": {
                "name": "示例产品名称",
                "core_features": [
                    "示例功能1：具体描述",
                    "示例功能2：具体描述",
                    "示例功能3：具体描述"
                ],
                "target_users": "示例目标用户描述",
                "unique_value": "示例独特价值主张"
            },
            "scores": {
                "interestingness": 65,
                "usefulness": 15,
                "total": 80
            }
        }
    ]

    print(f"✅ 已生成 {len(sample_analyses)} 个示例分析\n")

    # 保存到数据库
    print("💾 保存分析结果到数据库...")
    count = db.save_analyses(today, sample_analyses)
    print(f"✅ 已保存 {count} 条分析结果到数据库\n")

    # 保存为JSON
    analyses_path = os.path.join(OUTPUT_DIR, f'analyses_{today}.json')
    with open(analyses_path, 'w', encoding='utf-8') as f:
        json.dump(sample_analyses, f, ensure_ascii=False, indent=2)
    print(f"💾 分析结果已备份: {analyses_path}\n")

    # 步骤5: 查询统计
    print("📊 步骤 5/5: 数据库统计")
    print("-" * 70)

    stats = db.get_statistics(today)
    print(f"\n📅 今日 ({today}) 统计:")
    print(f"  总分析数: {stats['total_count']}")
    print(f"  优秀创意: {stats['excellent_count']} (≥80分)")
    print(f"  良好创意: {stats['good_count']} (60-79分)")
    print(f"  平均分: {stats['avg_score']}")
    print(f"  最高分: {stats['max_score']}")

    # 显示总体统计
    all_stats = db.get_statistics()
    print(f"\n📊 总体统计:")
    print(f"  总分析数: {all_stats['total_count']}")
    print(f"  优秀创意: {all_stats['excellent_count']}")
    print(f"  良好创意: {all_stats['good_count']}")
    print(f"  平均分: {all_stats['avg_score']}")

    # 显示所有日期
    dates = db.get_all_dates()
    print(f"\n📅 已有数据的日期: {len(dates)} 个")
    for date in dates[:10]:  # 只显示最近10个
        date_stats = db.get_statistics(date)
        print(f"  - {date}: {date_stats['total_count']} 条, "
              f"平均 {date_stats['avg_score']}分")
    if len(dates) > 10:
        print(f"  ... 还有 {len(dates) - 10} 个日期")

    print("\n" + "="*70)
    print("✅ 分析完成!")
    print("="*70)
    print("\n🔍 后续操作:")
    print(f"  1. 查询今日数据: python search.py --date {today}")
    print(f"  2. 查询所有日期: python search.py --list-dates")
    print(f"  3. 按关键字搜索: python search.py --keyword <关键字>")
    print(f"  4. 查看高分创意: python search.py --top 10")
    print(f"  5. 交互式查询: python search.py --interactive")
    print(f"  6. 生成HTML报告: python generate_report_from_db.py --date {today}")
    print()

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  分析已中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
