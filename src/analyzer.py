#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心分析器模块
整合微博热搜抓取、AI分析和报告生成功能
"""

import json
import sys
import os
from datetime import datetime
from typing import List, Dict, Any
from src.weibo_api import fetch_weibo_hot_search
from src.claude_client import AIClient
from src.report_generator import generate_html_report, save_analysis_data
from utils.config import CONFIG


class HotSearchAnalyzer:
    """
    热搜分析器类
    """
    
    def __init__(self):
        """
        初始化分析器
        """
        self.claude_client = AIClient()
    
    def run_analysis(self, max_analyze: int = None) -> Dict[str, Any]:
        """
        运行完整分析流程
        
        Args:
            max_analyze: 最大分析话题数
        
        Returns:
            分析结果
        """
        print("🔥 开始微博热搜分析")
        
        # 设置最大分析话题数
        if max_analyze is None:
            max_analyze = CONFIG.get("max_analyze", 10)
        
        # 步骤1: 抓取微博热搜
        print("\n📡 抓取微博热搜榜单...")
        hot_searches = fetch_weibo_hot_search()
        
        if not hot_searches:
            print("❌ 无法获取热搜数据")
            return {"success": False, "error": "无法获取热搜数据"}
        
        print(f"✅ 成功获取 {len(hot_searches)} 条热搜")
        
        # 限制分析数量
        topics_to_analyze = hot_searches[:max_analyze]
        print(f"📋 将分析前 {len(topics_to_analyze)} 个热点话题")
        
        # 步骤2: 分析每个话题
        print("\n🤖 分析热点话题...")
        analyses = []
        
        for i, hot_item in enumerate(topics_to_analyze, 1):
            topic = hot_item.get('word', '')
            hot_rank = hot_item.get('hot_rank', 0)
            
            print(f"\n## 分析 {i}/{len(topics_to_analyze)}: {topic}")
            print(f"**热度:** {hot_rank:,}")
            
            # 搜索背景信息
            background = self.claude_client.search_topic_background(topic)
            
            # 使用AI分析话题
            analysis = self.claude_client.analyze_topic(topic, background, hot_rank)
            analyses.append(analysis)
        
        # 步骤3: 保存分析数据
        print("\n💾 保存分析数据...")
        data_path = save_analysis_data(topics_to_analyze, analyses)
        
        # 步骤4: 生成HTML报告
        print("\n📊 生成HTML分析报告...")
        report_path = generate_html_report(topics_to_analyze, analyses)
        
        # 步骤5: 生成统计信息
        print("\n📈 生成统计信息...")
        stats = self._generate_stats(analyses)
        
        print("\n" + "="*60)
        print("✅ 分析完成！")
        print(f"📋 分析话题数: {len(topics_to_analyze)}")
        print(f"🏆 优秀创意: {stats['excellent_count']}")
        print(f"👍 良好创意: {stats['good_count']}")
        print(f"📊 平均评分: {stats['avg_score']:.1f}")
        print(f"📄 报告文件: {report_path}")
        print(f"💾 数据文件: {data_path}")
        print("="*60)
        
        return {
            "success": True,
            "stats": stats,
            "report_path": report_path,
            "data_path": data_path,
            "hot_searches": topics_to_analyze,
            "analyses": analyses
        }
    
    def _generate_stats(self, analyses: List[Dict]) -> Dict[str, Any]:
        """
        生成统计信息
        
        Args:
            analyses: 分析结果列表
        
        Returns:
            统计信息
        """
        total_score = 0
        excellent_count = 0
        good_count = 0
        
        for analysis in analyses:
            score = analysis.get('scores', {}).get('total', 0)
            total_score += score
            
            if score >= 80:
                excellent_count += 1
            elif score >= 60:
                good_count += 1
        
        avg_score = total_score / len(analyses) if analyses else 0
        
        return {
            "total_count": len(analyses),
            "excellent_count": excellent_count,
            "good_count": good_count,
            "avg_score": avg_score
        }


def main():
    """
    主函数
    """
    try:
        analyzer = HotSearchAnalyzer()
        result = analyzer.run_analysis()
        
        if not result.get("success"):
            print(f"❌ 分析失败: {result.get('error')}")
            return 1
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠️  分析已中断")
        return 130
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
