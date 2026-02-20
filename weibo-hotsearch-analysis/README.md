# 微博热搜产品创意分析 Skill

自动抓取微博热搜榜单，使用AI分析并提取产品创意，生成可视化HTML报告。

## 功能特性

✅ 自动抓取微博热搜榜单（前50条）
✅ 智能搜索话题背景信息
✅ AI驱动的产品创意提取
✅ 多维度评分系统（有趣度80% + 有用度20%）
✅ 精美的HTML可视化报告
✅ 自动分级展示（优秀/良好/一般）

## 安装要求

```bash
# Python依赖
pip install requests

# 或使用requirements.txt
pip install -r requirements.txt
```

## 使用方法

### 方法1: 作为Claude Code Skill使用

在Claude Code中运行：

```
/weibo-hotsearch-analysis
```

Skill会自动：
1. 抓取最新的微博热搜
2. 为每个话题生成分析任务
3. 使用Web Search和AI进行分析
4. 生成HTML报告

### 方法2: 直接运行脚本

```bash
# 完整流程（推荐）
python weibo_hotsearch_analysis.py

# 仅生成HTML报告（需要先有分析结果）
python generate_report.py
```

## 输出文件

所有输出文件保存在 `output/` 目录：

- `hot_search_raw.json` - 原始热搜数据
- `analysis_requests.json` - AI分析请求
- `analysis_results.json` - AI分析结果
- `weibo_hot_analysis_YYYYMMDD_HHMMSS.html` - 最终HTML报告

## 评分标准

### 有趣度（80分权重）
- **趣味性**（25分）：话题是否有趣、好玩
- **新颖性**（25分）：是否有创新点、突破常规
- **传播潜力**（15分）：是否容易在社交媒体传播
- **情感共鸣**（15分）：是否能引发用户情感共鸣

### 有用度（20分权重）
- **实用价值**（8分）：是否解决实际问题
- **市场需求**（7分）：是否有明确的用户需求
- **商业潜力**（5分）：是否具有变现可能

### 分级标准
- **优秀**：总分 ≥ 80分
- **良好**：60分 ≤ 总分 < 80分
- **一般**：总分 < 60分

## 工作流程

```
1. 抓取热搜
   ↓
2. Web Search背景信息
   ↓
3. AI分析提取创意
   ↓
4. 生成HTML报告
```

## 技术架构

- **数据抓取**：使用requests调用微博API
- **背景搜索**：集成Web Search工具
- **AI分析**：Claude Sonnet 4.5
- **报告生成**：Python + Jinja2风格模板

## 文件结构

```
weibo-hotsearch-analysis/
├── skill.md                    # Skill配置文件
├── README.md                   # 使用说明
├── requirements.txt            # Python依赖
├── weibo_hotsearch_analysis.py # 主执行脚本
├── generate_report.py          # HTML报告生成器
├── bin/
│   ├── analyze.py             # 核心分析模块
│   └── analyze.sh             # Bash入口脚本
└── output/                     # 输出目录
    ├── hot_search_raw.json
    ├── analysis_requests.json
    ├── analysis_results.json
    └── weibo_hot_analysis_*.html
```

## 示例输出

HTML报告包含：
- 📊 统计概览（话题数、优秀/良好创意数、平均分）
- 🔥 每个热点的详细分析
  - 事件脉络
  - 产品创意（名称、功能、目标用户）
  - 评分详情（有趣度、有用度、总分）

## 常见问题

**Q: 为什么有些话题没有分析结果？**
A: 可能是API请求失败或分析超时，可以重新运行脚本。

**Q: 可以修改评分权重吗？**
A: 可以，在 `weibo_hotsearch_analysis.py` 中修改 `analyze_topic_with_ai` 函数的prompt。

**Q: 如何增加分析的话题数量？**
A: 修改 `weibo_hotsearch_analysis.py` 中的 `MAX_ANALYZE` 常量。

**Q: 报告样式可以自定义吗？**
A: 可以，修改 `generate_report.py` 中的HTML模板和CSS样式。

## 开发者

Created with Claude Code Skill Creator

## 许可证

MIT License
