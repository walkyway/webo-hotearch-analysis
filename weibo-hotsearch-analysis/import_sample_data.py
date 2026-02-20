#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导入示例数据到数据库
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def create_sample_data():
    """创建示例数据"""
    today = datetime.now().strftime('%Y-%m-%d')
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

    # 示例热搜数据
    hot_searches_today = [
        {"rank": 1, "word": "贝加尔湖中国游客溺水事件", "hot_rank": 1106593, "category": "社会", "description": "7名中国游客溺亡"},
        {"rank": 2, "word": "谷爱凌赌上职业生涯的一跳", "hot_rank": 798951, "category": "体育", "description": "冬奥会银牌"},
        {"rank": 3, "word": "妈祖 掷圣杯", "hot_rank": 542068, "category": "社会", "description": "民俗文化争议"},
    ]

    hot_searches_yesterday = [
        {"rank": 1, "word": "AI技术突破", "hot_rank": 3500000, "category": "科技", "description": "人工智能新进展"},
        {"rank": 2, "word": "新能源汽车销量", "hot_rank": 2800000, "category": "财经", "description": "销量创新高"},
        {"rank": 3, "word": "春节旅游攻略", "hot_rank": 2100000, "category": "生活", "description": "旅游热门"},
        {"rank": 4, "word": "职场技能提升", "hot_rank": 1800000, "category": "教育", "description": "技能培训"},
    ]

    # 示例分析数据 - 今天
    analyses_today = [
        {
            "topic": "贝加尔湖中国游客溺水事件",
            "event_timeline": "2026年2月20日,一辆载有8名中国游客的汽车在俄罗斯贝加尔湖奥利洪岛附近因冰面破裂沉入湖中。事故造成7名中国游客溺亡,仅1人逃生。这是近期第二起涉及中国游客的海外安全事故,引发社会广泛关注。该事件暴露了冬季跨境旅游的安全隐患,尤其是冰面活动的风险管控问题。",
            "product_idea": {
                "name": "冰锋·智能安全预警系统",
                "core_features": [
                    "实时冰层厚度监测:通过物联网传感器阵列,实时监测冰面厚度和温度变化",
                    "AI风险评估引擎:结合天气、温度、历史数据,智能预测冰面安全性",
                    "多语言预警推送:支持中俄英等多语言,实时向游客推送安全预警和撤离指引",
                    "一键紧急求救:集成GPS定位和卫星通信,确保偏远地区也能快速求救",
                    "本地安全指南库:提供各国目的地安全须知和应急联系方式"
                ],
                "target_users": "25-45岁的出境游爱好者(尤其是极地、冰雪旅游)、旅行社安全部门、海外自驾游群体、景区安全管理方",
                "unique_value": "填补跨境旅游安全监控的空白,将'事后救援'转变为'事前预防',通过技术手段保障游客生命安全,尤其针对高风险的冰雪旅游场景。"
            },
            "scores": {
                "interestingness": 65,
                "usefulness": 18,
                "total": 83
            }
        },
        {
            "topic": "谷爱凌赌上职业生涯的一跳",
            "event_timeline": "在2026年米兰冬奥会自由式滑雪女子大跳台决赛中,谷爱凌时隔四年重返该项目赛场。赛前训练时头盔摔碎,曾担心脑震荡。资格赛摔倒后顶住压力晋级,决赛中敢于挑战全新动作组合,最终以179.00分摘得银牌。这是她职业生涯第5枚冬奥奖牌,成为自由式滑雪项目奥运史上奖牌最多的运动员。她'敢上场'的勇气和突破自我的精神感染了无数观众。",
            "product_idea": {
                "name": "勇跃·心理突破训练平台",
                "core_features": [
                    "VR模拟高压场景:利用VR技术复刻奥运赛场等高压环境,帮助运动员提前适应",
                    "生物反馈压力管理:通过心率、脑电等生理指标监测,实时调节运动员心理状态",
                    "冠军心态AI教练:基于顶尖运动员的心理模型,提供个性化心理训练方案",
                    "压力阈值可视化:量化展示运动员的压力承受能力,追踪成长轨迹",
                    "社群突破挑战:组建互勉社群,分享突破经历,建立支持网络"
                ],
                "target_users": "竞技运动员、极限运动爱好者、高压职业人群(如演讲者、交易员)、青少年体育培训机构",
                "unique_value": "将顶级运动员的心理训练方法平民化,通过科技手段让普通人也能学会在关键时刻'敢上场',不仅服务于体育领域,还可延伸至职场、教育等场景。"
            },
            "scores": {
                "interestingness": 72,
                "usefulness": 17,
                "total": 89
            }
        },
        {
            "topic": "妈祖 掷圣杯",
            "event_timeline": "2026年大年初二,广东湛江拾石村妈祖游神仪式引发争议。原定通过掷圣杯选定的红衣女孩乩童被临时替换为某富豪的孩子。新乩童连续掷杯8-9次均未获得妈祖'认可'(笑杯),现场神轿抬不动,仪式无法进行。主办方最终被迫请回原女孩救场。事件引发全网热议,涉及传统民俗、资本介入和信仰敬畏等话题,成为民俗文化保护与商业化冲突的典型案例。",
            "product_idea": {
                "name": "信承·民俗数字化保护平台",
                "core_features": [
                    "区块链存证系统:将民俗仪式的选人流程、掷杯结果上链存证,确保公开透明不可篡改",
                    "传统规则智能合约:将民俗规矩编码为智能合约,自动执行,人为无法干预",
                    "仪式全程直播存档:多机位直播并永久存档,让信众实时监督",
                    "民俗文化数字博物馆:记录各地民俗的历史渊源、仪式流程,传承文化记忆",
                    "合规捐赠管理平台:为民俗活动提供正规的捐款渠道,避免利益输送",
                    "社区共治DAO:建立信众自治组织,重大决策由社区投票决定"
                ],
                "target_users": "民俗文化保护组织、宗族理事会、文旅部门、民俗活动主办方、海外华侨社团",
                "unique_value": "用区块链和DAO技术保护传统民俗免受资本侵蚀,既保持传统的神圣性,又适应数字时代的透明需求,解决'民俗守护'与'现代发展'的矛盾。"
            },
            "scores": {
                "interestingness": 70,
                "usefulness": 16,
                "total": 86
            }
        }
    ]

    # 示例分析数据 - 昨天
    analyses_yesterday = [
        {
            "topic": "AI技术突破",
            "event_timeline": "人工智能领域迎来重大技术突破,新的算法模型在多个基准测试中刷新纪录。该技术有望应用于医疗诊断、自动驾驶、智能客服等多个领域,引发科技圈广泛关注。业内专家认为这将是AI发展的新里程碑。",
            "product_idea": {
                "name": "智医·AI诊断助手",
                "core_features": [
                    "智能影像识别:快速分析医学影像,辅助医生诊断",
                    "病历自动分析:提取关键信息,生成诊断建议",
                    "多模态融合:结合影像、检验、症状等多维度数据",
                    "持续学习优化:根据反馈不断优化诊断准确率"
                ],
                "target_users": "医院放射科、基层医疗机构、体检中心、医生",
                "unique_value": "降低误诊率,提高诊断效率,让优质医疗资源下沉到基层。"
            },
            "scores": {
                "interestingness": 68,
                "usefulness": 19,
                "total": 87
            }
        },
        {
            "topic": "新能源汽车销量",
            "event_timeline": "本月新能源汽车销量数据公布,同比增长超过50%,创下历史新高。多家车企销量暴增,市场渗透率进一步提升。政策支持、充电基础设施完善、消费者接受度提高是主要驱动因素。",
            "product_idea": {
                "name": "电行·充电桩智能运营平台",
                "core_features": [
                    "智能选址算法:基于大数据分析推荐最佳充电桩选址",
                    "动态定价系统:根据供需实时调整充电价格",
                    "设备远程监控:实时监控充电桩状态,故障预警",
                    "用户行为分析:分析用户充电习惯,优化服务"
                ],
                "target_users": "充电桩运营商、商场、物业、充电桩用户",
                "unique_value": "提高充电桩利用率,降低运营成本,优化用户体验。"
            },
            "scores": {
                "interestingness": 55,
                "usefulness": 18,
                "total": 73
            }
        },
        {
            "topic": "春节旅游攻略",
            "event_timeline": "春节期间旅游市场火爆,多个热门景点预约爆满。出境游、冰雪游、文化体验游成为新趋势。游客更注重品质和体验,高端定制游需求增加。旅游消费升级明显。",
            "product_idea": {
                "name": "游迹·AI旅行规划师",
                "core_features": [
                    "智能行程生成:根据偏好自动生成个性化行程",
                    "实时避堵导航:结合人流数据优化游览路线",
                    "本地体验推荐:挖掘小众景点和本地人推荐的体验",
                    "预算智能优化:在预算范围内最大化体验价值"
                ],
                "target_users": "年轻旅行者、家庭出游、商务旅客、旅行爱好者",
                "unique_value": "解决旅行规划痛点,让每个人都能享受定制级的旅行体验。"
            },
            "scores": {
                "interestingness": 62,
                "usefulness": 16,
                "total": 78
            }
        },
        {
            "topic": "职场技能提升",
            "event_timeline": "2025年最热门的职场技能需求发布,AI应用、数据分析、项目管理、沟通协作等技能最受企业青睐。终身学习成为职场常态,在线职业教育市场持续增长。技能迭代加速,职场人面临持续学习压力。",
            "product_idea": {
                "name": "技升·AI职业技能教练",
                "core_features": [
                    "技能图谱分析:根据目标岗位推荐必备技能",
                    "个性化学习路径:AI定制最适合的学习顺序",
                    "实战项目演练:提供真实项目案例练习",
                    "学习效果追踪:可视化展示学习进度和成果"
                ],
                "target_users": "职场新人、转行者、晋升者、大学生、HR培训部门",
                "unique_value": "让技能提升更精准、更高效,用AI帮助职场人快速成长。"
            },
            "scores": {
                "interestingness": 58,
                "usefulness": 19,
                "total": 77
            }
        }
    ]

    return {
        today: (hot_searches_today, analyses_today),
        yesterday: (hot_searches_yesterday, analyses_yesterday)
    }


