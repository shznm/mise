import os
"""初期レシピ3件を Notion に登録するスクリプト"""
import json
import urllib.request
import urllib.error

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID = "335c4da1-71b1-8152-b356-d98b2ba2980a"
PARENT_PAGE_ID = "335c4da1-71b1-805c-bb85-c154169d1dc9"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}


def api(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(
        f"https://api.notion.com/v1{path}",
        data=data,
        headers=HEADERS,
        method=method,
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise RuntimeError(f"HTTP {e.code}: {body}")


def rt(text):
    """rich_text ブロック生成"""
    return [{"type": "text", "text": {"content": text}}]


def heading2(text):
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": rt(text)}}


def heading3(text):
    return {"object": "block", "type": "heading_3", "heading_3": {"rich_text": rt(text)}}


def para(text):
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": rt(text)}}


def bullet(text):
    return {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": rt(text)}}


def numbered(text):
    return {"object": "block", "type": "numbered_list_item", "numbered_list_item": {"rich_text": rt(text)}}


def divider():
    return {"object": "block", "type": "divider", "divider": {}}


# ────────────────────────────────────────────
# Step 1: 生種おこし共通手順（独立ページ）
# ────────────────────────────────────────────
print("=== 生種おこし共通手順 ページを作成 ===")
tane_page = api("POST", "/pages", {
    "parent": {"type": "page_id", "page_id": PARENT_PAGE_ID},
    "icon": {"type": "emoji", "emoji": "🌾"},
    "properties": {
        "title": rt("ホシノ天然酵母 生種おこし手順（共通）")
    },
    "children": [
        heading2("概要"),
        para("複数のパンレシピで共通して使う「生種おこし」の手順。各パンレシピからこのページをリンクして参照すること。"),
        divider(),
        heading2("手順"),
        numbered("生種容器に水を入れる"),
        numbered("ホシノ天然酵母パン種（元種）を入れ十分にかき混ぜる"),
        numbered("蓋をしてパンケースに入れる（パン羽根は付けない）"),
        numbered("HB「生種おこし」メニューでスタート（24時間保温）"),
        divider(),
        heading2("完成の目安"),
        bullet("細かい泡が無数に見える"),
        bullet("液状になっている"),
        bullet("お酒のような香り"),
        bullet("味見してピリッとはじける"),
        divider(),
        heading2("保存"),
        bullet("冷蔵庫（野菜室 5〜9℃）"),
        bullet("1日1回は容器をゆすって混ぜる"),
        bullet("1〜2週間で使い切る"),
        bullet("元気な酵母 → ボリュームが必要なパンに"),
        bullet("後半 → フラットなパンやお菓子に"),
    ],
})
tane_page_id = tane_page["id"]
tane_url = tane_page.get("url", "")
print(f"  → 生種おこしページ ID: {tane_page_id}")
print(f"  → URL: {tane_url}")


# ────────────────────────────────────────────
# Step 2: ホシノ天然酵母パン・ド・ミ
# ────────────────────────────────────────────
print("\n=== ホシノ天然酵母パン・ド・ミ を登録 ===")
recipe1 = api("POST", "/pages", {
    "parent": {"type": "database_id", "database_id": DATABASE_ID},
    "icon": {"type": "emoji", "emoji": "🍞"},
    "properties": {
        "レシピ名": {"title": rt("ホシノ天然酵母パン・ド・ミ")},
        "ジャンル": {"select": {"name": "パン"}},
        "カテゴリ": {"multi_select": [{"name": "食パン・パンドミ"}]},
        "タグ": {"multi_select": [
            {"name": "天然酵母"},
            {"name": "低温長時間発酵"},
            {"name": "オーバーナイト"},
            {"name": "HB使用"},
            {"name": "国産小麦"},
        ]},
        "ソース": {"select": {"name": "オリジナル"}},
        "調理時間": {"number": 20},
        "総所要時間": {"rich_text": rt("4日（月夜〜木朝）うち作業20分")},
        "難易度": {"select": {"name": "ふつう"}},
        "人数・分量": {"rich_text": rt("1斤")},
        "ステータス": {"select": {"name": "公開"}},
    },
    "children": [
        heading2("コンセプト"),
        para("小麦の香り重視のリーン系パン・ド・ミ。ホシノ天然酵母の麹の香りと国産小麦の風味を最大限に引き出す。"),
        divider(),
        heading2("材料（1斤）"),
        bullet("強力粉（キタノカオリ推奨）… 250g"),
        bullet("砂糖 … 10g"),
        bullet("バター（無塩）… 10g"),
        bullet("塩 … 5g"),
        bullet("水 … 185〜190mL"),
        bullet("ホシノ生種 … 24g"),
        divider(),
        heading2("スケジュール"),
        heading3("プランA（全自動・推奨）"),
        bullet("月曜夜 21:00 → 生種おこしスタート（作業5分）"),
        bullet("火曜夜 21:00 → 生種完成 → 冷蔵庫へ（作業5分）"),
        bullet("水曜夜 23:30 → 材料＋生種セット → HB天然酵母食パンコース（作業10分）"),
        bullet("木曜朝 6:30 → 焼き上がり"),
        heading3("プランB（冷蔵オーバーナイト）"),
        bullet("月曜夜 21:00 → 生種おこしスタート"),
        bullet("火曜夜 21:00 → 生種完成 → 冷蔵庫へ"),
        bullet("水曜夜 21:00 → HBねり15〜20分 → ラップして冷蔵庫へ"),
        bullet("木曜朝 6:30 → 冷蔵庫から出す（30秒）"),
        bullet("木曜夜 21:00 → 2倍膨張確認 → HB焼き（50〜60分）"),
        divider(),
        heading2("ポイント・コツ"),
        bullet("国産小麦（キタノカオリ）推奨。春よ恋でもOK"),
        bullet("全粒粉10〜15%ブレンドで香り高くなる"),
        bullet("夏場は冷水使用、水量10mL減"),
        bullet("生種は1〜2週間で使い切る"),
        bullet("焼き色「淡」推奨"),
        bullet("⚠️ パナソニックHBの「パン・ド・ミ」コースでは天然酵母使用不可。「天然酵母食パン」コースを使用すること"),
        para(f"📌 生種おこし手順: {tane_url}"),
        divider(),
        heading2("調理ログ"),
        para("| 日付 | 条件メモ | 結果・感想 |\n|---|---|---|"),
    ],
})
recipe1_id = recipe1["id"]
print(f"  → レシピID: {recipe1_id}")
print(f"  → URL: {recipe1.get('url', '')}")


# ────────────────────────────────────────────
# Step 3: デンマークベーカリー風フランス食パン
# ────────────────────────────────────────────
print("\n=== デンマークベーカリー風フランス食パン を登録 ===")
recipe2 = api("POST", "/pages", {
    "parent": {"type": "database_id", "database_id": DATABASE_ID},
    "icon": {"type": "emoji", "emoji": "🥖"},
    "properties": {
        "レシピ名": {"title": rt("デンマークベーカリー風フランス食パン")},
        "ジャンル": {"select": {"name": "パン"}},
        "カテゴリ": {"multi_select": [
            {"name": "食パン・パンドミ"},
            {"name": "フランスパン・ハード系"},
        ]},
        "タグ": {"multi_select": [
            {"name": "天然酵母"},
            {"name": "低温長時間発酵"},
            {"name": "オーバーナイト"},
            {"name": "HB使用"},
            {"name": "砂糖不使用"},
            {"name": "バター不使用"},
        ]},
        "ソース": {"select": {"name": "オリジナル"}},
        "出典名": {"rich_text": rt("デンマークベーカリー（練馬）のフランス食パンを参考に再現")},
        "調理時間": {"number": 25},
        "総所要時間": {"rich_text": rt("4日（月夜〜木夜）うち作業40分")},
        "難易度": {"select": {"name": "こだわり"}},
        "人数・分量": {"rich_text": rt("1斤")},
        "ステータス": {"select": {"name": "公開"}},
    },
    "children": [
        heading2("コンセプト"),
        para("デンマークベーカリーのフランス食パンの再現。原材料は小麦粉・パン酵母・食塩の3つだけ。「フランスパンを食パンにしたら」が原点。1CW系強力粉＋フランスパン用粉のブレンドでトースト時のパリッと感が特徴。"),
        divider(),
        heading2("材料（1斤）"),
        bullet("強力粉（1CW系: スーパーキング or ゴールデンヨット）… 175g"),
        bullet("準強力粉（リスドォル or タイプER）… 75g"),
        bullet("塩 … 5g"),
        bullet("水 … 175〜180mL"),
        bullet("ホシノ生種 … 24g"),
        bullet("モルトパウダー … 小さじ1/4"),
        bullet("（国産代替: キタノカオリ175g＋タイプER 75g）"),
        divider(),
        heading2("スケジュール"),
        heading3("プランB推奨（砂糖ゼロ生地はHB全自動だと膨らみ不足リスクあり）"),
        bullet("月曜夜 21:00 → 生種おこしスタート（作業5分）"),
        bullet("火曜夜 21:00 → 生種完成 → 冷蔵庫へ（作業5分）"),
        bullet("水曜夜 21:00 → HBねり15分 → ラップして冷蔵庫へ（作業25分）"),
        bullet("木曜朝 6:30 → 冷蔵庫から出す（30秒）"),
        bullet("木曜夜 21:00 → 膨らみ確認（1.5〜1.8倍）→ HB焼き（50〜60分）"),
        divider(),
        heading2("ポイント・コツ"),
        bullet("モルトパウダーが発酵安定のカギ（砂糖ゼロ生地の栄養源）"),
        bullet("強力粉70%＋準強力粉30%がデンマークベーカリーの配合に近い"),
        bullet("こね15分厳守。こねすぎるとフランスパンのサクッと感が出ない"),
        bullet("焼き色は「標準〜濃」推奨（クラストのパリッと感が命）"),
        bullet("膨らみ1.5〜1.8倍で十分（2倍まで待たない）"),
        bullet("夏場の室温復温は過発酵注意。エアコン管理推奨"),
        bullet("🍞 トーストが絶対おすすめ"),
        para(f"📌 生種おこし手順: {tane_url}"),
        divider(),
        heading2("調理ログ"),
        para("| 日付 | 条件メモ | 結果・感想 |\n|---|---|---|"),
    ],
})
recipe2_id = recipe2["id"]
print(f"  → レシピID: {recipe2_id}")
print(f"  → URL: {recipe2.get('url', '')}")

print("\n✅ 全レシピ登録完了！")
print(f"\n生種おこしページ: {tane_url}")
print(f"レシピ1 (パン・ド・ミ): {recipe1.get('url', '')}")
print(f"レシピ2 (フランス食パン): {recipe2.get('url', '')}")
