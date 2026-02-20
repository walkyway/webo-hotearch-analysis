#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博热搜产品创意分析 - 完整执行脚本
在Claude Code环境中运行，集成热搜抓取、AI分析和HTML报告生成
"""

import json
import sys
import os
from datetime import datetime
from typing import List, Dict, Any
import subprocess
import tempfile

# 添加bin目录到路径
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SCRIPT_DIR, 'bin'))

from analyze import fetch_weibo_hot_search, generate_html_report

# 输出目录
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def print_section(title: str):
    """打印分节标题"""
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"  {title}", file=sys.stderr)
    print(f"{'='*60}\n", file=sys.stderr)

def search_topic_background(topic: str) -> str:
    """
    搜索话题背景信息
    在Claude Code环境中，这会调用web search工具

    Args:
        topic: 话题名称

    Returns:
        搜索结果摘要
    """
    # 这里在实际运行时会通过Claude Code的web search功能
    # 返回提示信息供外部处理
    search_prompt = f"""请搜索话题"{topic}"的相关新闻和背景信息。

需要了解：
1. 事件的起因和经过
2. 相关的人物、公司或组织
3. 公众反应和讨论焦点
4. 事件的影响和意义

请提供300-500字的背景摘要。
"""
    return search_prompt

def analyze_topic_with_ai(topic: str, background: str, hot_rank: int) -> Dict[str, Any]:
    """
    使用AI分析话题并提取产品创意

    Args:
        topic: 话题名称
        background: 背景信息
        hot_rank: 热度值

    Returns:
        分析结果
    """
    analysis_prompt = f"""你是一位资深产品经理和创新顾问。请基于以下热点话题进行分析：

**话题：** {topic}
**热度值：** {hot_rank:,}
**背景信息：**
{background}

## 分析要求

请从以下维度进行评分（总分100分）：
1. **有趣度（80分权重）**：
   - 趣味性：话题是否有趣、好玩、引人入胜
   - 新颖性：是否有创新点、突破常规思维
   - 传播潜力：是否容易在社交媒体传播
   - 情感共鸣：是否能引发用户情感共鸣

2. **有用度（20分权重）**：
   - 实用价值：是否解决实际问题
   - 市场需求：是否有明确的用户需求
   - 商业潜力：是否具有变现可能

## 输出要求

请以JSON格式提供：

{{
    "event_timeline": "事件脉络（150-250字，简明扼要地说明事件经过）",
    "scores": {{
        "interestingness": 有趣度得分(0-80),
        "usefulness": 有用度得分(0-20),
        "total": 总分(0-100)
    }},
    "product_idea": {{
        "name": "产品名称（简洁有力，体现核心价值）",
        "core_features": [
            "核心功能1（具体描述功能作用）",
            "核心功能2",
            "核心功能3（至少3个功能）"
        ],
        "target_users": "目标用户描述（包括用户画像、使用场景、痛点）",
        "unique_value": "独特价值主张（为什么这个产品能成功）"
    }}
}}

