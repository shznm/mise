import os
"""Notion にレシピデータベースを作成するスクリプト"""
import json
import urllib.request
import urllib.error

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
PARENT_PAGE_ID = "335c4da1-71b1-805c-bb85-c154169d1dc9"

headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}

payload = {
    "parent": {"type": "page_id", "page_id": PARENT_PAGE_ID},
    "icon": {"type": "emoji", "emoji": "📋"},
    "title": [{"type": "text", "text": {"content": "Mise レシピ"}}],
    "properties": {
        "レシピ名": {"title": {}},
        "ジャンル": {
            "select": {
                "options": [
                    {"name": "パン", "color": "orange"},
                    {"name": "料理", "color": "green"},
                    {"name": "お菓子・スイーツ", "color": "pink"},
                    {"name": "発酵食品", "color": "yellow"},
                    {"name": "飲み物", "color": "blue"},
                ]
            }
        },
        "カテゴリ": {
            "multi_select": {
                "options": [
                    # パン
                    {"name": "食パン・パンドミ", "color": "orange"},
                    {"name": "フランスパン・ハード系", "color": "orange"},
                    {"name": "カンパーニュ・リュスティック", "color": "orange"},
                    {"name": "菓子パン・惣菜パン", "color": "orange"},
                    {"name": "ベーグル", "color": "orange"},
                    {"name": "フォカッチャ・ピザ", "color": "orange"},
                    {"name": "その他パン", "color": "orange"},
                    # 料理
                    {"name": "和食", "color": "green"},
                    {"name": "洋食", "color": "green"},
                    {"name": "中華", "color": "green"},
                    {"name": "エスニック・アジア", "color": "green"},
                    {"name": "イタリアン", "color": "green"},
                    {"name": "サラダ・前菜", "color": "green"},
                    {"name": "スープ・汁物", "color": "green"},
                    {"name": "煮込み", "color": "green"},
                    {"name": "焼き物・グリル", "color": "green"},
                    {"name": "麺・パスタ", "color": "green"},
                    {"name": "丼・ごはんもの", "color": "green"},
                    {"name": "作り置き・常備菜", "color": "green"},
                    {"name": "その他料理", "color": "green"},
                    # お菓子・スイーツ
                    {"name": "焼き菓子（ケーキ・マフィン・クッキー等）", "color": "pink"},
                    {"name": "冷菓（プリン・ゼリー・アイス等）", "color": "pink"},
                    {"name": "和菓子", "color": "pink"},
                    {"name": "チョコレート", "color": "pink"},
                    {"name": "パイ・タルト", "color": "pink"},
                    {"name": "その他スイーツ", "color": "pink"},
                    # 発酵食品
                    {"name": "味噌", "color": "yellow"},
                    {"name": "漬物・ピクルス", "color": "yellow"},
                    {"name": "甘酒・麹", "color": "yellow"},
                    {"name": "ヨーグルト・チーズ", "color": "yellow"},
                    {"name": "その他発酵", "color": "yellow"},
                    # 飲み物
                    {"name": "コーヒー", "color": "blue"},
                    {"name": "茶・ハーブティー", "color": "blue"},
                    {"name": "スムージー・ジュース", "color": "blue"},
                    {"name": "カクテル・酒", "color": "blue"},
                    {"name": "その他飲み物", "color": "blue"},
                ]
            }
        },
        "タグ": {
            "multi_select": {
                "options": [
                    # 調理法
                    {"name": "天然酵母", "color": "brown"},
                    {"name": "低温長時間発酵", "color": "brown"},
                    {"name": "オーバーナイト", "color": "brown"},
                    {"name": "HB使用", "color": "brown"},
                    {"name": "オーブン", "color": "brown"},
                    {"name": "フライパン", "color": "brown"},
                    {"name": "鍋", "color": "brown"},
                    {"name": "電子レンジ", "color": "brown"},
                    {"name": "炊飯器", "color": "brown"},
                    {"name": "生食・非加熱", "color": "brown"},
                    # 食材・素材
                    {"name": "国産小麦", "color": "purple"},
                    {"name": "全粒粉", "color": "purple"},
                    {"name": "ライ麦", "color": "purple"},
                    {"name": "米粉", "color": "purple"},
                    {"name": "旬の食材", "color": "purple"},
                    {"name": "発酵調味料", "color": "purple"},
                    # 特性
                    {"name": "ヘルシー・低糖質", "color": "gray"},
                    {"name": "砂糖不使用", "color": "gray"},
                    {"name": "バター不使用", "color": "gray"},
                    {"name": "ヴィーガン対応", "color": "gray"},
                    {"name": "グルテンフリー", "color": "gray"},
                    {"name": "時短", "color": "gray"},
                    {"name": "作り置き向き", "color": "gray"},
                    {"name": "おもてなし", "color": "gray"},
                    {"name": "子供向け", "color": "gray"},
                    # 季節
                    {"name": "春", "color": "green"},
                    {"name": "夏", "color": "blue"},
                    {"name": "秋", "color": "orange"},
                    {"name": "冬", "color": "purple"},
                    {"name": "通年", "color": "default"},
                ]
            }
        },
        "ソース": {
            "select": {
                "options": [
                    {"name": "オリジナル", "color": "green"},
                    {"name": "外部レシピ", "color": "blue"},
                ]
            }
        },
        "出典": {"url": {}},
        "出典名": {"rich_text": {}},
        "調理時間": {"number": {"format": "number"}},
        "総所要時間": {"rich_text": {}},
        "難易度": {
            "select": {
                "options": [
                    {"name": "かんたん", "color": "green"},
                    {"name": "ふつう", "color": "yellow"},
                    {"name": "こだわり", "color": "red"},
                ]
            }
        },
        "人数・分量": {"rich_text": {}},
        "評価": {
            "select": {
                "options": [
                    {"name": "★", "color": "gray"},
                    {"name": "★★", "color": "yellow"},
                    {"name": "★★★", "color": "orange"},
                    {"name": "★★★★", "color": "red"},
                    {"name": "★★★★★", "color": "purple"},
                ]
            }
        },
        "ステータス": {
            "select": {
                "options": [
                    {"name": "下書き", "color": "gray"},
                    {"name": "公開", "color": "green"},
                    {"name": "アーカイブ", "color": "brown"},
                ]
            }
        },
        "最終調理日": {"date": {}},
        "サムネイル": {"files": {}},
        "メモ": {"rich_text": {}},
    },
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(
    "https://api.notion.com/v1/databases",
    data=data,
    headers=headers,
    method="POST",
)

try:
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))
        print("SUCCESS")
        print(f"Database ID: {result['id']}")
        print(f"URL: {result.get('url', 'N/A')}")
except urllib.error.HTTPError as e:
    body = e.read().decode("utf-8")
    print(f"ERROR {e.code}: {body}")
