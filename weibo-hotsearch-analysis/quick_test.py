#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# 添加当前目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

# 初始化数据库
db = DatabaseManager()
print(f"数据库位置: {db.db_path}")

# 准备数据
today = datetime.now().strftime('%Y-%m-%d')
yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

# 今天的数据
hot_searches_today = [
    {"rank": 1, "word": "贝加尔湖中国游客溺水事件", "hot_rank": 1106593, "category": "社会", "description": "7名中国游客溺亡"},
    {"rank": 2, "word": "谷爱凌赌上职业生涯的一跳", "hot_rank": 798951, "category": "体育", "description": "冬奥会银牌"},
    {"rank": 3, "word": "妈祖 掷圣杯", "hot_rank": 542068, "category": "社会", "description": "民俗文化争议"},
]

analyses_today = [
    {
        "topic": "贝加尔湖中国游客溺水事件",
        "event_timeline": "2026年2月20日,一辆载有8名中国游客的汽车在俄罗斯贝加尔湖奥利洪岛附近因冰面破裂沉入湖中。事故造成7名中国游客溺亡,仅1人逃生。",
        "product_idea": {
            "name": "冰锋·智能安全预警系统",
            "core_features": [
                "实时冰层厚度监测:通过物联网传感器阵列,实时监测冰面厚度和温度变化",
                "AI风险评估引擎:结合天气、温度、历史数据,智能预测冰面安全性",
                "多语言预警推送:支持中俄英等多语言,实时向游客推送安全预警"
            ],
            "target_users": "25-45岁的出境游爱好者(尤其是极地、冰雪旅游)、旅行社安全部门",
            "unique_value": "填补跨境旅游安全监控的空白,将'事后救援'转变为'事前预防'"
        },
        "scores": {"interestingness": 65, "usefulness": 18, "total": 83}
    },
    {
        "topic": "谷爱凌赌上职业生涯的一跳",
        "event_timeline": "在2026年米兰冬奥会自由式滑雪女子大跳台决赛中,谷爱凌时隔四年重返该项目赛场。这是她职业生涯第5枚冬奥奖牌。",
        "product_idea": {
            "name": "勇跃·心理突破训练平台",
            "core_features": [
                "VR模拟高压场景:利用VR技术复刻奥运赛场等高压环境,帮助运动员提前适应",
                "生物反馈压力管理:通过心率、脑电等生理指标监测,实时调节运动员心理状态"
            ],
            "target_users": "竞技运动员、极限运动爱好者、高压职业人群",
            "unique_value": "将顶级运动员的心理训练方法平民化,通过科技手段让普通人也能学会在关键时刻'敢上场'"
        },
        "scores": {"interestingness": 72, "usefulness": 17, "total": 89}
    },
    {
        "topic": "妈祖 掷圣杯",
        "event_timeline": "2026年大年初二,广东湛江拾石村妈祖游神仪式引发争议。原定通过掷圣杯选定的红衣女孩乩童被临时替换为某富豪的孩子。",
        "product_idea": {
            "name": "信承·民俗数字化保护平台",
            "core_features": [
                "区块链存证系统:将民俗仪式的选人流程、掷杯结果上链存证,确保公开透明不可篡改",
                "传统规则智能合约:将民俗规矩编码为智能合约,自动执行,人为无法干预"
            ],
            "target_users": "民俗文化保护组织、宗族理事会、文旅部门",
            "unique_value": "用区块链和DAO技术保护传统民俗免受资本侵蚀"
        },
        "scores": {"interestingness": 70, "usefulness": 16, "total": 86}
    }
]

# 昨天的数据
hot_searches_yesterday = [
    {"rank": 1, "word": "AI技术突破", "hot_rank": 3500000, "category": "科技", "description": "人工智能新进展"},
    {"rank": 2, "word": "新能源汽车销量", "hot_rank": 2800000, "category": "财经", "description": "销量创新高"},
]

analyses_yesterday = [
    {
        "topic": "AI技术突破",
        "event_timeline": "人工智能领域迎来重大技术突破,新的算法模型在多个基准测试中刷新纪录。",
        "product_idea": {
            "name": "智医·AI诊断助手",
            "core_features": [
                "智能影像识别:快速分析医学影像,辅助医生诊断",
                "病历自动分析:提取关键信息,生成诊断建议"
            ],
            "target_users": "医院放射科、基层医疗机构",
            "unique_value": "降低误诊率,提高诊断效率"
        },
        "scores": {"interestingness": 68, "usefulness": 19, "total": 87}
    },
    {
        "topic": "新能源汽车销量",
        "event_timeline": "本月新能源汽车销量数据公布,同比增长超过50%,创下历史新高。",
        "product_idea": {
            "name": "电行·充电桩智能运营平台",
            "core_features": [
                "智能选址算法:基于大数据分析推荐最佳充电桩选址",
                "动态定价系统:根据供需实时调整充电价格"
            ],
            "target_users": "充电桩运营商、商场、物业",
            "unique_value": "提高充电桩利用率,降低运营成本"
        },
        "scores": {"interestingness": 55, "usefulness": 18, "total": 73}
    }
]

# 导入数据
print("\n导入今天的数据...")
count1 = db.save_hot_searches(today, hot_searches_today)
count2 = db.save_analyses(today, analyses_today)
print(f"热搜: {count1}条, 分析: {count2}条")

print("\n导入昨天的数据...")
count3 = db.save_hot_searches(yesterday, hot_searches_yesterday)
count4 = db.save_analyses(yesterday, analyses_yesterday)
print(f"热搜: {count3}条, 分析: {count4}条")

# 统计
print("\n数据库统计:")
all_dates = db.get_all_dates()
print(f"数据日期: {all_dates}")

all_stats = db.get_statistics()
print(f"总分析数: {all_stats['total_count']}")
print(f"平均分: {all_stats['avg_score']}")

print("\n完成!")
