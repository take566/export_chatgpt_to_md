#!/usr/bin/env python3
"""
ChatGPTとClaudeの会話履歴をMarkdownに一括変換するスクリプト
"""
import json
import argparse
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


def traverse_conversation_tree(
    conversations: Dict[str, Any],
    conversation_id: str,
    current_node_id: str,
    messages: List[Dict[str, Any]]
) -> None:
    """
    会話のツリー構造を再帰的に走査して、メッセージを時系列順に収集する
    """
    if current_node_id not in conversations[conversation_id]["mapping"]:
        return
    
    current_node = conversations[conversation_id]["mapping"][current_node_id]
    
    # 親ノードがあれば先に処理（時系列順のため）
    if current_node.get("parent"):
        parent_id = current_node["parent"]
        traverse_conversation_tree(conversations, conversation_id, parent_id, messages)
    
    # 現在のノードのメッセージを追加
    if current_node.get("message"):
        message = current_node["message"]
        # userまたはassistantのメッセージのみを追加
        if message.get("author", {}).get("role") in ["user", "assistant"]:
            messages.append({
                "role": message["author"]["role"],
                "content": message.get("content", {}).get("parts", [""])[0] if message.get("content") else "",
                "create_time": message.get("create_time")
            })


def extract_conversation_messages(
    conversations: Dict[str, Any],
    conversation_id: str,
    service: str = "chatgpt"
) -> List[Dict[str, Any]]:
    """
    会話IDからメッセージのリストを時系列順に抽出する
    """
    if service == "claude":
        # Claudeの会話データ構造を処理
        conversation = conversations[conversation_id]
        messages = []
        
        # Claudeの会話データは通常、messages配列に直接含まれている
        if "messages" in conversation:
            for msg in conversation["messages"]:
                role = msg.get("role", "")
                content = msg.get("content", "")
                
                # contentが配列の場合は最初のテキストを取得
                if isinstance(content, list):
                    text_content = ""
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            text_content += block.get("text", "")
                        elif isinstance(block, str):
                            text_content += block
                    content = text_content
                elif isinstance(content, dict):
                    # contentが辞書の場合はtextフィールドを取得
                    content = content.get("text", str(content))
                
                messages.append({
                    "role": role,
                    "content": content,
                    "create_time": msg.get("created_at") or msg.get("timestamp")
                })
        elif "conversation" in conversation:
            # ネストされたconversationオブジェクトの場合
            conv_data = conversation["conversation"]
            if "messages" in conv_data:
                for msg in conv_data["messages"]:
                    role = msg.get("role", "")
                    content = msg.get("content", "")
                    if isinstance(content, list):
                        text_content = ""
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                text_content += block.get("text", "")
                            elif isinstance(block, str):
                                text_content += block
                        content = text_content
                    messages.append({
                        "role": role,
                        "content": content,
                        "create_time": msg.get("created_at") or msg.get("timestamp")
                    })
        return messages
    else:
        # ChatGPTの会話データ構造を処理
        conversation = conversations[conversation_id]
        messages = []
        
        # current_nodeから会話チェーンを復元
        if conversation.get("current_node"):
            current_node_id = conversation["current_node"]
            traverse_conversation_tree(conversations, conversation_id, current_node_id, messages)
        
        return messages


