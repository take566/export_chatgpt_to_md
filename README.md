# export_chatgpt_to_md

ChatGPTとClaudeの会話履歴をPythonでMarkdownに一括変換し、ローカルで全文検索できる知識資産にします。月単位/会話単位で出力できます。

## 特徴

- ChatGPTの**公式データエクスポート**で取得できる `conversations.json` を、**UTF-8のMarkdownに一括変換**
- **Claudeの会話履歴にも対応**（JSON形式でエクスポートしたデータを変換可能）
- **外部API不要・追加ライブラリ不要・ローカル完結**（requestsライブラリが必要な場合があります）
- **デフォルトで`obsidian`ディレクトリに出力**（ObsidianなどのMarkdownベースのノートアプリで直接使用可能）
- 2つの出力モードに対応：
  - `per_month`：**月ごと（YYYY-MM）**に会話を束ねて出力（まずはこれがおすすめ）
  - `per_chat`：**会話ごと**に1ファイルで出力（会話単位で管理したい人向け）

## 前提条件

- Python 3.x が動くこと（Windowsは `py` コマンドでもOK）
- ChatGPT公式エクスポートZIPを解凍して `conversations.json` を用意できること（ChatGPTを使用する場合）
- Claudeの会話履歴をJSON形式でエクスポートできること（Claudeを使用する場合）

## セットアップ

1. このリポジトリをクローンまたはダウンロードします

```bash
cd export_chatgpt_to_md
```

2. ChatGPTからデータをエクスポートする

ChatGPTの設定から **Export data** を実行 → メールのリンクからZIPをダウンロード → 解凍します。  
解凍後、`conversations.json` ファイルを取得してください。

エクスポート手順（2026/01/04時点）:
1. ChatGPTの設定画面を開く
2. データコントロールをクリック
3. "データをエクスポートする"項目の"エクスポートする"ボタンをクリック
4. 画面に表示される内容を確認し、"エクスポートを確認"ボタンをクリック
5. 数分〜数時間後に登録メールアドレスにエクスポート完了した旨のメールが届く
6. メール内の"データエクスポートのダウンロード"をクリックしてZIPファイルをダウンロード

## 使い方

### シェルスクリプトを使用する場合（推奨）

シェルスクリプトを使用すると、より簡単に実行できます。

#### ChatGPTの会話履歴を変換する場合

```bash
# 月ごとに出力（デフォルト: obsidianディレクトリに出力）
./export-chatgpt.sh conversations.json

# チャットごとに出力（カスタム出力ディレクトリを指定する場合）
./export-chatgpt.sh conversations.json --mode per_chat -o custom_output
```

#### Claudeの会話履歴を変換する場合

**重要**: Claude APIには会話履歴を直接取得するエンドポイントがないため、ClaudeのWebインターフェースから会話履歴をエクスポートしてJSONファイルとして保存する必要があります。

```bash
# 月ごとに出力（デフォルト: obsidianディレクトリに出力）
./export-claude.sh claude_conversations.json

# チャットごとに出力（カスタム出力ディレクトリを指定する場合）
./export-claude.sh claude_conversations.json --mode per_chat -o custom_output
```

#### 汎用スクリプトを使用する場合

```bash
# サービスを明示的に指定（デフォルト: obsidianディレクトリに出力）
./export.sh conversations.json --service chatgpt --mode per_month
./export.sh claude_conversations.json --service claude --mode per_chat

# カスタム出力ディレクトリを指定する場合
./export.sh conversations.json --service chatgpt --mode per_month -o custom_output
```

### Pythonスクリプトを直接実行する場合

#### ChatGPTの会話履歴を変換する場合

##### 月ごと（YYYY-MM）に会話をまとめて出力する場合

```bash
# デフォルト: obsidianディレクトリに出力
python export_chatgpt_to_md.py conversations.json --service chatgpt --mode per_month

# カスタム出力ディレクトリを指定する場合
python export_chatgpt_to_md.py conversations.json --service chatgpt --mode per_month -o custom_output
```

または、実行可能にした場合：

```bash
# デフォルト: obsidianディレクトリに出力
./export_chatgpt_to_md.py conversations.json --service chatgpt --mode per_month
```

##### チャットごとに1ファイルで出力する場合

```bash
# デフォルト: obsidianディレクトリに出力
python export_chatgpt_to_md.py conversations.json --service chatgpt --mode per_chat

# カスタム出力ディレクトリを指定する場合
python export_chatgpt_to_md.py conversations.json --service chatgpt --mode per_chat -o custom_output
```

#### Claudeの会話履歴を変換する場合

**重要**: Claude APIには会話履歴を直接取得するエンドポイントがないため、ClaudeのWebインターフェースから会話履歴をエクスポートしてJSONファイルとして保存する必要があります。

##### 月ごと（YYYY-MM）に会話をまとめて出力する場合

```bash
# デフォルト: obsidianディレクトリに出力
python export_chatgpt_to_md.py claude_conversations.json --service claude --mode per_month

# カスタム出力ディレクトリを指定する場合
python export_chatgpt_to_md.py claude_conversations.json --service claude --mode per_month -o custom_output
```

