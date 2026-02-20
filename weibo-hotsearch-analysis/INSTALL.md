# 微博热搜产品创意分析 Skill - 快速开始指南

## 📋 概述

这是一个基于Claude Code的自动化工具，可以：
- 🔥 自动抓取微博热搜榜单
- 🔍 智能搜索话题背景信息
- 🤖 AI驱动的产品创意提取
- 📊 生成精美的HTML可视化报告

## 🚀 快速开始

### 1. 安装依赖

```bash
cd weibo-hotsearch-analysis
pip install -r requirements.txt
```

### 2. 测试功能

```bash
python test_skill.py
```

测试通过后会生成一个示例HTML报告。

### 3. 运行完整分析

```bash
python weibo_hotsearch_analysis.py
```

## 📂 项目结构

```
weibo-hotsearch-analysis/
├── skill.md                      # Skill元数据配置
├── README.md                     # 详细说明文档
├── INSTALL.md                    # 本文件 - 快速开始指南
├── requirements.txt              # Python依赖
│
├── weibo_hotsearch_analysis.py   # 主执行脚本
├── generate_report.py            # HTML报告生成器
├── test_skill.py                 # 功能测试脚本
│
├── bin/
│   ├── analyze.py               # 核心分析模块
│   └── analyze.sh               # Bash入口脚本
│
└── output/                       # 输出目录（自动创建）
    ├── hot_search_raw.json      # 原始热搜数据
    ├── analysis_requests.json   # AI分析请求
    ├── analysis_results.json    # AI分析结果
    ├── test_report.html         # 测试报告
    └── weibo_hot_analysis_*.html # 最终报告
```

## 🎯 使用场景

### 场景1: 产品经理寻找灵感

定期运行分析，从热点话题中挖掘产品创意，了解用户需求和兴趣点。

### 场景2: 创业者洞察市场

通过热搜分析了解当前热点，发现潜在的创业机会和市场空白。

### 场景3: 内容创作者选题

分析热门话题，为内容创作提供选题参考和创作灵感。

## 📊 输出报告说明

HTML报告包含以下内容：

### 统计概览
- 分析话题总数
- 优秀创意数量（>80分）
- 良好创意数量（60-80分）
- 平均评分

### 每个热点的详细分析

#### 1. 事件脉络
- 150-250字的事件经过描述
- 清晰的时间线和发展脉络

#### 2. 产品创意
- **产品名称**：简洁有力，体现核心价值
- **核心功能**：3-5个主要功能点
- **目标用户**：用户画像和使用场景
- **独特价值**：产品的竞争优势

#### 3. 评分详情
- **有趣度**（80%权重）：趣味性、新颖性、传播潜力
- **有用度**（20%权重）：实用价值、市场需求、商业潜力
- **总分**（100分）：综合评分

### 分级展示
- 🏆 **优秀**（绿色，≥80分）：TOP级创意，值得重点关注
- ✨ **良好**（蓝色，60-79分）：有潜力的创意
- 📝 **一般**（橙色，<60分）：需要进一步思考

## 🔧 配置选项

### 修改分析话题数量

编辑 `weibo_hotsearch_analysis.py`:

```python
# 将MAX_ANALYZE改为想要的数量
MAX_ANALYZE = 10  # 默认分析前10个
```

### 使用真实热搜数据

脚本会自动尝试从微博API获取数据。如果失败，会使用内置的模拟数据。

要强制使用模拟数据：
```python
from analyze import fetch_weibo_hot_search
hot_searches = fetch_weibo_hot_search(use_mock=True)
```

### 自定义评分权重

编辑 `weibo_hotsearch_analysis.py` 中的 `analyze_topic_with_ai` 函数，修改prompt中的权重说明。

## 🐛 常见问题

### Q1: 为什么获取不到真实热搜数据？

**A:** 微博API可能有反爬限制，脚本会自动使用模拟数据。模拟数据包含了10个典型的热点话题，足以演示完整功能。

### Q2: 如何在Claude Code中作为Skill使用？

**A:** 将整个 `weibo-hotsearch-analysis` 文件夹放到Claude Code的skills目录中，然后使用命令：
```
/weibo-hotsearch-analysis
```

### Q3: 报告的样式可以修改吗？

**A:** 可以！编辑 `generate_report.py` 中的HTML模板和CSS样式部分。

### Q4: 如何添加自己的热搜数据源？

**A:** 在 `bin/analyze.py` 中修改 `fetch_weibo_hot_search` 函数，添加你自己的数据源API。

## 📝 示例工作流

```bash
# 1. 测试环境
python test_skill.py

# 2. 查看测试报告
# 打开 output/test_report.html

# 3. 运行完整分析
python weibo_hotsearch_analysis.py

# 4. 查看原始数据
cat output/hot_search_raw.json

# 5. 生成最终报告（如果有分析结果）
python generate_report.py
```

## 🎨 报告特色

- 🌈 渐变色设计，视觉效果出色
- 📱 响应式布局，支持移动端
- 🏆 智能分级，优秀创意突出显示
- 📊 数据可视化，一目了然
- 🎯 结构清晰，便于决策参考

## 💡 最佳实践

1. **定期运行**：建议每天或每周运行一次，跟踪热点变化
2. **关注高分**：重点查看80分以上的优秀创意
3. **交叉验证**：结合多个热点寻找共性和趋势
4. **记录灵感**：将好的创意记录下来，建立创意库

## 🔄 更新日志

### v1.0.0 (2025-02-20)
- ✅ 初始版本发布
- ✅ 支持微博热搜抓取
- ✅ AI驱动的产品创意分析
- ✅ HTML可视化报告生成
- ✅ 模拟数据后备方案

## 📧 技术支持

如有问题或建议，请：
1. 查看README.md了解更多详情
2. 运行test_skill.py检查环境配置
3. 检查output目录中的日志文件

---

**享受使用！** 🎉

从热点中发现创意，用创意改变世界。