def main():
    """主函数"""
    print("="*70)
    print("  📊 导入示例数据到数据库")
    print("="*70)
    print()

    # 初始化数据库
    print("🗄️  初始化数据库...")
    db = DatabaseManager()
    print(f"✅ 数据库: {db.db_path}\n")

    # 获取示例数据
    sample_data = create_sample_data()

    # 导入数据
    for date, (hot_searches, analyses) in sample_data.items():
        print(f"📅 导入日期: {date}")
        print(f"  热搜数据: {len(hot_searches)} 条")
        count1 = db.save_hot_searches(date, hot_searches)
        print(f"  ✅ 已保存 {count1} 条热搜数据")

        print(f"  分析数据: {len(analyses)} 条")
        count2 = db.save_analyses(date, analyses)
        print(f"  ✅ 已保存 {count2} 条分析数据\n")

    # 显示统计
    print("="*70)
    print("📊 数据库统计")
    print("="*70)

    all_dates = db.get_all_dates()
    print(f"\n已有数据日期: {len(all_dates)} 个")
    for date in all_dates:
        stats = db.get_statistics(date)
        print(f"  {date}: {stats['total_count']} 条分析, 平均 {stats['avg_score']}分")

    all_stats = db.get_statistics()
    print(f"\n总计:")
    print(f"  总分析数: {all_stats['total_count']}")
    print(f"  优秀创意: {all_stats['excellent_count']}")
    print(f"  良好创意: {all_stats['good_count']}")
    print(f"  平均分: {all_stats['avg_score']}")

    print("\n" + "="*70)
    print("✅ 示例数据导入完成!")
    print("="*70)
    print("\n🔍 后续操作:")
    print("  1. 查询数据: python search.py --interactive")
    print("  2. 生成报告: python generate_report_from_db.py")
    print("  3. 启动Web服务: python web_server.py")
    print()

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
