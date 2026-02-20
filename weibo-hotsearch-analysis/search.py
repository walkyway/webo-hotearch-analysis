#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检索脚本 - 支持按日期、关键字、分数范围查询
"""

import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# 添加当前目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_manager import DatabaseManager

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def print_analysis_result(result: Dict, index: int = None):
    """打印单个分析结果"""
    prefix = f"{index}. " if index is not None else ""
    score = result['total_score']

    # 确定等级
    if score >= 80:
        level = "🏆 优秀"
        level_emoji = "🏆"
    elif score >= 60:
        level = "✨ 良好"
        level_emoji = "✨"
    else:
        level = "📝 一般"
        level_emoji = "📝"

    print(f"\n{prefix}{level_emoji} [{result['crawl_date']}] {result['topic']}")
    print(f"   {'─'*60}")
    print(f"   📊 评分: {score}分 (有趣度:{result['interestingness']} + 有用度:{result['usefulness']})")
    print(f"   💡 产品: {result['product_name']}")

    if result['core_features']:
        print(f"   ⚙️  核心功能:")
        for feature in result['core_features']:
            print(f"      • {feature}")

    print(f"   👥 目标用户: {result['target_users']}")
    print(f"   🌟 独特价值: {result['unique_value']}")


def search_by_date(db: DatabaseManager, date: str):
    """按日期查询"""
    print(f"\n🔍 查询日期: {date}")
    print("="*70)

    results = db.search_by_date(date)

    if not results:
        print(f"❌ 未找到 {date} 的分析数据")
        return

    stats = db.get_statistics(date)
    print(f"\n📊 统计信息:")
    print(f"   总数: {stats['total_count']} | "
          f"优秀: {stats['excellent_count']} | "
          f"良好: {stats['good_count']} | "
          f"平均: {stats['avg_score']}\n")

    print(f"分析结果 (共 {len(results)} 条):")
    print("─"*70)

    for i, result in enumerate(results, 1):
        print_analysis_result(result, i)


def search_by_keyword(db: DatabaseManager, keyword: str, start_date: str = None,
                     end_date: str = None):
    """按关键字查询"""
    print(f"\n🔍 关键字: {keyword}")
    if start_date and end_date:
        print(f"📅 日期范围: {start_date} 至 {end_date}")
    print("="*70)

    date_range = None
    if start_date and end_date:
        date_range = (start_date, end_date)

    results = db.search_by_keyword(keyword, date_range)

    if not results:
        print(f"❌ 未找到包含 '{keyword}' 的分析结果")
        return

    # 按日期分组
    grouped = {}
    for result in results:
        date = result['crawl_date']
        if date not in grouped:
            grouped[date] = []
        grouped[date].append(result)

    print(f"\n找到 {len(results)} 条匹配结果，来自 {len(grouped)} 个日期\n")

    for date in sorted(grouped.keys(), reverse=True):
        print(f"\n{'='*70}")
        print(f"📅 {date} ({len(grouped[date])} 条)")
        print('='*70)

        for i, result in enumerate(grouped[date], 1):
            print_analysis_result(result, i)


def search_by_score(db: DatabaseManager, min_score: int, max_score: int,
                   limit: int = 50):
    """按分数范围查询"""
    print(f"\n🔍 分数范围: {min_score} - {max_score} 分")
    print("="*70)

    results = db.search_by_score_range(min_score, max_score, limit)

    if not results:
        print(f"❌ 未找到分数在 {min_score}-{max_score} 之间的分析结果")
        return

    # 统计各等级数量
    excellent = sum(1 for r in results if r['total_score'] >= 80)
    good = sum(1 for r in results if 60 <= r['total_score'] < 80)

    print(f"\n📊 统计: 优秀 {excellent} | 良好 {good} | 共 {len(results)} 条\n")

    for i, result in enumerate(results, 1):
        print_analysis_result(result, i)


def list_all_dates(db: DatabaseManager):
    """列出所有有数据的日期"""
    dates = db.get_all_dates()

    print("\n📅 所有数据日期")
    print("="*70)

    if not dates:
        print("❌ 数据库中暂无数据")
        return

    for date in dates:
        stats = db.get_statistics(date)
        level = "🏆" if stats['avg_score'] >= 80 else "✨" if stats['avg_score'] >= 60 else "📝"
        print(f"{level} {date}: {stats['total_count']} 条分析, "
              f"平均 {stats['avg_score']}分 "
              f"(优秀:{stats['excellent_count']} 良好:{stats['good_count']})")

    # 总体统计
    all_stats = db.get_statistics()
    print(f"\n{'='*70}")
    print(f"📊 总计: {len(dates)} 个日期, "
          f"{all_stats['total_count']} 条分析, "
          f"平均分 {all_stats['avg_score']}")


def show_top_ideas(db: DatabaseManager, limit: int = 10):
    """显示高分创意"""
    print(f"\n🏆 TOP {limit} 高分创意")
    print("="*70)

    results = db.search_by_score_range(80, 100, limit)

    if not results:
        print("❌ 暂无优秀创意（≥80分）")
        return

    for i, result in enumerate(results, 1):
        print_analysis_result(result, i)


def export_results(db: DatabaseManager, output_path: str, date: str = None):
    """导出查询结果"""
    print(f"\n💾 导出数据...")

    try:
        db.export_to_json(output_path, date)
        print(f"✅ 已导出到: {output_path}")
    except Exception as e:
        print(f"❌ 导出失败: {e}")


def interactive_mode(db: DatabaseManager):
    """交互式查询模式"""
    print("\n" + "="*70)
    print("  🔍 微博热搜创意分析 - 交互式查询")
    print("="*70)

    while True:
        print("\n请选择查询方式:")
        print("  1. 按日期查询")
        print("  2. 按关键字查询")
        print("  3. 按分数范围查询")
        print("  4. 查看所有日期")
        print("  5. 查看高分创意 (≥80分)")
        print("  6. 查看最近分析")
        print("  7. 导出数据")
        print("  0. 退出")

        choice = input("\n请输入选项 (0-7): ").strip()

        if choice == '0':
            print("\n👋 再见!")
            break
        elif choice == '1':
            date = input("请输入日期 (YYYY-MM-DD): ").strip()
            search_by_date(db, date)
        elif choice == '2':
            keyword = input("请输入关键字: ").strip()
            start_date = input("开始日期 (YYYY-MM-DD, 可选): ").strip() or None
            end_date = input("结束日期 (YYYY-MM-DD, 可选): ").strip() or None
            search_by_keyword(db, keyword, start_date, end_date)
        elif choice == '3':
            min_score = input("最低分: ").strip()
            max_score = input("最高分: ").strip()
            try:
                min_score = int(min_score)
                max_score = int(max_score)
                search_by_score(db, min_score, max_score)
            except ValueError:
                print("❌ 请输入有效的分数")
        elif choice == '4':
            list_all_dates(db)
        elif choice == '5':
            limit = input("显示数量 (默认10): ").strip()
            try:
                limit = int(limit) if limit else 10
                show_top_ideas(db, limit)
            except ValueError:
                show_top_ideas(db, 10)
        elif choice == '6':
            limit = input("显示数量 (默认10): ").strip()
            try:
                limit = int(limit) if limit else 10
                results = db.get_recent_analyses(limit)
                print(f"\n🕒 最近 {len(results)} 条分析:")
                print("="*70)
                for i, result in enumerate(results, 1):
                    print_analysis_result(result, i)
            except ValueError:
                results = db.get_recent_analyses(10)
                print(f"\n🕒 最近 {len(results)} 条分析:")
                print("="*70)
                for i, result in enumerate(results, 1):
                    print_analysis_result(result, i)
        elif choice == '7':
            date = input("指定日期 (YYYY-MM-DD, 留空导出全部): ").strip() or None
            default_name = f"export_{date or 'all'}.json"
            output_path = input(f"输出路径 (默认: {default_name}): ").strip() or default_name
            export_results(db, output_path, date)
        else:
            print("❌ 无效选项，请重新选择")

        input("\n按回车继续...")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='微博热搜创意分析检索系统')
    parser.add_argument('--date', '-d', help='按日期查询 (YYYY-MM-DD)')
    parser.add_argument('--keyword', '-k', help='按关键字查询')
    parser.add_argument('--start-date', help='开始日期 (与keyword配合使用)')
    parser.add_argument('--end-date', help='结束日期 (与keyword配合使用)')
    parser.add_argument('--min-score', type=int, help='最低分')
    parser.add_argument('--max-score', type=int, help='最高分')
    parser.add_argument('--list-dates', '-l', action='store_true', help='列出所有日期')
    parser.add_argument('--top', '-t', type=int, help='显示TOP N高分创意')
    parser.add_argument('--recent', '-r', type=int, help='显示最近N条分析')
    parser.add_argument('--export', '-e', help='导出数据到JSON文件')
    parser.add_argument('--interactive', '-i', action='store_true', help='交互式模式')
    parser.add_argument('--db', help='指定数据库路径')

    args = parser.parse_args()

    # 初始化数据库
    db = DatabaseManager(args.db)

    # 如果没有任何参数，进入交互模式
    if len(sys.argv) == 1:
        interactive_mode(db)
        return

    # 处理各种查询
    if args.interactive:
        interactive_mode(db)
    elif args.list_dates:
        list_all_dates(db)
    elif args.date:
        search_by_date(db, args.date)
    elif args.keyword:
        search_by_keyword(db, args.keyword, args.start_date, args.end_date)
    elif args.min_score is not None and args.max_score is not None:
        search_by_score(db, args.min_score, args.max_score)
    elif args.top:
        show_top_ideas(db, args.top)
    elif args.recent:
        results = db.get_recent_analyses(args.recent)
        print(f"\n🕒 最近 {len(results)} 条分析:")
        print("="*70)
        for i, result in enumerate(results, 1):
            print_analysis_result(result, i)
    elif args.export:
        export_results(db, args.export)
    else:
        print("❓ 请指定查询参数，或使用 -i 进入交互模式")
        print("   使用 -h 查看帮助信息")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  查询已中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
