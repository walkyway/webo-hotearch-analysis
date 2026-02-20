#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试分析器功能
验证核心模块是否正常工作
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath('.'))

def test_weibo_api():
    """
    测试微博API调用
    """
    print("=== 测试微博API调用 ===")
    try:
        from src.weibo_api import fetch_weibo_hot_search
        hot_searches = fetch_weibo_hot_search(use_mock=True)  # 使用模拟数据
        print(f"✅ 成功获取 {len(hot_searches)} 条热搜")
        for i, item in enumerate(hot_searches[:5], 1):
            print(f"{i}. {item['word']} - 热度: {item['hot_rank']:,}")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_claude_client():
    """
    测试Claude客户端
    """
    print("\n=== 测试Claude客户端 ===")
    try:
        from src.claude_client import AIClient
        client = AIClient()
        
        # 测试背景搜索
        topic = "AI技术突破"
        background = client.search_topic_background(topic)
        print(f"✅ 成功搜索背景信息: {topic}")
        print(f"背景信息预览: {background[:100]}...")
        
        # 测试话题分析
        analysis = client.analyze_topic(topic, background, 3500000)
        print(f"✅ 成功分析话题: {topic}")
        print(f"分析结果类型: {type(analysis)}")
        print(f"总分: {analysis['scores']['total']}")
        print(f"产品创意: {analysis['product_idea']['name']}")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_report_generator():
    """
    测试报告生成器
    """
    print("\n=== 测试报告生成器 ===")
    try:
        from src.report_generator import generate_html_report, save_analysis_data
        
        # 模拟数据
        mock_hot_data = [
            {"rank": 1, "word": "AI技术突破", "hot_rank": 3500000, "category": "科技"},
            {"rank": 2, "word": "新能源汽车销量创新高", "hot_rank": 2800000, "category": "财经"},
        ]
        
        mock_analyses = [
            {
                "event_timeline": "AI技术突破是当前热门话题，引起了广泛关注和讨论。",
                "scores": {"interestingness": 75, "usefulness": 18, "total": 93},
                "product_idea": {
                    "name": "AI创新助手",
                    "core_features": ["智能创意生成", "技术趋势分析", "行业应用推荐"],
                    "target_users": "产品经理、创业者、技术开发者",
                    "unique_value": "基于最新AI技术，快速生成创意方案"
                }
            },
            {
                "event_timeline": "新能源汽车销量创新高是当前热门话题，引起了广泛关注和讨论。",
                "scores": {"interestingness": 65, "usefulness": 16, "total": 81},
                "product_idea": {
                    "name": "新能源汽车助手",
                    "core_features": ["车型对比", "充电地图", "购车指南"],
                    "target_users": "购车者、车主、汽车爱好者",
                    "unique_value": "提供全方位的新能源汽车使用体验"
                }
            }
        ]
        
        # 测试数据保存
        data_path = save_analysis_data(mock_hot_data, mock_analyses)
        print(f"✅ 成功保存分析数据: {data_path}")
        
        # 测试报告生成
        report_path = generate_html_report(mock_hot_data, mock_analyses)
        print(f"✅ 成功生成分析报告: {report_path}")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_analyzer():
    """
    测试核心分析器
    """
    print("\n=== 测试核心分析器 ===")
    try:
        from src.analyzer import HotSearchAnalyzer
        analyzer = HotSearchAnalyzer()
        
        # 测试完整分析流程（使用模拟数据）
        result = analyzer.run_analysis(max_analyze=2)
        print(f"✅ 分析完成，结果: {result['success']}")
        if result['success']:
            print(f"统计信息: {result['stats']}")
            print(f"报告路径: {result['report_path']}")
        return result['success']
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """
    主测试函数
    """
    print("🔥 开始测试分析器功能")
    
    tests = [
        test_weibo_api,
        test_claude_client,
        test_report_generator,
        test_analyzer
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n=== 测试结果 ===")
    print(f"通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有测试通过！")
        return 0
    else:
        print("❌ 部分测试失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
