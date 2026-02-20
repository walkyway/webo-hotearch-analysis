# 微博热搜分析工具迁移到GitHub Actions计划

## 1. 技术可行性分析

### 可行性评估
- ✅ **技术栈兼容**：项目使用Python，GitHub Actions支持Python运行环境
- ✅ **API调用可行**：微博API和天行数据API均可在GitHub Actions中调用
- ✅ **Claude Agent SDK支持**：GitHub Actions可集成Claude Agent SDK进行AI分析
- ✅ **定时执行能力**：GitHub Actions支持cron表达式定时触发
- ✅ **输出存储**：可使用GitHub Artifacts存储分析报告

### 潜在挑战及解决方案
- **网络限制**：GitHub Actions服务器可能面临API访问限制 → 使用代理或增加重试机制
- **API密钥安全**：需要安全存储API密钥 → 使用GitHub Secrets
- **依赖管理**：确保依赖正确安装 → 使用requirements.txt和虚拟环境

## 2. 具体改造方案

### 2.1 项目结构调整
```
weibo-hotsearch-analysis/
├── .github/
│   └── workflows/
│       └── hotsearch-analysis.yml  # GitHub Actions工作流配置
├── src/
│   ├── __init__.py
│   ├── analyzer.py                # 核心分析模块
│   ├── weibo_api.py               # 微博API调用
│   ├── claude_client.py           # Claude Agent SDK客户端
│   └── report_generator.py        # 报告生成器
├── utils/
│   └── config.py                  # 配置管理
├── requirements.txt               # 依赖文件
└── README.md                      # 使用说明
```

### 2.2 核心代码改造

#### 1. 添加Claude Agent SDK集成
- 创建`claude_client.py`，使用Claude Agent SDK替代原有的prompt方式
- 实现话题背景搜索和AI分析功能

#### 2. 配置管理优化
- 创建`config.py`，支持从环境变量读取配置
- 实现参数验证和默认值处理

#### 3. 微博API调用优化
- 增强错误处理和重试机制
- 支持代理配置

#### 4. 报告生成增强
- 优化HTML模板
- 支持多种输出格式（可选）

### 2.3 GitHub Actions工作流配置

#### 工作流文件：`.github/workflows/hotsearch-analysis.yml`
```yaml
name: 微博热搜分析

on:
  schedule:
    - cron: '0 12 * * *'  # 每天中午12点执行
  workflow_dispatch:  # 手动触发

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置Python环境
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      
      - name: 安装依赖
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
      
      - name: 执行分析
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          TIANAPI_KEY: ${{ secrets.TIANAPI_KEY }}
          PROXY_URL: ${{ secrets.PROXY_URL }}  # 可选
        run: python src/analyzer.py
      
      - name: 上传分析报告
        uses: actions/upload-artifact@v4
        with:
          name: weibo-analysis-report
          path: output/
```

## 3. GitHub Secrets配置

### 必需配置项
| Secret名称 | 描述 | 获取方式 |
|------------|------|----------|
| `ANTHROPIC_API_KEY` | Claude API密钥，用于AI分析 | 在Anthropic官网注册获取 |
| `TIANAPI_KEY` | 天行数据API密钥（可选），用于获取热搜数据 | 在天行数据官网注册获取 |

### 可选配置项
| Secret名称 | 描述 | 获取方式 |
|------------|------|----------|
| `PROXY_URL` | 代理URL（可选），用于绕过网络限制 | 自行搭建或使用第三方代理服务 |

## 4. 部署和测试步骤

### 4.1 准备工作
1. **Fork或创建GitHub仓库**：将项目代码上传到GitHub
2. **配置GitHub Secrets**：在仓库设置中添加所需的Secrets
3. **安装依赖**：确保requirements.txt包含所有必要依赖

### 4.2 部署步骤
1. **创建工作流文件**：按照上述配置创建`.github/workflows/hotsearch-analysis.yml`
2. **测试运行**：手动触发工作流验证执行结果
3. **调整定时设置**：根据需求修改cron表达式

### 4.3 测试验证
1. **功能测试**：验证热搜抓取、AI分析、报告生成功能
2. **定时执行测试**：验证cron表达式设置是否正确
3. **错误处理测试**：模拟API失败场景，验证错误处理机制

### 4.4 监控和维护
1. **日志监控**：查看GitHub Actions执行日志
2. **报告存储**：通过Artifacts下载分析报告
3. **定期更新**：根据API变化及时更新代码

## 5. 预期输出

### 执行结果
- **分析报告**：HTML格式的热搜分析报告，包含产品创意评分
- **原始数据**：JSON格式的热搜原始数据
- **执行日志**：GitHub Actions执行过程的详细日志

### 报告内容
- 📊 统计概览（话题数、优秀/良好创意数、平均分）
- 🔥 每个热点的详细分析
  - 事件脉络
  - 产品创意（名称、功能、目标用户）
  - 评分详情（有趣度、有用度、总分）

## 6. 技术风险评估

### 低风险
- **代码兼容性**：项目代码结构清晰，改造难度低
- **依赖管理**：依赖项较少，安装稳定

### 中风险
- **API访问限制**：可能面临微博API访问频率限制
- **网络延迟**：GitHub Actions服务器与国内API的网络延迟

### 高风险
- **API密钥安全**：需要妥善管理API密钥
- **Claude API稳定性**：第三方API可能存在不稳定因素

## 7. 后续优化建议

1. **添加通知机制**：分析完成后通过邮件或Webhook通知
2. **实现数据持久化**：使用GitHub Pages或外部存储长期保存报告
3. **增加分析维度**：添加更多分析角度和评分维度
4. **优化性能**：并行处理多个热搜话题，提高分析速度
5. **添加监控告警**：当分析失败时及时告警

## 8. 总结

将微博热搜分析工具迁移到GitHub Actions是完全可行的，通过合理的改造和配置，可以实现定时自动执行、AI驱动分析和报告生成的完整流程。使用Claude Agent SDK可以获得更稳定的AI分析能力，而GitHub Secrets则确保了API密钥的安全存储。

该方案不仅解决了定时执行的需求，还提高了系统的可维护性和可靠性，为后续功能扩展打下了良好基础。