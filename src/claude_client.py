#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DeepSeek API集成模块
负责使用DeepSeek进行话题背景搜索和AI分析，提取产品创意
"""

import json
from typing import Dict, Any, Optional
import sys
import requests
from utils.config import CONFIG

# DeepSeek API配置
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# 尝试获取API密钥
DEEPSEEK_API_KEY = CONFIG.get("deepseek_api_key") or CONFIG.get("ANTHROPIC_API_KEY")


class AIClient:
    """
    AI客户端类，用于与DeepSeek API交互
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化AI客户端
        
        Args:
            api_key: DeepSeek API密钥
        """
        self.api_key = api_key or DEEPSEEK_API_KEY
        
        if self.api_key:
            print("✅ DeepSeek客户端初始化成功")
        else:
            print("⚠️  未提供DeepSeek API密钥，将使用模拟响应")
    
    def search_topic_background(self, topic: str) -> str:
        """
        搜索话题背景信息
        
        Args:
            topic: 话题名称
        
        Returns:
            背景信息摘要
        """
        print(f"🔍 搜索话题背景: {topic}")
        
        # 模拟搜索结果（实际环境中可以集成真实的搜索API）
        # 这里使用预定义的搜索提示作为背景信息
        background_info = f"关于'{topic}'的背景信息：\n"
        background_info += f"1. 事件概述：{topic}是当前社交媒体上的热门话题\n"
        background_info += f"2. 相关背景：该话题涉及多个领域，引起广泛关注\n"
        background_info += f"3. 公众反应：网友对此话题展开热烈讨论\n"
        background_info += f"4. 影响意义：此话题对相关行业产生了一定影响"
        
        return background_info
    
    def analyze_topic(self, topic: str, background: str, hot_rank: int) -> Dict[str, Any]:
        """
        使用DeepSeek分析话题并提取产品创意
        
        Args:
            topic: 话题名称
            background: 背景信息
            hot_rank: 热度值
        
        Returns:
            分析结果
        """
        print(f"🤖 分析话题: {topic} (热度: {hot_rank:,})")
        
        # 构建分析提示
        analysis_prompt = f"你是一位资深产品经理和创新顾问。请基于以下热点话题进行分析：\n\n**话题：** {topic}\n**热度值：** {hot_rank:,}\n**背景信息：**\n{background}\n\n## 分析要求\n\n请从以下维度进行评分（总分100分）：\n1. **有趣度（80分权重）**：\n   - 趣味性：话题是否有趣、好玩、引人入胜\n   - 新颖性：是否有创新点、突破常规思维\n   - 传播潜力：是否容易在社交媒体传播\n   - 情感共鸣：是否能引发用户情感共鸣\n\n2. **有用度（20分权重）**：\n   - 实用价值：是否解决实际问题\n   - 市场需求：是否有明确的用户需求\n   - 商业潜力：是否具有变现可能\n\n## 输出要求\n\n请以JSON格式提供：\n\n{{\n    \"event_timeline\": \"事件脉络（150-250字，简明扼要地说明事件经过）\",\n    \"scores\": {{\n        \"interestingness\": 有趣度得分(0-80),\n        \"usefulness\": 有用度得分(0-20),\n        \"total\": 总分(0-100)\n    }},\n    \"product_idea\": {{\n        \"name\": \"产品名称（简洁有力，体现核心价值）\",\n        \"core_features\": [\n            \"核心功能1（具体描述功能作用）\",\n            \"核心功能2\",\n            \"核心功能3（至少3个功能）\"\n        ],\n        \"target_users\": \"目标用户描述（包括用户画像、使用场景、痛点）\",\n        \"unique_value\": \"独特价值主张（为什么这个产品能成功）\"\n    }}\n}}\n\n**重要：**\n- 产品创意要紧贴热点，有创意但也要可行\n- 如果话题不适合做产品，也要如实分析，给出合理的评分\n- JSON必须严格符合格式，不能有语法错误\n- 只返回JSON内容，不要包含其他任何文本\n"
        
        # 如果有API密钥，使用DeepSeek API
        if self.api_key:
            try:
                # 构建请求数据
                payload = {
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "user",
                            "content": analysis_prompt
                        }
                    ],
                    "max_tokens": 2000,
                    "temperature": 0.7
                }
                
                # 构建请求头
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                }
                
                # 发送请求
                response = requests.post(
                    DEEPSEEK_API_URL,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                
                # 检查响应状态
                response.raise_for_status()
                
                # 解析响应
                result = response.json()
                content = result['choices'][0]['message']['content']
                print("✅ AI分析完成")
                
                # 尝试解析JSON
                try:
                    analysis_result = json.loads(content)
                    return analysis_result
                except json.JSONDecodeError:
                    print("⚠️  解析AI响应失败，使用默认结果")
                    print(f"AI返回内容: {content[:200]}...")
                    return self._get_default_analysis(topic)
                    
            except Exception as e:
                print(f"❌ AI分析失败: {e}")
                import traceback
                traceback.print_exc()
                return self._get_default_analysis(topic)
        else:
            # 使用默认分析结果
            print("⚠️  使用默认分析结果")
            return self._get_default_analysis(topic)
    
    def _get_default_analysis(self, topic: str) -> Dict[str, Any]:
        """
        获取默认分析结果
        
        Args:
            topic: 话题名称
        
        Returns:
            默认分析结果
        """
        return {
            "event_timeline": f"{topic}是当前热门话题，引起了广泛关注和讨论。相关事件持续发酵，成为社交媒体的焦点。",
            "scores": {
                "interestingness": 65,
                "usefulness": 15,
                "total": 80
            },
            "product_idea": {
                "name": f"{topic}相关创意产品",
                "core_features": [
                    "实时追踪话题热度变化",
                    "智能分析话题情感倾向",
                    "自动生成相关创意方案"
                ],
                "target_users": "社交媒体运营人员、产品经理、内容创作者",
                "unique_value": "基于热点话题快速生成创意方案，帮助用户把握市场趋势"
            }
        }


def main():
    """
    主函数，用于测试
    """
    client = ClaudeClient()
    
    # 测试背景搜索
    topic = "AI技术突破"
    background = client.search_topic_background(topic)
    print("\n=== 背景信息 ===")
    print(background)
    
    # 测试话题分析
    analysis = client.analyze_topic(topic, background, 3500000)
    print("\n=== 分析结果 ===")
    print(json.dumps(analysis, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
