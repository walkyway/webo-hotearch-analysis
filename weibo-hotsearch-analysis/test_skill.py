#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 验证skill功能
"""

import sys
import os
import json
from datetime import datetime

# 设置Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加当前目录到路径
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, os.path.join(SCRIPT_DIR, 'bin'))

def test_imports():
    """测试导入"""
    print("📦 测试模块导入...", end=" ")
    try:
        from analyze import fetch_weibo_hot_search, generate_html_report
        print("✅")
        return True
    except Exception as e:
        print(f"❌ {e}")
        return False

def test_fetch_hot_search():
    """测试热搜抓取"""
    print("\n🔥 测试热搜抓取...", end=" ")
    try:
        from analyze import fetch_weibo_hot_search
        results = fetch_weibo_hot_search()
        if results:
            print(f"✅ (获取到 {len(results)} 条热搜)")
            return True, results
        else:
            print("❌ (未获取到数据)")
            return False, []
    except Exception as e:
        print(f"❌ {e}")
        return False, []

def test_html_generation(hot_searches):
    """测试HTML生成"""
    print("\n📊 测试HTML生成...", end=" ")
    try:
        from analyze import generate_html_report

        # 创建模拟分析数据
        mock_analyses = []
        for item in hot_searches[:3]:  # 只测试前3条
            mock_analyses.append({
                "event_timeline": f"这是关于'{item.get('word', '')}'的事件脉络。该话题正在引发广泛讨论，涉及多个方面的内容和观点。",
                "scores": {
                    "interestingness": 65,
                    "usefulness": 15,
                    "total": 80
                },
                "product_idea": {
                    "name": f"{item.get('word', '')}助手",
                    "core_features": [
                        "实时追踪话题动态",
                        "智能内容聚合分析",
                        "个性化推荐系统"
                    ],
                    "target_users": "关注该话题的年轻用户群体，年龄18-35岁，活跃于社交媒体",
                    "unique_value": "紧扣热点，提供有价值的信息聚合和分析服务"
                }
            })

        # 生成测试报告
        output_dir = os.path.join(SCRIPT_DIR, 'output')
        os.makedirs(output_dir, exist_ok=True)
        test_output = os.path.join(output_dir, 'test_report.html')

        generate_html_report(hot_searches[:3], mock_analyses, test_output)
        print("✅")
        print(f"   📁 测试报告: {test_output}")
        return True
    except Exception as e:
        print(f"❌ {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("="*60)
    print("  微博热搜分析 Skill - 功能测试")
    print("="*60)
    print(f"\n测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    results = []

    # 测试1: 模块导入
    results.append(("模块导入", test_imports()))

    # 测试2: 热搜抓取
    success, hot_searches = test_fetch_hot_search()
    results.append(("热搜抓取", success))

    # 测试3: HTML生成（如果热搜抓取成功）
    if success and hot_searches:
        results.append(("HTML生成", test_html_generation(hot_searches)))
    else:
        print("\n⏭️  跳过HTML测试（热搜抓取失败）")
        results.append(("HTML生成", False))

    # 输出测试结果
    print("\n" + "="*60)
    print("  测试结果汇总")
    print("="*60)

    passed = 0
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:15} {status}")
        if result:
            passed += 1

    print(f"\n通过: {passed}/{len(results)}")

    if passed == len(results):
        print("\n🎉 所有测试通过！Skill可以正常使用。")
        return 0
    else:
        print("\n⚠️  部分测试失败，请检查错误信息。")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  测试已中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
