#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博API调用模块
负责抓取微博热搜数据，支持直接调用微博API和备用的天行数据API
"""

import json
import requests
from typing import List, Dict, Any, Optional
import time
from utils.config import CONFIG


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


def fetch_with_retry(url: str, headers: dict = None, params: dict = None, max_retries: int = 3) -> Optional[requests.Response]:
    """
    带重试机制的HTTP请求
    
    Args:
        url: 请求URL
        headers: 请求头
        params: 请求参数
        max_retries: 最大重试次数
    
    Returns:
        请求响应对象
    """
    for attempt in range(max_retries):
        try:
            # 配置代理（如果有）
            proxies = None
            if CONFIG.get("proxy_url"):
                proxies = {
                    "http": CONFIG["proxy_url"],
                    "https": CONFIG["proxy_url"]
                }
            
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=CONFIG.get("timeout", 10),
                proxies=proxies
            )
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 指数退避
            else:
                return None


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
        print("ℹ️  使用模拟热搜数据")
        return MOCK_HOT_DATA

    # 尝试使用天行API（如果有API key）
    if api_key or CONFIG.get("tianapi_key"):
        try:
            print("🔑 使用天行数据API...")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            params = {
                'key': api_key or CONFIG.get("tianapi_key"),
                'num': 50
            }
            response = fetch_with_retry(CONFIG["tianapi_hot_api"], headers=headers, params=params)
            
            if response:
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
                    print(f"✅ 成功获取 {len(hot_list)} 条热搜（天行API）")
                    return hot_list

        except Exception as e:
            print(f"⚠️  天行API请求失败: {e}")

    # 尝试从微博API获取
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://weibo.com',
            'Origin': 'https://weibo.com',
        }
        response = fetch_with_retry(CONFIG["weibo_hot_api"], headers=headers)
        
        if response:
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
                print(f"✅ 成功获取 {len(hot_list)} 条热搜（微博API）")
                return hot_list
            else:
                raise ValueError("API返回数据为空")

    except Exception as e:
        print(f"⚠️  微博API请求失败: {e}")

        # 如果use_mock为False（明确不使用模拟数据），返回空
        if use_mock is False:
            print("❌ 不使用模拟数据，返回空列表")
            return []

        # 否则使用模拟数据作为后备
        print("✓ 使用模拟热搜数据作为后备")
        return MOCK_HOT_DATA


def main():
    """
    主函数，用于测试
    """
    print("🔥 开始抓取微博热搜...")
    hot_searches = fetch_weibo_hot_search()
    if not hot_searches:
        print("❌ 无法获取热搜数据")
        return 1
    
    print(f"✅ 成功获取 {len(hot_searches)} 条热搜")
    print("=== 热搜数据 ===")
    for item in hot_searches[:10]:  # 显示前10条
        print(f"#{item['rank']} {item['word']} - 热度: {item['hot_rank']:,}")
    
    return 0


if __name__ == "__main__":
    main()