##### チャットごとに1ファイルで出力する場合

```bash
# デフォルト: obsidianディレクトリに出力
python export_chatgpt_to_md.py claude_conversations.json --service claude --mode per_chat

# カスタム出力ディレクトリを指定する場合
python export_chatgpt_to_md.py claude_conversations.json --service claude --mode per_chat -o custom_output
```

### Claudeの会話履歴のエクスポート方法

ClaudeのWebインターフェースから会話履歴をエクスポートする方法：

1. ClaudeのWebサイト（https://claude.ai）にログイン
2. ブラウザの開発者ツール（F12）を開く
3. Networkタブを開く
4. 会話履歴ページを開く
5. APIリクエストを確認して、会話履歴のJSONデータを取得
6. JSONデータをファイルとして保存

または、ブラウザ拡張機能やスクリプトを使用して会話履歴をエクスポートすることもできます。

### Windowsで `python` が通らない場合

Windowsでは、PowerShellまたはコマンドプロンプトで以下のように実行してください。

**ChatGPT - 月ごと（YYYY-MM）**

```powershell
# デフォルト: obsidianディレクトリに出力
py .\export_chatgpt_to_md.py .\conversations.json --service chatgpt --mode per_month

# カスタム出力ディレクトリを指定する場合
py .\export_chatgpt_to_md.py .\conversations.json --service chatgpt --mode per_month -o .\custom_output
```

または、シェルスクリプトを使用する場合（Git BashやWSLを使用）：

```bash
# デフォルト: obsidianディレクトリに出力
./export-chatgpt.sh conversations.json
```

**ChatGPT - チャットごと**

```powershell
# デフォルト: obsidianディレクトリに出力
py .\export_chatgpt_to_md.py .\conversations.json --service chatgpt --mode per_chat
```

**Claude - 月ごと（YYYY-MM）**

```powershell
# デフォルト: obsidianディレクトリに出力
py .\export_chatgpt_to_md.py .\claude_conversations.json --service claude --mode per_month
```

**Claude - チャットごと**

```powershell
# デフォルト: obsidianディレクトリに出力
py .\export_chatgpt_to_md.py .\claude_conversations.json --service claude --mode per_chat
```

## 出力例

### per_monthの場合

`--mode per_month` の場合、月単位のファイルができます（デフォルト出力先: `obsidian`ディレクトリ）。

**ChatGPTの場合:**
```
obsidian/
  2025-12_chatgpt_bundle.md
  2026-01_chatgpt_bundle.md
  ...
```

**Claudeの場合:**
```
obsidian/
  2025-12_claude_bundle.md
  2026-01_claude_bundle.md
  ...
```

各ファイルは「会話ごとの区切り」で並び、先頭にメタ情報が入ります。

### per_chatの場合

チャット履歴ごとに1ファイル出力します（デフォルト出力先: `obsidian`ディレクトリ）。

```
obsidian/
  20260103_Chatタイトル_ab12cd34.md
  20251230_他のChatタイトル_ef56gh78.md
  ...
```

ファイル名は **作成日 + タイトル + 会話ID（短縮）** をベースにしています。

## 出力フォーマット

出力されるMarkdownファイルは以下のような形式です：

```markdown
---
title: "Chatタイトル"
chatgpt_conversation_id: "69572cd5-a958-8323-b69b-ce6d9b9d5793"
created_utc: 2026-01-02T02:26:30.598524+00:00
updated_utc: 2026-01-02T02:38:12.935301+00:00
---
# Chatタイトル
- Created (UTC): 2026-01-02T02:26:30.598524+00:00
- Updated (UTC): 2026-01-02T02:38:12.935301+00:00

---

## User
*Time (UTC): 2026-01-02T02:26:29.056000+00:00*
...(ユーザが発言投稿した内容)

## Assistant
*Time (UTC): 2026-01-02T02:26:30.462902+00:00*
...(ChatGPTの応答内容)

以下続く...
```

## 注意事項

⚠️ **重要な注意事項**

ChatGPTやClaudeの履歴には、次のようなものが混ざりがちです。

- 個人情報（メール、住所、氏名）
- 仕事の機密（仕様、顧客情報、未公開の計画）
- APIキーやトークンの断片

ファイル化すると「扱いやすくなる」分、多くの人と共有したりする際には注意してください。

### Claudeの会話履歴について

- Claude APIには会話履歴を直接取得するエンドポイントがないため、ClaudeのWebインターフェースから会話履歴をエクスポートする必要があります
- 会話履歴のJSON形式は、ClaudeのWebインターフェースの実装によって異なる場合があります
- 会話履歴のエクスポート方法が不明な場合は、ブラウザの開発者ツールを使用してAPIリクエストを確認してください

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 参考

このスクリプトは以下の記事を参考に実装しました：

- [ChatGPT履歴をMarkdown化して知識資産とする方法](https://zenn.dev/pwrengineer/articles/export_chatgpt_to_md)