def format_markdown_content(
    title: str,
    conversation_id: str,
    created_utc: str,
    updated_utc: str,
    messages: List[Dict[str, Any]],
    service: str = "chatgpt"
) -> str:
    """
    会話をMarkdown形式に整形する
    """
    lines = []
    
    # フロントマター
    lines.append("---")
    lines.append(f'title: "{title}"')
    if service == "chatgpt":
        lines.append(f'chatgpt_conversation_id: "{conversation_id}"')
    else:
        lines.append(f'claude_conversation_id: "{conversation_id}"')
    lines.append(f"created_utc: {created_utc}")
    lines.append(f"updated_utc: {updated_utc}")
    lines.append("---")
    lines.append("")
    
    # タイトルとメタ情報
    lines.append(f"# {title}")
    lines.append(f"- Created (UTC): {created_utc}")
    lines.append(f"- Updated (UTC): {updated_utc}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # メッセージ
    for msg in messages:
        role = msg["role"].capitalize()
        content = msg["content"]
        create_time = msg.get("create_time")
        
        lines.append(f"## {role}")
        if create_time:
            if isinstance(create_time, (int, float)):
                timestamp = datetime.fromtimestamp(create_time).isoformat() + "+00:00"
            else:
                timestamp = create_time
            lines.append(f"*Time (UTC): {timestamp}*")
        lines.append("")
        lines.append(content)
        lines.append("")
    
    return "\n".join(lines)


def sanitize_filename(filename: str) -> str:
    """
    ファイル名に使用できない文字を置換する
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    # 長すぎるファイル名を短縮
    if len(filename) > 200:
        filename = filename[:200]
    return filename


def export_per_month(
    conversations: Dict[str, Any],
    output_dir: Path,
    service: str = "chatgpt"
) -> None:
    """
    月ごと（YYYY-MM）に会話をまとめて出力する
    """
    # 月ごとに会話をグループ化
    monthly_conversations: Dict[str, List[tuple]] = {}
    
    for conv_id, conv_data in conversations.items():
        # created_utcまたはupdated_utcから月を取得
        created_utc = conv_data.get("create_time") or conv_data.get("created") or conv_data.get("created_at")
        if created_utc:
            if isinstance(created_utc, str):
                # ISO形式の文字列の場合
                try:
                    dt = datetime.fromisoformat(created_utc.replace("Z", "+00:00"))
                except:
                    dt = datetime.now()
            else:
                dt = datetime.fromtimestamp(created_utc)
            month_key = dt.strftime("%Y-%m")
            if month_key not in monthly_conversations:
                monthly_conversations[month_key] = []
            monthly_conversations[month_key].append((conv_id, conv_data))
    
    # 月ごとにファイルを生成
    service_prefix = "claude" if service == "claude" else "chatgpt"
    for month_key in sorted(monthly_conversations.keys()):
        output_file = output_dir / f"{month_key}_{service_prefix}_bundle.md"
        
        with open(output_file, "w", encoding="utf-8") as f:
            for conv_id, conv_data in monthly_conversations[month_key]:
                title = conv_data.get("title", "Untitled")
                created_utc = conv_data.get("create_time") or conv_data.get("created") or conv_data.get("created_at")
                updated_utc = conv_data.get("update_time") or conv_data.get("updated") or conv_data.get("updated_at") or created_utc
                
                # タイムスタンプをISO形式に変換
                if created_utc:
                    if isinstance(created_utc, str):
                        created_str = created_utc
                    else:
                        created_str = datetime.fromtimestamp(created_utc).isoformat() + "+00:00"
                else:
                    created_str = ""
                
                if updated_utc:
                    if isinstance(updated_utc, str):
                        updated_str = updated_utc
                    else:
                        updated_str = datetime.fromtimestamp(updated_utc).isoformat() + "+00:00"
                else:
                    updated_str = created_str
                
                messages = extract_conversation_messages(conversations, conv_id, service)
                
                content = format_markdown_content(
                    title, conv_id, created_str, updated_str, messages, service
                )
                
                f.write(content)
                f.write("\n\n")
                f.write("=" * 80)
                f.write("\n\n")
        
        print(f"Generated: {output_file}")


def export_per_chat(
    conversations: Dict[str, Any],
    output_dir: Path,
    service: str = "chatgpt"
) -> None:
    """
    会話ごとに1ファイルで出力する
    """
    for conv_id, conv_data in conversations.items():
        title = conv_data.get("title", "Untitled")
        created_utc = conv_data.get("create_time") or conv_data.get("created") or conv_data.get("created_at")
        updated_utc = conv_data.get("update_time") or conv_data.get("updated") or conv_data.get("updated_at") or created_utc
        
        # タイムスタンプをISO形式に変換
        if created_utc:
            if isinstance(created_utc, str):
                try:
                    dt = datetime.fromisoformat(created_utc.replace("Z", "+00:00"))
                    created_str = created_utc
                    created_date = dt.strftime("%Y%m%d")
                except:
                    created_str = ""
                    created_date = "00000000"
            else:
                created_str = datetime.fromtimestamp(created_utc).isoformat() + "+00:00"
                created_date = datetime.fromtimestamp(created_utc).strftime("%Y%m%d")
        else:
            created_str = ""
            created_date = "00000000"
        
        if updated_utc:
            if isinstance(updated_utc, str):
                updated_str = updated_utc
            else:
                updated_str = datetime.fromtimestamp(updated_utc).isoformat() + "+00:00"
        else:
            updated_str = created_str
        
        messages = extract_conversation_messages(conversations, conv_id, service)
        
        content = format_markdown_content(
            title, conv_id, created_str, updated_str, messages, service
        )
        
        # ファイル名を生成（作成日_タイトル_会話ID短縮版）
        short_id = conv_id[:8] if len(conv_id) >= 8 else conv_id
        safe_title = sanitize_filename(title)
        filename = f"{created_date}_{safe_title}_{short_id}.md"
        
        output_file = output_dir / filename
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"Generated: {output_file}")


def fetch_claude_conversations(api_key: str) -> Dict[str, Any]:
    """
    Claude APIを使用して会話履歴を取得する
    注意: Claude APIには会話履歴を直接取得するエンドポイントがないため、
    この関数はプレースホルダーです。実際の実装には、ClaudeのWebインターフェースの
    APIエンドポイントを使用する必要があります。
    """
    print("警告: Claude APIには会話履歴を直接取得するエンドポイントがありません。")
    print("ClaudeのWebインターフェースから会話履歴をエクスポートしてJSONファイルとして保存してください。")
    return {}


def main():
    parser = argparse.ArgumentParser(
        description="ChatGPTとClaudeの会話履歴をMarkdownに一括変換"
    )
    parser.add_argument(
        "input_file",
        type=str,
        nargs="?",
        help="入力ファイル（conversations.json）のパス（Claudeの場合はオプション）"
    )
    parser.add_argument(
        "--service",
        type=str,
        choices=["chatgpt", "claude"],
        default="chatgpt",
        help="サービス: chatgptまたはclaude（デフォルト: chatgpt）"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["per_month", "per_chat"],
        default="per_month",
        help="出力モード: per_month（月ごと）またはper_chat（会話ごと）"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="obsidian",
        help="出力ディレクトリ（デフォルト: obsidian）"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="Claude APIキー（Claudeを使用する場合、現在は未使用）"
    )
    
    args = parser.parse_args()
    
    service = args.service
    
    # 出力ディレクトリの作成
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # サービスに応じてデータを取得
    if service == "claude":
        if args.input_file:
            # JSONファイルから読み込む
            input_path = Path(args.input_file)
            if not input_path.exists():
                print(f"エラー: 入力ファイルが見つかりません: {input_path}")
                return 1
            
            print(f"読み込み中: {input_path}")
            try:
                with open(input_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError as e:
                print(f"エラー: JSONの解析に失敗しました: {e}")
                return 1
            except Exception as e:
                print(f"エラー: ファイルの読み込みに失敗しました: {e}")
                return 1
        else:
            # APIから取得を試みる（現在は未実装）
            if args.api_key:
                data = fetch_claude_conversations(args.api_key)
            else:
                print("エラー: Claudeを使用する場合は、入力ファイルを指定するか、--api-keyを指定してください。")
                print("注意: Claude APIには会話履歴を直接取得するエンドポイントがないため、")
                print("ClaudeのWebインターフェースから会話履歴をエクスポートしてJSONファイルとして保存してください。")
                return 1
        
        # Claudeの会話データ構造を処理
        if isinstance(data, list):
            # 配列の場合は、各要素を会話として扱う
            conversations = {str(i): conv for i, conv in enumerate(data)}
        elif isinstance(data, dict):
            if "conversations" in data:
                conversations = data["conversations"]
            elif "data" in data:
                conversations = data["data"]
            else:
                conversations = data
        else:
            print("エラー: 無効なJSON形式です")
            return 1
    else:
        # ChatGPTの場合
        if not args.input_file:
            print("エラー: 入力ファイルを指定してください。")
            return 1
        
        input_path = Path(args.input_file)
        if not input_path.exists():
            print(f"エラー: 入力ファイルが見つかりません: {input_path}")
            return 1
        
        # JSONファイルの読み込み
        print(f"読み込み中: {input_path}")
        try:
            with open(input_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"エラー: JSONの解析に失敗しました: {e}")
            return 1
        except Exception as e:
            print(f"エラー: ファイルの読み込みに失敗しました: {e}")
            return 1
        
        # conversations.jsonの構造に応じてデータを取得
        if "conversations" in data:
            conversations = data["conversations"]
        elif isinstance(data, dict):
            # conversationsキーがない場合は、データ全体を会話として扱う
            conversations = data
        else:
            print("エラー: 無効なJSON形式です")
            return 1
    
    print(f"会話数: {len(conversations)}")
    
    # モードに応じて出力
    if args.mode == "per_month":
        print(f"モード: 月ごと（per_month）")
        export_per_month(conversations, output_dir, service)
    elif args.mode == "per_chat":
        print(f"モード: 会話ごと（per_chat）")
        export_per_chat(conversations, output_dir, service)
    
    print("変換完了！")
    return 0


if __name__ == "__main__":
    exit(main())
