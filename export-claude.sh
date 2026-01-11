#!/bin/bash
#
# Claudeの会話履歴をMarkdownに変換するヘルパースクリプト
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 引数が指定されていない場合は使用方法を表示
if [ $# -eq 0 ]; then
    echo "使用方法: $0 <claude_conversations.json> [--mode per_month|per_chat] [-o output_dir]"
    echo ""
    echo "例:"
    echo "  $0 claude_conversations.json"
    echo "  $0 claude_conversations.json --mode per_chat -o output"
    exit 1
fi

# export.shを呼び出す
"${SCRIPT_DIR}/export.sh" "$@" --service claude
