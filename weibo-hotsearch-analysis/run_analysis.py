#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整分析流程 - 使用天行API和AI分析生成产品创意报告
"""

import json
import os
import sys
from datetime import datetime

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SCRIPT_DIR, 'bin'))

from analyze import fetch_weibo_hot_search

# 输出目录
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# API配置
TIANAPI_KEY = 'f126fdf54bc068a4554f7ff86f7c885f'
MAX_ANALYZE = 10  # 分析前10个热搜

def main():
    print("="*70)
    print("  微博热搜产品创意分析 - 完整流程")
    print("="*70)
    print(f"\n开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 步骤1: 获取热搜数据
    print("🔥 步骤 1/4: 获取微博热搜榜单")
    print("-" * 70)

    hot_searches = fetch_weibo_hot_search(api_key=TIANAPI_KEY)

    if not hot_searches:
        print("❌ 无法获取热搜数据")
        return 1

    print(f"✅ 成功获取 {len(hot_searches)} 条热搜\n")

    # 保存原始数据
    hot_search_path = os.path.join(OUTPUT_DIR, 'hot_search_raw.json')
    with open(hot_search_path, 'w', encoding='utf-8') as f:
        json.dump(hot_searches, f, ensure_ascii=False, indent=2)
    print(f"💾 原始数据已保存: {hot_search_path}\n")

    # 步骤2: 生成分析任务
    print("📋 步骤 2/4: 生成分析任务")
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
    tasks_path = os.path.join(OUTPUT_DIR, 'analysis_tasks.json')
    with open(tasks_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_tasks, f, ensure_ascii=False, indent=2)
    print(f"\n💾 分析任务已保存: {tasks_path}\n")

    # 步骤3: 生成AI分析提示
    print("🤖 步骤 3/4: 生成AI分析提示")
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

    print(f"✅ 已生成 {len(analysis_prompts)} 个AI分析提示\n")

    # 保存分析提示
    prompts_path = os.path.join(OUTPUT_DIR, 'analysis_prompts.json')
    with open(prompts_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_prompts, f, ensure_ascii=False, indent=2)
    print(f"💾 分析提示已保存: {prompts_path}\n")

    # 步骤4: 输出执行指南
    print("📝 步骤 4/4: 下一步操作指南")
    print("-" * 70)
    print("""
请按照以下步骤完成分析：

1. 🔍 使用Web Search搜索每个话题的背景信息
   对于每个话题，搜索相关的新闻、事件和讨论

2. 🤖 使用AI进行产品创意分析
   对于每个话题，使用上述生成的prompt进行AI分析
   收集AI返回的JSON结果

3. 📊 生成最终HTML报告
   将所有分析结果保存到 output/analysis_results.json
   然后运行: python generate_report.py

分析话题列表：
""")

    for task in analysis_tasks:
        print(f"  {task['rank']}. {task['topic']}")

    print("\n" + "="*70)
    print(f"✅ 准备工作完成！时间: {datetime.now().strftime('%H:%M:%S')}")
    print("="*70)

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
