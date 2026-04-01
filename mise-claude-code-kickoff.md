# Mise — Claude Code 初回セットアップ指示

## 使い方

以下の手順で Claude Code にプロジェクトを開始させてください。

---

### Step 1: プロジェクトディレクトリを作成

ターミナルで以下を実行:

```bash
mkdir mise && cd mise
```

---

### Step 2: Claude Code を起動

```bash
claude
```

---

### Step 3: 以下の指示を Claude Code に貼り付け

```
このディレクトリに「Mise」というレシピ管理アプリを構築します。
添付の recipe-project-handoff-v2.md を読み込んで、プロジェクトの全体像を把握してください。

## あなたへの指示

### 今回のセッションでやること（Phase 1 のみ）

1. **プロジェクト初期化**
   - git init
   - README.md を作成（プロジェクト概要、Mise の名前の由来、アーキテクチャ図を含める）
   - .gitignore を作成（Python, Node.js, output/ 等）
   - ハンドオフドキュメントを docs/handoff.md として配置

2. **Notion MCP 接続**
   - Notion MCP をセットアップ（https://mcp.notion.com/mcp）
   - OAuth フローを完了して、ワークスペースに接続

3. **Notion レシピデータベース構築**
   - ハンドオフドキュメントの「Phase 1: Notion レシピデータベース設計」に従い、
     Notion 上に「Mise レシピ」データベースを作成
   - 共通プロパティをすべて設定
   - カテゴリ体系の Multi-select 初期値を投入
   - タグ体系の Multi-select 初期値を投入

4. **初期レシピ登録**
   - ハンドオフドキュメント内の2つのレシピデータを Notion に登録:
     - ホシノ天然酵母パン・ド・ミ
     - デンマークベーカリー風フランス食パン
   - 生種おこし共通手順を独立ページとして登録し、両レシピからリンク
   - 本文はハンドオフドキュメントのテンプレート構成に従う

### 今回やらないこと（後のセッションで実施）
- Phase 2: HTML テンプレート・生成
- Phase 3: 自動カテゴリ付与
- Phase 4: 外部レシピ取り込み
- Phase 5: ホスティング・自動化

### 作業の進め方
- 各ステップの完了後に、何をやったか簡潔に報告してください
- エラーが出た場合は、修正を試みた上で状況を教えてください
- Notion MCP の OAuth で手動操作が必要な場合は、指示を出してください
```

---

### Step 4: ハンドオフドキュメントを読み込ませる

Claude Code が指示を受け取ったら、ハンドオフドキュメントの場所を聞かれるか、
自動で読もうとするはずです。
ダウンロードした `recipe-project-handoff-v2.md` を mise/ ディレクトリに
コピーしておいてください:

```bash
cp ~/Downloads/recipe-project-handoff-v2.md ./docs/handoff.md
```

※ パスはダウンロード先に応じて調整してください。

---

## 次のセッション以降の指示（メモ）

Phase 1 が完了したら、次のセッションでは以下を指示:

```
Mise プロジェクトの続きです。docs/handoff.md を読んでください。
Phase 1 は完了済みです。Phase 2（HTMLテンプレート＋生成）を実施してください。
```

以降も同様に、Phase 番号を指定して順次進めていく形です。