**重要：**
- 产品创意要紧贴热点，有创意但也要可行
- 如果话题不适合做产品，也要如实分析，给出合理的评分
- JSON必须严格符合格式，不能有语法错误
"""

    # 在实际运行时，这个prompt会被发送给Claude进行分析
    # 这里返回prompt结构供外部使用
    return {
        "topic": topic,
        "prompt": analysis_prompt,
        "requires_ai": True
    }

def process_analysis_results(hot_searches: List[Dict], ai_responses: List[Dict]) -> str:
    """
    处理AI分析结果并生成HTML报告

    Args:
        hot_searches: 热搜列表
        ai_responses: AI分析响应列表

    Returns:
        HTML报告文件路径
    """
    print_section("生成HTML分析报告")

    # 合并热搜数据和分析结果
    analysis_results = []
    for i, hot_item in enumerate(hot_searches):
        if i < len(ai_responses):
            ai_response = ai_responses[i]

            # 解析AI响应（假设返回JSON）
            try:
                if isinstance(ai_response, str):
                    analysis = json.loads(ai_response)
                else:
                    analysis = ai_response

                analysis_results.append(analysis)
            except json.JSONDecodeError:
                # 如果解析失败，使用默认结构
                analysis_results.append({
                    "event_timeline": f"{hot_item['word']} - 暂无详细分析",
                    "scores": {
                        "interestingness": 50,
                        "usefulness": 10,
                        "total": 60
                    },
                    "product_idea": {
                        "name": "待分析",
                        "core_features": ["功能分析中"],
                        "target_users": "待确定"
                    }
                })

    # 生成HTML报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"weibo_hot_analysis_{timestamp}.html")

    generate_html_report(hot_searches, analysis_results, output_path)

    return output_path

def main():
    """主执行函数"""
    print_section("🔥 微博热搜产品创意分析")

    # 步骤1: 抓取微博热搜
    print("📡 正在抓取微博热搜榜单...", file=sys.stderr)
    hot_searches = fetch_weibo_hot_search()

    if not hot_searches:
        print("❌ 错误: 无法获取热搜数据，请检查网络连接", file=sys.stderr)
        return 1

    print(f"✅ 成功获取 {len(hot_searches)} 条热搜", file=sys.stderr)

    # 保存热搜数据
    hot_search_path = os.path.join(OUTPUT_DIR, 'hot_search_raw.json')
    with open(hot_search_path, 'w', encoding='utf-8') as f:
        json.dump(hot_searches, f, ensure_ascii=False, indent=2)
    print(f"💾 原始数据已保存: {hot_search_path}", file=sys.stderr)

    # 步骤2: 准备分析任务
    print_section("🔍 准备AI分析任务")

    # 限制分析数量（避免过多请求）
    MAX_ANALYZE = 10
    topics_to_analyze = hot_searches[:MAX_ANALYZE]

    print(f"📋 将分析前 {len(topics_to_analyze)} 个热点话题", file=sys.stderr)

    # 生成分析提示
    analysis_tasks = []
    for item in topics_to_analyze:
        topic = item.get('word', '')
        hot_rank = item.get('hot_rank', 0)

        print(f"\n🎯 话题: {topic} (热度: {hot_rank:,})", file=sys.stderr)

        # 生成搜索背景的提示
        search_prompt = search_topic_background(topic)
        analysis_tasks.append({
            'topic': topic,
            'hot_rank': hot_rank,
            'search_prompt': search_prompt
        })

    # 步骤3: 输出AI分析指令
    print_section("🤖 需要AI分析")

    print("\n请使用Web Search工具搜索以下话题的背景信息，然后使用AI进行产品创意分析：\n")

    for i, task in enumerate(analysis_tasks, 1):
        print(f"## 任务 {i}/{len(analysis_tasks)}: {task['topic']}")
        print(f"**热度:** {task['hot_rank']:,}")
        print(f"**搜索提示:** {task['search_prompt']}")
        print()

    # 输出结构化的分析请求
    analysis_requests = []
    for item in topics_to_analyze:
        topic = item.get('word', '')
        hot_rank = item.get('hot_rank', 0)

        # 生成分析prompt
        analysis = analyze_topic_with_ai(
            topic=topic,
            background="[需要先通过Web Search获取背景信息]",
            hot_rank=hot_rank
        )
        analysis_requests.append(analysis)

    # 保存分析请求到文件
    analysis_request_path = os.path.join(OUTPUT_DIR, 'analysis_requests.json')
    with open(analysis_request_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_requests, f, ensure_ascii=False, indent=2)

    print(f"\n📄 分析请求已保存: {analysis_request_path}", file=sys.stderr)
    print("\n" + "="*60, file=sys.stderr)
    print("⏭️  请按顺序完成以下步骤：", file=sys.stderr)
    print("  1. 使用Web Search工具搜索每个话题的背景信息", file=sys.stderr)
    print("  2. 使用上述分析prompt进行AI分析", file=sys.stderr)
    print("  3. 收集所有分析结果后，运行报告生成脚本", file=sys.stderr)
    print("="*60, file=sys.stderr)

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  分析已中断", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
