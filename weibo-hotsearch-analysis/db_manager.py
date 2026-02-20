#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库管理模块 - 处理热搜数据和分析结果的存储与检索
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class DatabaseManager:
    """数据库管理类"""

    def __init__(self, db_path: str = None):
        """
        初始化数据库管理器

        Args:
            db_path: 数据库文件路径，默认为output/hot_search.db
        """
        if db_path is None:
            SCRIPT_DIR = Path(__file__).parent
            OUTPUT_DIR = SCRIPT_DIR / 'output'
            OUTPUT_DIR.mkdir(exist_ok=True)
            db_path = OUTPUT_DIR / 'hot_search.db'

        self.db_path = str(db_path)
        self.init_database()

    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 允许通过列名访问
        return conn

    def init_database(self):
        """初始化数据库表结构"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 创建热搜数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hot_searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crawl_date TEXT NOT NULL,
                rank INTEGER NOT NULL,
                word TEXT NOT NULL,
                hot_rank INTEGER,
                category TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(crawl_date, rank, word)
            )
        ''')

        # 创建分析结果表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hot_search_id INTEGER NOT NULL,
                crawl_date TEXT NOT NULL,
                topic TEXT NOT NULL,
                event_timeline TEXT,
                product_name TEXT,
                core_features TEXT,
                target_users TEXT,
                unique_value TEXT,
                interestingness INTEGER,
                usefulness INTEGER,
                total_score INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (hot_search_id) REFERENCES hot_searches(id),
                UNIQUE(hot_search_id)
            )
        ''')

        # 创建报告记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crawl_date TEXT NOT NULL,
                report_path TEXT,
                total_count INTEGER,
                excellent_count INTEGER,
                good_count INTEGER,
                avg_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 创建索引以提高查询性能
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_hot_searches_date ON hot_searches(crawl_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_hot_searches_word ON hot_searches(word)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_date ON analyses(crawl_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_score ON analyses(total_score)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_topic ON analyses(topic)')

        conn.commit()
        conn.close()

    def save_hot_searches(self, crawl_date: str, hot_searches: List[Dict]) -> int:
        """
        保存热搜数据

        Args:
            crawl_date: 抓取日期 (YYYY-MM-DD)
            hot_searches: 热搜数据列表

        Returns:
            插入的记录数
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        count = 0
        for item in hot_searches:
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO hot_searches
                    (crawl_date, rank, word, hot_rank, category, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    crawl_date,
                    item.get('rank', 0),
                    item.get('word', ''),
                    item.get('hot_rank', 0),
                    item.get('category', ''),
                    item.get('description', '')
                ))
                count += 1
            except Exception as e:
                print(f"警告: 保存热搜数据失败 - {e}", file=sys.stderr)

        conn.commit()
        conn.close()
        return count

    def save_analyses(self, crawl_date: str, analyses: List[Dict]) -> int:
        """
        保存分析结果

        Args:
            crawl_date: 抓取日期
            analyses: 分析结果列表

        Returns:
            插入的记录数
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        count = 0
        for analysis in analyses:
            try:
                # 先找到对应的hot_search_id
                cursor.execute('''
                    SELECT id FROM hot_searches
                    WHERE crawl_date = ? AND word = ?
                    LIMIT 1
                ''', (crawl_date, analysis.get('topic', '')))

                row = cursor.fetchone()
                if row:
                    hot_search_id = row['id']

                    # 保存产品创意
                    product_idea = analysis.get('product_idea', {})
                    scores = analysis.get('scores', {})

                    cursor.execute('''
                        INSERT OR REPLACE INTO analyses
                        (hot_search_id, crawl_date, topic, event_timeline,
                         product_name, core_features, target_users, unique_value,
                         interestingness, usefulness, total_score)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        hot_search_id,
                        crawl_date,
                        analysis.get('topic', ''),
                        analysis.get('event_timeline', ''),
                        product_idea.get('name', ''),
                        json.dumps(product_idea.get('core_features', []), ensure_ascii=False),
                        product_idea.get('target_users', ''),
                        product_idea.get('unique_value', ''),
                        scores.get('interestingness', 0),
                        scores.get('usefulness', 0),
                        scores.get('total', 0)
                    ))
                    count += 1
            except Exception as e:
                print(f"警告: 保存分析结果失败 - {e}", file=sys.stderr)

        conn.commit()
        conn.close()
        return count

    def save_report(self, crawl_date: str, report_path: str, stats: Dict):
        """
        保存报告记录

        Args:
            crawl_date: 抓取日期
            report_path: 报告文件路径
            stats: 统计信息
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO reports
            (crawl_date, report_path, total_count, excellent_count, good_count, avg_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            crawl_date,
            report_path,
            stats.get('total_count', 0),
            stats.get('excellent_count', 0),
            stats.get('good_count', 0),
            stats.get('avg_score', 0.0)
        ))

        conn.commit()
        conn.close()

    def search_by_date(self, date: str) -> List[Dict]:
        """
        按日期查询

        Args:
            date: 日期 (YYYY-MM-DD)

        Returns:
            该日期的所有分析结果
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                a.*,
                h.word,
                h.hot_rank,
                h.category
            FROM analyses a
            JOIN hot_searches h ON a.hot_search_id = h.id
            WHERE a.crawl_date = ?
            ORDER BY a.total_score DESC
        ''', (date,))

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'topic': row['topic'],
                'word': row['word'],
                'hot_rank': row['hot_rank'],
                'category': row['category'],
                'event_timeline': row['event_timeline'],
                'product_name': row['product_name'],
                'core_features': json.loads(row['core_features']) if row['core_features'] else [],
                'target_users': row['target_users'],
                'unique_value': row['unique_value'],
                'interestingness': row['interestingness'],
                'usefulness': row['usefulness'],
                'total_score': row['total_score'],
                'created_at': row['created_at']
            })

        conn.close()
        return results

    def search_by_keyword(self, keyword: str, date_range: tuple = None) -> List[Dict]:
        """
        按关键字搜索

        Args:
            keyword: 关键字
            date_range: 日期范围 (start_date, end_date)，可选

        Returns:
            匹配的分析结果列表
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        query = '''
            SELECT
                a.*,
                h.word,
                h.hot_rank,
                h.category
            FROM analyses a
            JOIN hot_searches h ON a.hot_search_id = h.id
            WHERE (
                a.topic LIKE ? OR
                a.event_timeline LIKE ? OR
                a.product_name LIKE ? OR
                a.core_features LIKE ? OR
                a.target_users LIKE ? OR
                h.word LIKE ?
            )
        '''

        params = [f'%{keyword}%' for _ in range(6)]

        if date_range:
            query += ' AND a.crawl_date BETWEEN ? AND ?'
            params.extend(date_range)

        query += ' ORDER BY a.total_score DESC'

        cursor.execute(query, params)

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'crawl_date': row['crawl_date'],
                'topic': row['topic'],
                'word': row['word'],
                'hot_rank': row['hot_rank'],
                'category': row['category'],
                'event_timeline': row['event_timeline'],
                'product_name': row['product_name'],
                'core_features': json.loads(row['core_features']) if row['core_features'] else [],
                'target_users': row['target_users'],
                'unique_value': row['unique_value'],
                'interestingness': row['interestingness'],
                'usefulness': row['usefulness'],
                'total_score': row['total_score'],
                'created_at': row['created_at']
            })

        conn.close()
        return results

    def search_by_score_range(self, min_score: int, max_score: int,
                             limit: int = 50) -> List[Dict]:
        """
        按分数范围查询

        Args:
            min_score: 最低分
            max_score: 最高分
            limit: 返回结果数量限制

        Returns:
            符合分数范围的分析结果
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                a.*,
                h.word,
                h.hot_rank,
                h.category
            FROM analyses a
            JOIN hot_searches h ON a.hot_search_id = h.id
            WHERE a.total_score BETWEEN ? AND ?
            ORDER BY a.total_score DESC, a.crawl_date DESC
            LIMIT ?
        ''', (min_score, max_score, limit))

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'crawl_date': row['crawl_date'],
                'topic': row['topic'],
                'word': row['word'],
                'hot_rank': row['hot_rank'],
                'category': row['category'],
                'event_timeline': row['event_timeline'],
                'product_name': row['product_name'],
                'core_features': json.loads(row['core_features']) if row['core_features'] else [],
                'target_users': row['target_users'],
                'unique_value': row['unique_value'],
                'interestingness': row['interestingness'],
                'usefulness': row['usefulness'],
                'total_score': row['total_score'],
                'created_at': row['created_at']
            })

        conn.close()
        return results

    def get_all_dates(self) -> List[str]:
        """
        获取所有有数据的日期列表

        Returns:
            日期列表 (YYYY-MM-DD)
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT DISTINCT crawl_date
            FROM analyses
            ORDER BY crawl_date DESC
        ''')

        dates = [row['crawl_date'] for row in cursor.fetchall()]
        conn.close()
        return dates

    def get_statistics(self, date: str = None) -> Dict:
        """
        获取统计信息

        Args:
            date: 指定日期，None表示全部

        Returns:
            统计信息字典
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        if date:
            cursor.execute('''
                SELECT
                    COUNT(*) as total_count,
                    SUM(CASE WHEN total_score >= 80 THEN 1 ELSE 0 END) as excellent_count,
                    SUM(CASE WHEN total_score >= 60 AND total_score < 80 THEN 1 ELSE 0 END) as good_count,
                    AVG(total_score) as avg_score,
                    MAX(total_score) as max_score,
                    MIN(total_score) as min_score
                FROM analyses
                WHERE crawl_date = ?
            ''', (date,))
        else:
            cursor.execute('''
                SELECT
                    COUNT(*) as total_count,
                    SUM(CASE WHEN total_score >= 80 THEN 1 ELSE 0 END) as excellent_count,
                    SUM(CASE WHEN total_score >= 60 AND total_score < 80 THEN 1 ELSE 0 END) as good_count,
                    AVG(total_score) as avg_score,
                    MAX(total_score) as max_score,
                    MIN(total_score) as min_score
                FROM analyses
            ''')

        row = cursor.fetchone()
        conn.close()

        return {
            'total_count': row['total_count'] or 0,
            'excellent_count': row['excellent_count'] or 0,
            'good_count': row['good_count'] or 0,
            'avg_score': round(row['avg_score'] or 0, 2),
            'max_score': row['max_score'] or 0,
            'min_score': row['min_score'] or 0
        }

    def get_recent_analyses(self, limit: int = 10) -> List[Dict]:
        """
        获取最近的分析结果

        Args:
            limit: 返回数量

        Returns:
            最近的分析结果列表
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                a.*,
                h.word,
                h.hot_rank,
                h.category
            FROM analyses a
            JOIN hot_searches h ON a.hot_search_id = h.id
            ORDER BY a.created_at DESC
            LIMIT ?
        ''', (limit,))

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'crawl_date': row['crawl_date'],
                'topic': row['topic'],
                'word': row['word'],
                'hot_rank': row['hot_rank'],
                'category': row['category'],
                'event_timeline': row['event_timeline'],
                'product_name': row['product_name'],
                'core_features': json.loads(row['core_features']) if row['core_features'] else [],
                'target_users': row['target_users'],
                'unique_value': row['unique_value'],
                'interestingness': row['interestingness'],
                'usefulness': row['usefulness'],
                'total_score': row['total_score'],
                'created_at': row['created_at']
            })

        conn.close()
        return results

    def export_to_json(self, output_path: str, date: str = None):
        """
        导出数据为JSON文件

        Args:
            output_path: 输出文件路径
            date: 指定日期，None表示全部导出
        """
        if date:
            data = self.search_by_date(date)
        else:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT
                    a.*,
                    h.word,
                    h.hot_rank,
                    h.category
                FROM analyses a
                JOIN hot_searches h ON a.hot_search_id = h.id
                ORDER BY a.crawl_date DESC, a.total_score DESC
            ''')

            data = []
            for row in cursor.fetchall():
                data.append({
                    'id': row['id'],
                    'crawl_date': row['crawl_date'],
                    'topic': row['topic'],
                    'word': row['word'],
                    'hot_rank': row['hot_rank'],
                    'category': row['category'],
                    'event_timeline': row['event_timeline'],
                    'product_name': row['product_name'],
                    'core_features': json.loads(row['core_features']) if row['core_features'] else [],
                    'target_users': row['target_users'],
                    'unique_value': row['unique_value'],
                    'interestingness': row['interestingness'],
                    'usefulness': row['usefulness'],
                    'total_score': row['total_score'],
                    'created_at': row['created_at']
                })

            conn.close()

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✅ 数据已导出到: {output_path}", file=sys.stderr)


def main():
    """测试数据库功能"""
    db = DatabaseManager()

    print("="*60)
    print("  数据库管理功能测试")
    print("="*60)
    print(f"\n数据库位置: {db.db_path}\n")

    # 显示所有日期
    dates = db.get_all_dates()
    print(f"📅 已有数据的日期: {len(dates)} 个")
    for date in dates:
        stats = db.get_statistics(date)
        print(f"  - {date}: {stats['total_count']} 条分析, "
              f"平均分 {stats['avg_score']}")

    # 获取统计信息
    all_stats = db.get_statistics()
    print(f"\n📊 总体统计:")
    print(f"  总分析数: {all_stats['total_count']}")
    print(f"  优秀创意: {all_stats['excellent_count']}")
    print(f"  良好创意: {all_stats['good_count']}")
    print(f"  平均分: {all_stats['avg_score']}")
    print(f"  最高分: {all_stats['max_score']}")

    # 最近的分析
    print(f"\n🕒 最近的分析:")
    recent = db.get_recent_analyses(5)
    for item in recent:
        print(f"  - [{item['crawl_date']}] {item['topic']} - "
              f"{item['product_name']} ({item['total_score']}分)")

    print("\n" + "="*60)
    print("✅ 数据库功能正常!")
    print("="*60)


if __name__ == "__main__":
    main()
