#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博热搜产品创意分析主脚本
作为GitHub Actions的执行入口，整合所有核心功能
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath('.'))

from src.analyzer import HotSearchAnalyzer

def main():
    """
    主函数
    """
    try:
        # 初始化分析器
        analyzer = HotSearchAnalyzer()
        
        # 运行分析
        result = analyzer.run_analysis()
        
        if result['success']:
            print("\n🎉 分析任务执行成功！")
            print(f"📄 报告文件: {result['report_path']}")
            print(f"💾 数据文件: {result['data_path']}")
            return 0
        else:
            print(f"\n❌ 分析任务执行失败: {result.get('error', '未知错误')}")
            return 1
            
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
