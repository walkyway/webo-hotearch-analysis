#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
用于从环境变量读取配置信息，支持默认值和参数验证
"""

import os
from typing import Optional, Dict, Any


def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    获取环境变量
    
    Args:
        key: 环境变量名称
        default: 默认值
    
    Returns:
        环境变量值或默认值
    """
    return os.environ.get(key, default)


def get_config() -> Dict[str, Any]:
    """
    获取配置信息
    
    Returns:
        配置字典
    """
    return {
        # API配置
        "anthropic_api_key": get_env_var("ANTHROPIC_API_KEY"),
        "deepseek_api_key": get_env_var("sk-c95aa90ff3484f07a27fc75c7826ed3b"),
        "tianapi_key": get_env_var("f126fdf54bc068a4554f7ff86f7c885f"),
        "proxy_url": get_env_var("PROXY_URL"),
        
        # 微博API配置
        "weibo_hot_api": "https://weibo.com/ajax/side/hotSearch",
        "tianapi_hot_api": "https://apis.tianapi.com/weibohot/index",
        
        # 分析配置
        "max_analyze": 10,  # 最大分析话题数
        "timeout": 10,  # API请求超时时间（秒）
        "retry_count": 3,  # API请求重试次数
    }


# 导出配置对象
CONFIG = get_config()
