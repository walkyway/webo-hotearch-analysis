#!/bin/bash
# 微博热搜产品创意分析入口脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${SCRIPT_DIR}/../output"
mkdir -p "$OUTPUT_DIR"

echo "🔥 微博热搜产品创意分析工具"
echo "================================"
echo ""

# 步骤1: 抓取微博热搜
echo "📡 步骤 1/4: 抓取微博热搜榜单..."
python3 "${SCRIPT_DIR}/analyze.py" > "${OUTPUT_DIR}/hot_search.json"

if [ ! -s "${OUTPUT_DIR}/hot_search.json" ]; then
    echo "❌ 错误: 无法获取热搜数据"
    exit 1
fi

echo "✅ 热搜数据已保存到: ${OUTPUT_DIR}/hot_search.json"

# 步骤2: 分析热搜话题
echo ""
echo "🔍 步骤 2/4: 分析热搜话题并提取产品创意..."

# 读取热搜数据
HOT_DATA=$(cat "${OUTPUT_DIR}/hot_search.json")

# 使用jq处理每个热搜（如果jq不可用，使用Python）
if command -v jq &> /dev/null; then
    echo "$HOT_DATA" | jq -r '.[].word' > "${OUTPUT_DIR}/topics.txt"
else
    python3 -c "import json, sys; data = json.load(sys.stdin); print('\n'.join([item['word'] for item in data]))" < "${OUTPUT_DIR}/hot_search.json" > "${OUTPUT_DIR}/topics.txt"
fi

TOPIC_COUNT=$(wc -l < "${OUTPUT_DIR}/topics.txt")
echo "📋 共 ${TOPIC_COUNT} 个话题待分析"

# 步骤3: 生成分析结果
echo ""
echo "💡 步骤 3/4: 生成产品创意分析..."

# 这里会通过Claude Code环境调用AI分析
# 输出需要分析的提示信息
echo "请对以下话题进行分析（需要web search和AI分析）:"
head -10 "${OUTPUT_DIR}/topics.txt"

# 步骤4: 生成HTML报告
echo ""
echo "📊 步骤 4/4: 生成HTML分析报告..."
# 这部分会在获得分析结果后执行

echo ""
echo "✅ 分析完成!"
echo "📁 输出目录: ${OUTPUT_DIR}"
