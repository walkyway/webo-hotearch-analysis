#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web查询界面 - 基于Flask的简单Web应用
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# 添加当前目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from flask import Flask, render_template, request, jsonify, send_file
from db_manager import DatabaseManager

# 设置Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)
db = DatabaseManager()

# 创建templates目录
templates_dir = SCRIPT_DIR / 'templates'
templates_dir.mkdir(exist_ok=True)


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/dates')
def get_dates():
    """获取所有日期列表"""
    try:
        dates = db.get_all_dates()
        dates_with_stats = []
        for date in dates:
            stats = db.get_statistics(date)
            dates_with_stats.append({
                'date': date,
                'total_count': stats['total_count'],
                'avg_score': stats['avg_score'],
                'excellent_count': stats['excellent_count'],
                'good_count': stats['good_count']
            })
        return jsonify({'success': True, 'data': dates_with_stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/statistics')
def get_statistics():
    """获取统计信息"""
    try:
        date = request.args.get('date')
        stats = db.get_statistics(date)
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/search/date')
def search_by_date():
    """按日期查询"""
    try:
        date = request.args.get('date')
        if not date:
            return jsonify({'success': False, 'error': '请提供日期参数'})

        results = db.search_by_date(date)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/search/keyword')
def search_by_keyword():
    """按关键字查询"""
    try:
        keyword = request.args.get('keyword')
        if not keyword:
            return jsonify({'success': False, 'error': '请提供关键字参数'})

        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        date_range = None
        if start_date and end_date:
            date_range = (start_date, end_date)

        results = db.search_by_keyword(keyword, date_range)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/search/score')
def search_by_score():
    """按分数范围查询"""
    try:
        min_score = request.args.get('min_score', type=int)
        max_score = request.args.get('max_score', type=int)
        limit = request.args.get('limit', 50, type=int)

        if min_score is None or max_score is None:
            return jsonify({'success': False, 'error': '请提供分数范围'})

        results = db.search_by_score_range(min_score, max_score, limit)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/recent')
def get_recent():
    """获取最近的分析"""
    try:
        limit = request.args.get('limit', 10, type=int)
        results = db.get_recent_analyses(limit)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/top')
def get_top():
    """获取高分创意"""
    try:
        limit = request.args.get('limit', 10, type=int)
        results = db.search_by_score_range(80, 100, limit)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/export')
def export_data():
    """导出数据"""
    try:
        date = request.args.get('date')
        format = request.args.get('format', 'json')

        # 实现导出逻辑
        # ...

        return jsonify({'success': True, 'message': '导出功能开发中'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


def create_html_template():
    """创建HTML模板"""
    template_path = templates_dir / 'index.html'
    template_content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微博热搜创意分析 - 查询系统</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .header {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        .header h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        .search-panel {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        }
        .search-tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 2px solid #f0f0f0;
        }
        .search-tab {
            padding: 10px 20px;
            cursor: pointer;
            border-bottom: 3px solid transparent;
            transition: all 0.3s;
        }
        .search-tab:hover {
            color: #667eea;
        }
        .search-tab.active {
            color: #667eea;
            border-bottom-color: #667eea;
        }
        .search-form {
            display: none;
        }
        .search-form.active {
            display: block;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #333;
        }
        .form-group input,
        .form-group select {
            width: 100%;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            transition: border-color 0.3s;
        }
        .form-group input:focus,
        .form-group select:focus {
            outline: none;
            border-color: #667eea;
        }
        .btn {
            padding: 10px 30px;
            border: none;
            border-radius: 8px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.3s;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
        .results-panel {
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        }
        .result-card {
            border: 2px solid #f0f0f0;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            transition: all 0.3s;
        }
        .result-card:hover {
            border-color: #667eea;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.1);
        }
        .result-card.excellent {
            border-left: 5px solid #10b981;
        }
        .result-card.good {
            border-left: 5px solid #3b82f6;
        }
        .result-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .result-title {
            font-size: 1.3em;
            font-weight: 700;
            color: #333;
        }
        .result-score {
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
        }
        .result-score.excellent {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
        }
        .result-score.good {
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
            color: white;
        }
        .result-meta {
            color: #888;
            font-size: 0.9em;
            margin-bottom: 10px;
        }
        .result-content {
            margin-top: 15px;
        }
        .result-section {
            margin: 15px 0;
        }
        .result-section h4 {
            color: #667eea;
            margin-bottom: 8px;
        }
        .feature-list {
            list-style: none;
            padding-left: 0;
        }
        .feature-list li {
            padding: 5px 0;
            padding-left: 25px;
            position: relative;
        }
        .feature-list li:before {
            content: "✓";
            position: absolute;
            left: 0;
            color: #10b981;
            font-weight: bold;
        }
        .loading {
            text-align: center;
            padding: 40px;
            color: #888;
        }
        .empty {
            text-align: center;
            padding: 40px;
            color: #888;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
        }
        .stat-card h3 {
            font-size: 2em;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-card p {
            color: #888;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔥 微博热搜创意分析查询系统</h1>
            <p>从数据库中查询历史分析结果</p>
        </div>

        <div class="search-panel">
            <div class="search-tabs">
                <div class="search-tab active" onclick="switchTab('date')">📅 按日期查询</div>
                <div class="search-tab" onclick="switchTab('keyword')">🔍 按关键字查询</div>
                <div class="search-tab" onclick="switchTab('score')">📊 按分数查询</div>
                <div class="search-tab" onclick="switchTab('top')">🏆 高分创意</div>
                <div class="search-tab" onclick="switchTab('recent')">🕒 最近分析</div>
            </div>

            <!-- 按日期查询 -->
            <div id="search-date" class="search-form active">
                <div class="form-group">
                    <label>选择日期</label>
                    <select id="date-select">
                        <option value="">请选择...</option>
                    </select>
                </div>
                <button class="btn" onclick="searchByDate()">查询</button>
            </div>

            <!-- 按关键字查询 -->
            <div id="search-keyword" class="search-form">
                <div class="form-group">
                    <label>关键字</label>
                    <input type="text" id="keyword-input" placeholder="输入话题、产品名称等...">
                </div>
                <div class="form-group">
                    <label>开始日期 (可选)</label>
                    <input type="date" id="start-date">
                </div>
                <div class="form-group">
                    <label>结束日期 (可选)</label>
                    <input type="date" id="end-date">
                </div>
                <button class="btn" onclick="searchByKeyword()">搜索</button>
            </div>

            <!-- 按分数查询 -->
            <div id="search-score" class="search-form">
                <div class="form-group">
                    <label>最低分</label>
                    <input type="number" id="min-score" value="60" min="0" max="100">
                </div>
                <div class="form-group">
                    <label>最高分</label>
                    <input type="number" id="max-score" value="100" min="0" max="100">
                </div>
                <button class="btn" onclick="searchByScore()">查询</button>
            </div>

            <!-- 高分创意 -->
            <div id="search-top" class="search-form">
                <div class="form-group">
                    <label>显示数量</label>
                    <select id="top-limit">
                        <option value="10">TOP 10</option>
                        <option value="20">TOP 20</option>
                        <option value="50">TOP 50</option>
                    </select>
                </div>
                <button class="btn" onclick="getTop()">查询</button>
            </div>

            <!-- 最近分析 -->
            <div id="search-recent" class="search-form">
                <div class="form-group">
                    <label>显示数量</label>
                    <select id="recent-limit">
                        <option value="10">最近 10 条</option>
                        <option value="20">最近 20 条</option>
                        <option value="50">最近 50 条</option>
                    </select>
                </div>
                <button class="btn" onclick="getRecent()">查询</button>
            </div>
        </div>

        <div class="results-panel">
            <div id="stats-container"></div>
            <div id="results-container">
                <div class="empty">请选择查询条件开始查询</div>
            </div>
        </div>
    </div>

    <script>
        // 页面加载时获取日期列表
        window.onload = function() {
            fetchDates();
        };

        function switchTab(tab) {
            // 切换标签
            document.querySelectorAll('.search-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.search-form').forEach(f => f.classList.remove('active'));

            event.target.classList.add('active');
            document.getElementById('search-' + tab).classList.add('active');
        }

        async function fetchDates() {
            try {
                const response = await fetch('/api/dates');
                const data = await response.json();

                if (data.success) {
                    const select = document.getElementById('date-select');
                    select.innerHTML = '<option value="">请选择...</option>';
                    data.data.forEach(item => {
                        const option = document.createElement('option');
                        option.value = item.date;
                        option.textContent = `${item.date} (${item.total_count}条, 平均${item.avg_score}分)`;
                        select.appendChild(option);
                    });
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }

        async function searchByDate() {
            const date = document.getElementById('date-select').value;
            if (!date) {
                alert('请选择日期');
                return;
            }

            showLoading();
            try {
                const response = await fetch(`/api/search/date?date=${date}`);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                    displayStats(await fetchStats(date));
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError(error.message);
            }
        }

        async function searchByKeyword() {
            const keyword = document.getElementById('keyword-input').value;
            const startDate = document.getElementById('start-date').value;
            const endDate = document.getElementById('end-date').value;

            if (!keyword) {
                alert('请输入关键字');
                return;
            }

            showLoading();
            try {
                let url = `/api/search/keyword?keyword=${encodeURIComponent(keyword)}`;
                if (startDate) url += `&start_date=${startDate}`;
                if (endDate) url += `&end_date=${endDate}`;

                const response = await fetch(url);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError(error.message);
            }
        }

        async function searchByScore() {
            const minScore = document.getElementById('min-score').value;
            const maxScore = document.getElementById('max-score').value;

            showLoading();
            try {
                const response = await fetch(`/api/search/score?min_score=${minScore}&max_score=${maxScore}`);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError(error.message);
            }
        }

        async function getTop() {
            const limit = document.getElementById('top-limit').value;

            showLoading();
            try {
                const response = await fetch(`/api/top?limit=${limit}`);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError(error.message);
            }
        }

        async function getRecent() {
            const limit = document.getElementById('recent-limit').value;

            showLoading();
            try {
                const response = await fetch(`/api/recent?limit=${limit}`);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError(error.message);
            }
        }

        async function fetchStats(date) {
            try {
                const url = date ? `/api/statistics?date=${date}` : '/api/statistics';
                const response = await fetch(url);
                const data = await response.json();
                return data.success ? data.data : null;
            } catch (error) {
                return null;
            }
        }

        function displayStats(stats) {
            if (!stats) return;

            const container = document.getElementById('stats-container');
            container.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>${stats.total_count}</h3>
                        <p>总数</p>
                    </div>
                    <div class="stat-card">
                        <h3>${stats.excellent_count}</h3>
                        <p>优秀 (≥80分)</p>
                    </div>
                    <div class="stat-card">
                        <h3>${stats.good_count}</h3>
                        <p>良好 (60-79分)</p>
                    </div>
                    <div class="stat-card">
                        <h3>${stats.avg_score}</h3>
                        <p>平均分</p>
                    </div>
                </div>
            `;
        }

        function displayResults(results) {
            const container = document.getElementById('results-container');

            if (!results || results.length === 0) {
                container.innerHTML = '<div class="empty">未找到匹配结果</div>';
                return;
            }

            container.innerHTML = results.map((item, index) => {
                const score = item.total_score || item.total;
                const level = score >= 80 ? 'excellent' : score >= 60 ? 'good' : '';
                const scoreClass = score >= 80 ? 'excellent' : score >= 60 ? 'good' : '';

                const features = (item.core_features || []).map(f => `<li>${f}</li>`).join('');

                return `
                    <div class="result-card ${level}">
                        <div class="result-header">
                            <div class="result-title">${index + 1}. ${item.topic || item.word}</div>
                            <div class="result-score ${scoreClass}">${score}分</div>
                        </div>
                        <div class="result-meta">
                            📅 ${item.crawl_date} |
                            🔥 热度: ${item.hot_rank ? item.hot_rank.toLocaleString() : 'N/A'} |
                            📊 类别: ${item.category || '综合'}
                        </div>
                        <div class="result-content">
                            <div class="result-section">
                                <h4>💡 产品: ${item.product_name || '待分析'}</h4>
                            </div>
                            ${features ? `
                            <div class="result-section">
                                <h4>⚙️ 核心功能:</h4>
                                <ul class="feature-list">${features}</ul>
                            </div>
                            ` : ''}
                            <div class="result-section">
                                <h4>📖 事件脉络:</h4>
                                <p>${item.event_timeline || '暂无'}</p>
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
        }

        function showLoading() {
            document.getElementById('results-container').innerHTML = '<div class="loading">查询中...</div>';
        }

        function showError(message) {
            document.getElementById('results-container').innerHTML = `<div class="empty">❌ ${message}</div>`;
        }
    </script>
</body>
</html>
'''

    with open(template_path, 'w', encoding='utf-8') as f:
        f.write(template_content)

    print(f"✅ HTML模板已创建: {template_path}", file=sys.stderr)


def main():
    """启动Web服务器"""
    import argparse

    parser = argparse.ArgumentParser(description='微博热搜创意分析Web服务器')
    parser.add_argument('--host', default='127.0.0.1', help='监听地址')
    parser.add_argument('--port', type=int, default=5000, help='监听端口')
    parser.add_argument('--debug', action='store_true', help='调试模式')

    args = parser.parse_args()

    # 创建HTML模板
    create_html_template()

    print("="*70)
    print("  🔥 微博热搜创意分析 - Web查询系统")
    print("="*70)
    print(f"\n🚀 启动Web服务器...")
    print(f"📍 地址: http://{args.host}:{args.port}")
    print(f"🗄️  数据库: {db.db_path}")
    print("\n按 Ctrl+C 停止服务器\n")

    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
