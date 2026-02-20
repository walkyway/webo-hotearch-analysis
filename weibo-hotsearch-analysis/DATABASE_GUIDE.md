# 微博热搜产品创意分析 Skill - 数据库版使用指南

## 🎉 新功能概览

已成功添加**数据库存储和检索功能**！现在您所有的分析结果都会自动保存到SQLite数据库中，可以随时按日期、关键字、分数范围查询历史数据。

## ✨ 新增功能

### 1. 数据库存储 🗄️
- **SQLite数据库**: 所有数据自动保存到 `output/hot_search.db`
- **三张数据表**:
  - `hot_searches`: 热搜原始数据
  - `analyses`: AI分析结果
  - `reports`: 生成的报告记录
- **自动索引**: 按日期、话题、分数建立索引，查询更快

### 2. 强大的检索功能 🔍
- ✅ **按日期查询**: 查看指定日期的所有分析
- ✅ **按关键字搜索**: 在话题、产品名、功能中搜索
- ✅ **按分数范围**: 查找80分以上的优秀创意
- ✅ **日期范围筛选**: 结合关键字和时间范围查询
- ✅ **TOP创意**: 快速查看高分创意
- ✅ **最近分析**: 查看最新添加的数据

### 3. 从数据库生成报告 📊
- 从数据库读取数据生成HTML报告
- 支持按日期、关键字、分数筛选后生成
- 无需依赖JSON文件，数据持久化存储

### 4. Web查询界面 🌐
- 基于Flask的友好Web界面
- 图形化查询，无需命令行
- 实时显示统计信息
- 响应式设计，支持手机访问

## 🚀 快速开始

### 安装依赖
```bash
cd weibo-hotsearch-analysis
pip install -r requirements.txt
```

### 导入示例数据
```bash
python quick_test.py
```

这会导入5条示例分析数据到数据库。

### 使用检索功能

#### 方法1: 命令行查询

```bash
# 查看所有日期
python test_search.py

# 或使用完整版
python search.py --list-dates

# 按日期查询
python search.py --date 2026-02-20

# 按关键字查询
python search.py --keyword "安全"

# 按分数范围查询
python search.py --min-score 80 --max-score 100

# 查看TOP 10高分创意
python search.py --top 10

# 查看最近10条分析
python search.py --recent 10

# 交互式查询
python search.py --interactive
```

#### 方法2: Web界面查询

```bash
python web_server.py
```

然后访问: http://127.0.0.1:5000

### 从数据库生成报告

```bash
# 生成TOP 10报告
python test_report3.py

# 或使用完整版
python generate_report_from_db.py --top 10

# 按日期生成
python generate_report_from_db.py --date 2026-02-20

# 按关键字生成
python generate_report_from_db.py --keyword "安全"
```

## 📂 文件结构

```
weibo-hotsearch-analysis/
├── db_manager.py              # 数据库管理核心模块 ✨新增
├── search.py                  # 命令行检索工具 ✨新增
├── web_server.py             # Web服务器 ✨新增
├── generate_report_from_db.py # 从数据库生成报告 ✨新增
├── run_analysis_with_db.py    # 支持数据库的分析流程 ✨新增
├── quick_test.py             # 快速测试/导入数据 ✨新增
├── test_search.py            # 检索功能测试 ✨新增
├── test_report3.py           # 报告生成测试 ✨新增
├── import_sample_data.py     # 示例数据导入 ✨新增
│
├── bin/
│   └── analyze.py             # 核心分析模块
│
└── output/
    ├── hot_search.db          # SQLite数据库 ✨新增
    ├── report_*.html          # 生成的报告
    └── *.json                 # 备份数据
```

## 💡 使用示例

### 示例1: 查询今天的分析

```bash
python search.py --date 2026-02-20
```

输出:
```
🔍 查询日期: 2026-02-20
======================================================================

📊 统计信息:
   总数: 3 | 优秀: 3 | 良好: 0 | 平均: 86.0

1. 🏆 [2026-02-20] 谷爱凌赌上职业生涯的一跳
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   📊 评分: 89分 (有趣度:72 + 有用度:17)
   💡 产品: 勇跃·心理突破训练平台
   ⚙️  核心功能:
      • VR模拟高压场景:利用VR技术复刻奥运赛场等高压环境
      • 生物反馈压力管理:通过心率监测实时调节心理状态
   👥 目标用户: 竞技运动员、极限运动爱好者
   🌟 独特价值: 将顶级运动员的心理训练方法平民化
```

### 示例2: 搜索包含"安全"的创意

```bash
python search.py --keyword "安全"
```

### 示例3: 查找80分以上的优秀创意

```bash
python search.py --min-score 80 --max-score 100
```

### 示例4: 交互式查询

```bash
python search.py --interactive
```

然后按提示选择查询方式。

## 🗄️ 数据库表结构

