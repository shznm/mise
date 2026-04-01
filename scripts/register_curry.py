import os
"""基本のチキンカレーを Notion に登録"""
import json
import urllib.request
import urllib.error

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID = "335c4da1-71b1-8152-b356-d98b2ba2980a"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}


def api(method, path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.notion.com/v1{path}",
        data=data,
        headers=HEADERS,
        method=method,
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rt(text):
    return [{"type": "text", "text": {"content": text}}]

def h2(text):
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": rt(text)}}

def para(text):
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": rt(text)}}

def bullet(text):
    return {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": rt(text)}}

def numbered(text):
    return {"object": "block", "type": "numbered_list_item", "numbered_list_item": {"rich_text": rt(text)}}

def divider():
    return {"object": "block", "type": "divider", "divider": {}}


result = api("POST", "/pages", {
    "parent": {"type": "database_id", "database_id": DATABASE_ID},
    "icon": {"type": "emoji", "emoji": "🍛"},
    "properties": {
        "レシピ名": {"title": rt("基本のチキンカレー")},
        "ジャンル": {"select": {"name": "料理"}},
        "カテゴリ": {"multi_select": [{"name": "エスニック・アジア"}]},
        "タグ": {"multi_select": [
            {"name": "フライパン"},
            {"name": "時短"},
        ]},
        "ソース": {"select": {"name": "外部レシピ"}},
        "出典": {"url": "https://info.erickcurry.jp/column/788/"},
        "出典名": {"rich_text": rt("エリックカレー公式コラム")},
        "調理時間": {"number": 20},
        "総所要時間": {"rich_text": rt("約20分")},
        "難易度": {"select": {"name": "かんたん"}},
        "人数・分量": {"rich_text": rt("2人前（仕上がり480g）")},
        "ステータス": {"select": {"name": "公開"}},
    },
    "children": [
        h2("材料（2人前）"),
        bullet("サラダオイル … 30cc"),
        bullet("玉ねぎ（みじん切り）… 120g"),
        bullet("おろしにんにく … 5g"),
        bullet("おろししょうが … 5g"),
        bullet("トマト（ざく切り）… 80g"),
        bullet("塩 … 5g（小さじ1）"),
        bullet("カレーパウダー … 8g（小さじ4）"),
        bullet("鶏モモ肉（皮なし・大きめ一口大）… 200g"),
        bullet("水 … 100cc"),
        divider(),
        h2("手順"),
        numbered("玉ねぎをみじん切り、トマトをざく切り、鶏肉は皮を除いて大きめの一口大に切る"),
        numbered("フライパンにオイル・玉ねぎ・にんにく・しょうがを入れ中火で加熱し、音が立ったら蓋をして弱火で5分蒸し煮"),
        numbered("トマトを加えて中火で炒め、煮崩れたら塩とカレーパウダーを加えて炒める"),
        numbered("全体がねっとりまとまり油が滲んだら、鶏肉を加えて表面の色が変わるまで炒める"),
        numbered("水を加えて沸騰後、蓋をして弱火で10分煮込む"),
        divider(),
        h2("ポイント・コツ"),
        bullet("にんにく・しょうがはチューブでも可"),
        bullet("鶏肉は加熱で縮むので、やや大きめに切る"),
        bullet("フライパンは500ml以上のサイズを使用"),
        bullet("油が滲み出る「ブニャオ」の状態になるまでしっかり炒めるのがコク出しのカギ"),
        divider(),
        h2("調理ログ"),
        para("| 日付 | 条件メモ | 結果・感想 |\n|---|---|---|"),
    ],
})

print(f"✅ 登録完了: {result.get('url')}")
