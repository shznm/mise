"""Notion からレシピデータを取得して recipes_data.json に書き出す"""
import json
import urllib.request
import urllib.error
import re
import os

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID = "335c4da1-71b1-8152-b356-d98b2ba2980a"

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
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")[:60]


def get_rich_text(prop):
    """rich_text プロパティからプレーンテキストを取得"""
    items = prop.get("rich_text", [])
    return "".join(t.get("plain_text", "") for t in items)


def get_title(prop):
    items = prop.get("title", [])
    return "".join(t.get("plain_text", "") for t in items)


def get_blocks(page_id):
    """ページのブロック一覧を取得（ネスト含む）"""
    blocks = []
    cursor = None
    while True:
        path = f"/blocks/{page_id}/children?page_size=100"
        if cursor:
            path += f"&start_cursor={cursor}"
        result = api("GET", path)
        blocks.extend(result.get("results", []))
        if not result.get("has_more"):
            break
        cursor = result.get("next_cursor")
    return blocks


def parse_blocks(blocks):
    """ブロックリストを構造化データに変換"""
    sections = {
        "concept": [],
        "ingredients": [],
        "steps": [],
        "schedule": [],
        "tips": [],
        "log": [],
        "images": [],   # ページ本文中の画像ブロック
        "other": [],
    }

    current_section = "other"
    section_map = {
        "コンセプト": "concept",
        "材料": "ingredients",
        "手順": "steps",
        "スケジュール": "schedule",
        "ポイント": "tips",
        "コツ": "tips",
        "調理ログ": "log",
    }

    schedule_subheading = None

    for block in blocks:
        btype = block.get("type", "")
        rich = block.get(btype, {}).get("rich_text", [])
        text = "".join(t.get("plain_text", "") for t in rich)

        if btype in ("heading_1", "heading_2"):
            matched = False
            for key, sec in section_map.items():
                if key in text:
                    current_section = sec
                    matched = True
                    break
            if not matched:
                current_section = "other"
            schedule_subheading = None
            continue

        if btype == "heading_3":
            schedule_subheading = text
            continue

        if btype == "divider":
            continue

        # 画像ブロック
        if btype == "image":
            img_data = block.get("image", {})
            img_url = (
                img_data.get("file", {}).get("url")
                or img_data.get("external", {}).get("url")
                or ""
            )
            caption_items = img_data.get("caption", [])
            caption = "".join(t.get("plain_text", "") for t in caption_items)
            if img_url:
                sections["images"].append({"url": img_url, "caption": caption})
            continue

        if not text:
            continue

        if current_section == "ingredients":
            # 「材料名 … 分量」形式をパース
            if "…" in text:
                parts = text.split("…", 1)
                sections["ingredients"].append({
                    "name": parts[0].strip(),
                    "amount": parts[1].strip()
                })
            elif ":" in text or "：" in text:
                parts = re.split(r"[：:]", text, 1)
                sections["ingredients"].append({
                    "name": parts[0].strip(),
                    "amount": parts[1].strip() if len(parts) > 1 else ""
                })
            else:
                sections["ingredients"].append({"name": text, "amount": ""})

        elif current_section == "steps":
            sections["steps"].append(text)

        elif current_section == "schedule":
            # 「時刻 → 内容」形式をパース
            if "→" in text:
                parts = text.split("→", 1)
                sections["schedule"].append({
                    "subheading": schedule_subheading,
                    "time": parts[0].strip(),
                    "desc": parts[1].strip(),
                })
            else:
                sections["schedule"].append({
                    "subheading": schedule_subheading,
                    "time": "",
                    "desc": text,
                })

        elif current_section == "concept":
            sections["concept"].append(text)

        elif current_section == "tips":
            # ⚠️ や 📌 は除く
            if not text.startswith("📌"):
                sections["tips"].append(text)

        elif current_section == "log":
            sections["log"].append(text)

    return sections


def fetch_all_recipes():
    print("Notion からレシピ取得中...")
    recipes = []
    cursor = None

    while True:
        payload = {
            "filter": {"property": "ステータス", "select": {"equals": "公開"}},
            "page_size": 100,
        }
        if cursor:
            payload["start_cursor"] = cursor

        result = api("POST", f"/databases/{DATABASE_ID}/query", payload)

        for page in result.get("results", []):
            props = page.get("properties", {})

            name = get_title(props.get("レシピ名", {}))
            if not name:
                continue

            genre = props.get("ジャンル", {}).get("select") or {}
            genre_name = genre.get("name", "")

            categories = [
                o.get("name", "")
                for o in props.get("カテゴリ", {}).get("multi_select", [])
            ]
            tags = [
                o.get("name", "")
                for o in props.get("タグ", {}).get("multi_select", [])
            ]

            source = props.get("ソース", {}).get("select") or {}
            source_name = source.get("name", "")
            source_url = props.get("出典", {}).get("url") or ""
            source_label = get_rich_text(props.get("出典名", {}))

            cook_time = props.get("調理時間", {}).get("number") or 0
            total_time = get_rich_text(props.get("総所要時間", {}))

            difficulty_sel = props.get("難易度", {}).get("select") or {}
            difficulty = difficulty_sel.get("name", "")

            serving = get_rich_text(props.get("人数・分量", {}))

            rating_sel = props.get("評価", {}).get("select") or {}
            rating = rating_sel.get("name", "")

            last_cooked = None
            date_prop = props.get("最終調理日", {}).get("date") or {}
            if date_prop:
                last_cooked = date_prop.get("start")

            # サムネイル
            thumbnail = ""
            files = props.get("サムネイル", {}).get("files", [])
            if files:
                f = files[0]
                if f.get("type") == "external":
                    thumbnail = f.get("external", {}).get("url", "")
                elif f.get("type") == "file":
                    thumbnail = f.get("file", {}).get("url", "")

            # 本文ブロック取得
            print(f"  ブロック取得: {name}")
            blocks = get_blocks(page["id"])
            sections = parse_blocks(blocks)

            slug = slugify(name)

            recipe = {
                "id": page["id"],
                "slug": slug,
                "name": name,
                "genre": genre_name,
                "categories": categories,
                "tags": tags,
                "source": source_name,
                "source_url": source_url,
                "source_label": source_label,
                "cook_time": cook_time,
                "total_time": total_time,
                "difficulty": difficulty,
                "serving": serving,
                "rating": rating,
                "last_cooked": last_cooked,
                "thumbnail": thumbnail,
                "sections": sections,
            }
            recipes.append(recipe)

        if not result.get("has_more"):
            break
        cursor = result.get("next_cursor")

    print(f"  取得完了: {len(recipes)}件")
    return recipes


if __name__ == "__main__":
    recipes = fetch_all_recipes()
    os.makedirs("output", exist_ok=True)
    with open("output/recipes_data.json", "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=2)
    print("output/recipes_data.json を書き出しました")