### hot_searches (热搜数据表)
```sql
CREATE TABLE hot_searches (
    id INTEGER PRIMARY KEY,
    crawl_date TEXT NOT NULL,      -- 抓取日期
    rank INTEGER NOT NULL,          -- 排名
    word TEXT NOT NULL,             -- 热搜词
    hot_rank INTEGER,               -- 热度值
    category TEXT,                  -- 分类
    description TEXT,               -- 描述
    created_at TIMESTAMP,
    UNIQUE(crawl_date, rank, word)
);
```

### analyses (分析结果表)
```sql
CREATE TABLE analyses (
    id INTEGER PRIMARY KEY,
    hot_search_id INTEGER NOT NULL,
    crawl_date TEXT NOT NULL,
    topic TEXT NOT NULL,            -- 话题
    event_timeline TEXT,            -- 事件脉络
    product_name TEXT,              -- 产品名称
    core_features TEXT,             -- 核心功能(JSON)
    target_users TEXT,              -- 目标用户
    unique_value TEXT,              -- 独特价值
    interestingness INTEGER,        -- 有趣度
    usefulness INTEGER,             -- 有用度
    total_score INTEGER,            -- 总分
    created_at TIMESTAMP,
    FOREIGN KEY (hot_search_id) REFERENCES hot_searches(id)
);
```

### reports (报告记录表)
```sql
CREATE TABLE reports (
    id INTEGER PRIMARY KEY,
    crawl_date TEXT NOT NULL,
    report_path TEXT,               -- 报告文件路径
    total_count INTEGER,            -- 总数
    excellent_count INTEGER,        -- 优秀数
    good_count INTEGER,             -- 良好数
    avg_score REAL,                 -- 平均分
    created_at TIMESTAMP
);
```

## 📊 查询API

### DatabaseManager类方法

```python
from db_manager import DatabaseManager

db = DatabaseManager()

# 按日期查询
results = db.search_by_date('2026-02-20')

# 按关键字查询
results = db.search_by_keyword('安全')

# 按日期范围+关键字查询
results = db.search_by_keyword('安全', ('2026-02-19', '2026-02-20'))

# 按分数范围查询
results = db.search_by_score_range(80, 100, limit=50)

# 获取所有日期
dates = db.get_all_dates()

# 获取统计信息
stats = db.get_statistics(date='2026-02-20')

# 获取最近的分析
results = db.get_recent_analyses(limit=10)

# 导出数据
db.export_to_json('output.json')
```

## 🌐 Web界面功能

访问 http://127.0.0.1:5000 后可以:

- 📅 **按日期查询**: 下拉选择日期
- 🔍 **按关键字查询**: 输入关键字，可选日期范围
- 📊 **按分数查询**: 设置最低/最高分
- 🏆 **高分创意**: 快速查看TOP N
- 🕒 **最近分析**: 查看最新数据

### 启动Web服务器

```bash
python web_server.py

# 或指定端口
python web_server.py --port 8080

# 或允许外部访问
python web_server.py --host 0.0.0.0
```

## 📝 工作流程

### 完整分析流程

```bash
# 1. 运行分析(自动保存到数据库)
python run_analysis_with_db.py

# 2. 查询数据
python search.py --interactive

# 3. 生成报告
python generate_report_from_db.py --date 2026-02-20

# 4. (可选) 启动Web界面
python web_server.py
```

### 快速测试

```bash
# 导入示例数据
python quick_test.py

# 测试查询
python test_search.py

# 生成报告
python test_report3.py
```

## 🔧 配置

### 修改数据库位置

默认: `output/hot_search.db`

修改方法:
```python
from db_manager import DatabaseManager

db = DatabaseManager('/path/to/your/database.db')
```

### 备份数据库

```bash
# 复制数据库文件
cp output/hot_search.db output/hot_search_backup.db

# 或导出为JSON
python search.py --export backup.json
```

## 🎯 最佳实践

1. **定期运行**: 每天运行分析，积累历史数据
2. **关注高分**: 定期查询80分以上创意
3. **关键字追踪**: 对感兴趣的领域进行关键字搜索
4. **对比分析**: 查看不同日期的评分趋势
5. **数据备份**: 定期备份数据库文件

## ⚡ 性能优化

- 已为常用查询字段建立索引
- 数据库支持百万级数据查询
- Web界面采用异步加载，响应迅速

## 🐛 故障排查

### 问题1: 数据库文件不存在
**解决**: 运行 `python quick_test.py` 导入示例数据

### 问题2: 查询结果为空
**解决**: 使用 `python search.py --list-dates` 检查数据库中的日期

### 问题3: 报告生成失败
**解决**: 确保数据库中有数据，检查日期格式是否正确(YYYY-MM-DD)

## 📞 技术支持

- 查看数据库: 使用SQLite工具打开 `output/hot_search.db`
- 查看日志: 检查Python脚本的输出信息
- 测试功能: 运行 `python db_manager.py` 测试数据库连接

---

**恭喜！您现在拥有一个完整的热搜创意分析数据库系统！** 🎉

所有分析结果永久保存，随时查询，随时生成报告！
