#!/bin/bash
#
# ChatGPTとClaudeの会話履歴をMarkdownに変換するシェルスクリプト
#

# スクリプトのディレクトリを取得
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="${SCRIPT_DIR}/export_chatgpt_to_md.py"

# Pythonスクリプトが存在するか確認
if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "エラー: Pythonスクリプトが見つかりません: $PYTHON_SCRIPT"
    exit 1
fi

# Python3が利用可能か確認
if ! command -v python3 &> /dev/null; then
    echo "エラー: python3が見つかりません。Python 3.xをインストールしてください。"
    exit 1
fi

# 引数をそのままPythonスクリプトに渡す
python3 "$PYTHON_SCRIPT" "$@"
