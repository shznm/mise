"""recipes_data.json を読み取り、レシピカード HTML と index.html を生成する"""
import json
import os
import re
import html as html_mod

# ジャンル → CSS クラス・絵文字マッピング
GENRE_CLASS = {
    "パン": "bread",
    "料理": "cooking",
    "お菓子・スイーツ": "sweets",
    "発酵食品": "ferment",
    "飲み物": "drink",
}
GENRE_EMOJI = {
    "パン": "🍞",
    "料理": "🍳",
    "お菓子・スイーツ": "🍰",
    "発酵食品": "🫙",
    "飲み物": "☕",
}
DIFFICULTY_LABEL = {
    "かんたん": "かんたん",
    "ふつう": "ふつう",
    "こだわり": "こだわり",
}


def e(text):
    """HTML エスケープ"""
    return html_mod.escape(str(text or ""))


def genre_class(genre):
    return GENRE_CLASS.get(genre, "other")


def genre_emoji(genre):
    return GENRE_EMOJI.get(genre, "🍽️")


def build_recipe_card(recipe):
    name = e(recipe["name"])
    genre = recipe["genre"]
    g_class = genre_class(genre)
    g_emoji = genre_emoji(genre)
    categories = recipe.get("categories", [])
    tags = recipe.get("tags", [])
    source = recipe.get("source", "")
    source_url = recipe.get("source_url", "")
    source_label = recipe.get("source_label", "")
    cook_time = recipe.get("cook_time", 0)
    total_time = recipe.get("total_time", "")
    difficulty = recipe.get("difficulty", "")
    serving = recipe.get("serving", "")
    thumbnail = recipe.get("thumbnail", "")
    sections = recipe.get("sections", {})

    # ── ヘッダー ──
    thumb_html = ""
    if thumbnail:
        thumb_html = f'<img class="recipe-thumbnail" src="{e(thumbnail)}" alt="{name}">\n'

    badge_row = f'<span class="badge badge--{g_class}">{e(genre)}</span>\n'
    for cat in categories:
        badge_row += f'    <span class="badge badge--category">{e(cat)}</span>\n'

    source_sub = ""
    if source == "外部レシピ" and source_label:
        source_sub = f'<p class="recipe-source">出典: {e(source_label)}</p>\n'
    elif source == "外部レシピ":
        source_sub = '<p class="recipe-source">外部レシピ</p>\n'
    else:
        source_sub = '<p class="recipe-source">オリジナルレシピ</p>\n'

    meta_items = ""
    if cook_time:
        meta_items += f'<span class="recipe-meta-item">⏱ <strong>{cook_time}分</strong></span>\n'
    if total_time:
        meta_items += f'<span class="recipe-meta-item">📅 <strong>{e(total_time)}</strong></span>\n'
    if difficulty:
        meta_items += f'<span class="recipe-meta-item">🎯 <strong>{e(difficulty)}</strong></span>\n'
    if serving:
        meta_items += f'<span class="recipe-meta-item">👤 {e(serving)}</span>\n'

    # ── コンセプト ──
    concept_html = ""
    concept_lines = sections.get("concept", [])
    if concept_lines:
        text = e(" ".join(concept_lines))
        concept_html = f"""
  <section class="recipe-section">
    <h2 class="section-title">コンセプト</h2>
    <p class="concept-text">{text}</p>
  </section>"""

    # ── 材料（分量スケーラー付き） ──
    ingredients_html = ""
    ingredients = sections.get("ingredients", [])
    if ingredients:
        # ベースの数値と単位を serving から抽出
        # 例: "2人前（仕上がり480g）" → num="2", unit="人前"
        #     "1斤" → num="1", unit="斤"
        #     "4人前" → num="4", unit="人前"
        import re as _re
        sv_match = _re.match(r'([\d.]+)\s*([^\s（(（\d]*)', serving or "1")
        base_serving = sv_match.group(1) if sv_match else "1"
        serving_unit = sv_match.group(2).strip() if sv_match and sv_match.group(2).strip() else "人前"

        rows = ""
        for ing in ingredients:
            rows += f"""      <div class="ingredient-row">
        <span class="ingredient-name">{e(ing['name'])}</span>
        <span class="ingredient-amount" data-base="{e(ing['amount'])}">{e(ing['amount'])}</span>
      </div>\n"""

        serving_ctrl = f"""
    <div class="serving-ctrl" data-base-serving="{e(base_serving)}">
      <button class="serving-btn" id="servingDown" aria-label="減らす">−</button>
      <span class="serving-display">
        <span id="servingCount">{e(base_serving)}</span>{e(serving_unit)}
      </span>
      <button class="serving-btn" id="servingUp" aria-label="増やす">＋</button>
    </div>"""

        ingredients_html = f"""
  <section class="recipe-section">
    <div class="ingredients-header">
      <h2 class="section-title" style="margin-bottom:0">材料</h2>
      {serving_ctrl}
    </div>
    <div class="ingredients-grid" id="ingredientsGrid">
{rows}    </div>
  </section>"""

    # ── 手順 ──
    steps_html = ""
    steps = sections.get("steps", [])
    if steps:
        items = ""
        for step in steps:
            items += f"""    <li class="step-item">
      <span class="step-number"></span>
      <span>{e(step)}</span>
    </li>\n"""
        steps_html = f"""
  <section class="recipe-section">
    <h2 class="section-title">手順</h2>
    <ol class="steps-list">
{items}    </ol>
  </section>"""

    # ── スケジュール ──
    schedule_html = ""
    schedule = sections.get("schedule", [])
    if schedule:
        # サブ見出しごとにグループ化
        groups = {}
        order = []
        for s in schedule:
            sub = s.get("subheading") or "スケジュール"
            if sub not in groups:
                groups[sub] = []
                order.append(sub)
            groups[sub].append(s)

        inner = ""
        for sub in order:
            if len(order) > 1:
                inner += f'<p class="schedule-subheading">{e(sub)}</p>\n'
            inner += '<ul class="schedule-list">\n'
            for s in groups[sub]:
                inner += f"""  <li class="schedule-item">
    <span class="schedule-time">{e(s['time'])}</span>
    <span class="schedule-desc">{e(s['desc'])}</span>
  </li>\n"""
            inner += "</ul>\n"

        schedule_html = f"""
  <section class="recipe-section">
    <h2 class="section-title">スケジュール</h2>
    {inner}
  </section>"""

    # ── ポイント・コツ ──
    tips_html = ""
    tips = sections.get("tips", [])
    if tips:
        items = ""
        for tip in tips:
            items += f'    <li class="tip-item">{e(tip)}</li>\n'
        tips_html = f"""
  <section class="recipe-section">
    <h2 class="section-title">ポイント・コツ</h2>
    <ul class="tips-list">
{items}    </ul>
  </section>"""

    # ── 写真ギャラリー ──
    gallery_html = ""
    images = sections.get("images", [])
    if images:
        items = ""
        for img in images:
            src = img.get("local") or img.get("url", "")
            if not src:
                continue
            caption = img.get("caption", "")
            cap_html = f'<figcaption class="gallery-caption">{e(caption)}</figcaption>' if caption else ""
            items += f'<figure class="gallery-item"><img src="{e(src)}" alt="{e(caption)}" loading="lazy">{cap_html}</figure>\n'
        if items:
            gallery_html = f"""
  <section class="recipe-section">
    <h2 class="section-title">写真</h2>
    <div class="gallery-grid">
{items}    </div>
  </section>"""

    # ── フッター（タグ・出典） ──
    tags_html = ""
    for tag in tags:
        tags_html += f'<span class="tag">{e(tag)}</span>\n'

    source_link_html = ""
    if source_url:
        label = source_label or source_url
        source_link_html = f'<p class="source-link">出典: <a href="{e(source_url)}" target="_blank" rel="noopener">{e(label)} →</a></p>'

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{name} — Mise</title>
  <link rel="stylesheet" href="../styles.css">
  <meta name="description" content="{name} のレシピ">
</head>
<body>
  <nav class="back-nav">
    <a href="../index.html" aria-label="一覧に戻る">
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="12 4 6 10 12 16"/>
      </svg>
    </a>
  </nav>
  <div class="page-wrap">

    {thumb_html}

    <header class="recipe-header">
      <div class="badge-row">
        {badge_row}
      </div>
      <h1 class="recipe-title">{name}</h1>
      {source_sub}
      <div class="recipe-meta">
        {meta_items}
      </div>
    </header>

    {concept_html}
    {ingredients_html}
    {steps_html}
    {schedule_html}
    {tips_html}
    {gallery_html}

    <footer class="recipe-footer">
      <div class="tags-row">
        {tags_html}
      </div>
      {source_link_html}
      <p style="font-size:11px;color:var(--text-muted);margin-top:12px;">
        <a href="../index.html">← レシピ一覧に戻る</a>
      </p>
    </footer>

  </div>

  <script>
    (function() {{
      const ctrl = document.querySelector('.serving-ctrl');
      if (!ctrl) return;

      const BASE = parseFloat(ctrl.dataset.baseServing) || 1;
      const STEP = 0.5;
      const MIN  = 0.5;
      const MAX  = 10;
      let current = BASE;

      const countEl = document.getElementById('servingCount');
      const amounts = Array.from(document.querySelectorAll('.ingredient-amount[data-base]'));

      // 数値 + 単位 を分離して返す
      // "30cc" → {{num: 30, rest: "cc"}}
      // "5g（小さじ1）" → {{num: 5, rest: "g（小さじ1）"}}
      // "小さじ1/4" → {{num: null, rest: "小さじ1/4"}}（スケール不能）
      function parseAmount(str) {{
        const m = str.match(/^(\d+\.?\d*|\d*\/\d+)(.*)/);
        if (!m) return {{num: null, rest: str}};
        let num;
        if (m[1].includes('/')) {{
          const [a, b] = m[1].split('/');
          num = parseFloat(a) / parseFloat(b);
        }} else {{
          num = parseFloat(m[1]);
        }}
        return {{num, rest: m[2]}};
      }}

      function formatNum(n) {{
        // 小数点以下2桁まで、末尾ゼロ除去
        const s = parseFloat(n.toFixed(2)).toString();
        // 0.5刻みなら整数 or x.5 に丸める（キッチンでわかりやすく）
        return s;
      }}

      function update() {{
        const factor = current / BASE;
        countEl.textContent = parseFloat(current.toFixed(1));
        amounts.forEach(el => {{
          const base = el.dataset.base;
          const {{num, rest}} = parseAmount(base);
          if (num === null) {{
            el.textContent = base;
          }} else {{
            el.textContent = formatNum(num * factor) + rest;
          }}
        }});
      }}

      document.getElementById('servingDown').addEventListener('click', () => {{
        if (current - STEP >= MIN) {{ current -= STEP; update(); }}
      }});
      document.getElementById('servingUp').addEventListener('click', () => {{
        if (current + STEP <= MAX) {{ current += STEP; update(); }}
      }});
    }})();
  </script>
</body>
</html>
"""


def build_index(recipes):
    """一覧ページ (index.html) を生成"""
    # フィルターボタン
    genres = ["すべて", "パン", "料理", "お菓子・スイーツ", "発酵食品", "飲み物"]
    filter_btns = ""
    for g in genres:
        active = ' active' if g == "すべて" else ''
        val = "" if g == "すべて" else g
        filter_btns += f'<button class="filter-btn{active}" data-genre="{e(val)}">{e(g)}</button>\n'

    # カード
    cards_html = ""
    for r in recipes:
        genre = r["genre"]
        g_class = genre_class(genre)
        g_emoji = genre_emoji(genre)
        slug = r["slug"]
        name = e(r["name"])
        cats = ", ".join(r.get("categories", []))
        cook_time = r.get("cook_time", 0)
        difficulty = r.get("difficulty", "")

        meta_parts = []
        if cook_time:
            meta_parts.append(f"{cook_time}分")
        if difficulty:
            meta_parts.append(difficulty)
        meta_text = e(" · ".join(meta_parts))

        thumb = r.get("thumbnail_index") or r.get("thumbnail", "")
        if thumb:
            thumb_html = f'<img class="card-thumb" src="{e(thumb)}" alt="{name}" loading="lazy">'
        else:
            thumb_html = f'<div class="card-thumb-placeholder">{g_emoji}</div>'

        cards_html += f"""    <a class="recipe-card-mini" href="recipes/{e(slug)}.html" data-genre="{e(genre)}" data-name="{name}" data-cats="{e(cats)}">
      {thumb_html}
      <div class="card-body">
        <span class="card-genre badge--{g_class}">{e(genre)}</span>
        <p class="card-name">{name}</p>
        <p class="card-meta">{meta_text}</p>
      </div>
    </a>\n"""

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Mise — My Recipe Base</title>
  <link rel="stylesheet" href="styles.css">
  <meta name="description" content="Mise — パーソナルレシピベース">
</head>
<body>

  <header class="site-header">
    <div class="site-header-inner">
      <span class="site-logo">Mi<span>se</span></span>
      <input class="search-box" type="search" placeholder="レシピを検索…" id="searchInput" autocomplete="off">
      <div class="view-toggle" role="group" aria-label="表示切替">
        <button class="view-btn active" id="btnGrid" title="グリッド表示" aria-pressed="true">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <rect x="1" y="1" width="6" height="6" rx="1"/><rect x="9" y="1" width="6" height="6" rx="1"/>
            <rect x="1" y="9" width="6" height="6" rx="1"/><rect x="9" y="9" width="6" height="6" rx="1"/>
          </svg>
        </button>
        <button class="view-btn" id="btnList" title="リスト表示" aria-pressed="false">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <rect x="1" y="2" width="14" height="3" rx="1"/><rect x="1" y="7" width="14" height="3" rx="1"/>
            <rect x="1" y="12" width="14" height="3" rx="1"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <nav class="filter-bar" aria-label="ジャンルフィルター">
    <div class="filter-bar-inner">
      {filter_btns}
    </div>
  </nav>

  <main>
    <div class="recipe-grid" id="recipeGrid">
{cards_html}
      <p class="empty-state" id="emptyState" style="display:none">レシピが見つかりませんでした</p>
    </div>
  </main>

  <div class="build-area">
    <button class="build-btn" id="buildBtn" title="サイトをビルド">↺</button>
    <span class="build-msg" id="buildMsg" style="display:none"></span>
  </div>

  <script>
    const cards = Array.from(document.querySelectorAll('.recipe-card-mini'));
    const emptyState = document.getElementById('emptyState');
    const grid = document.getElementById('recipeGrid');
    let currentGenre = '';
    let currentQuery = '';

    // ── フィルター ──
    function filterCards() {{
      let visible = 0;
      cards.forEach(card => {{
        const genre = card.dataset.genre || '';
        const name = (card.dataset.name || '').toLowerCase();
        const cats = (card.dataset.cats || '').toLowerCase();
        const matchGenre = !currentGenre || genre === currentGenre;
        const matchQuery = !currentQuery || name.includes(currentQuery) || cats.includes(currentQuery);
        const show = matchGenre && matchQuery;
        card.style.display = show ? '' : 'none';
        if (show) visible++;
      }});
      emptyState.style.display = visible === 0 ? '' : 'none';
    }}

    document.querySelectorAll('.filter-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentGenre = btn.dataset.genre;
        filterCards();
      }});
    }});

    document.getElementById('searchInput').addEventListener('input', e => {{
      currentQuery = e.target.value.toLowerCase().trim();
      filterCards();
    }});

    // ── ビュー切替 ──
    const btnGrid = document.getElementById('btnGrid');
    const btnList = document.getElementById('btnList');
    const VIEW_KEY = 'mise-view';

    function setView(mode) {{
      if (mode === 'list') {{
        grid.classList.add('list-view');
        btnList.classList.add('active');
        btnList.setAttribute('aria-pressed', 'true');
        btnGrid.classList.remove('active');
        btnGrid.setAttribute('aria-pressed', 'false');
      }} else {{
        grid.classList.remove('list-view');
        btnGrid.classList.add('active');
        btnGrid.setAttribute('aria-pressed', 'true');
        btnList.classList.remove('active');
        btnList.setAttribute('aria-pressed', 'false');
      }}
      localStorage.setItem(VIEW_KEY, mode);
    }}

    btnGrid.addEventListener('click', () => setView('grid'));
    btnList.addEventListener('click', () => setView('list'));

    // 前回の設定を復元
    const savedView = localStorage.getItem(VIEW_KEY);
    if (savedView === 'list') setView('list');

    // ── ビルドボタン ──
    const REPO    = 'shznm/mise';
    const WORKFLOW = 'build.yml';
    const TOKEN_KEY = 'mise-gh-token';
    const buildBtn  = document.getElementById('buildBtn');
    const buildMsg  = document.getElementById('buildMsg');

    function showMsg(text, color) {{
      buildMsg.textContent = text;
      buildMsg.style.color = color || 'var(--text-muted)';
      buildMsg.style.display = 'block';
      setTimeout(() => {{ buildMsg.style.display = 'none'; }}, 6000);
    }}

    buildBtn.addEventListener('click', async () => {{
      let token = localStorage.getItem(TOKEN_KEY);
      if (!token) {{
        token = prompt('GitHub Personal Access Token を入力してください\\n（workflow スコープが必要です）');
        if (!token) return;
        localStorage.setItem(TOKEN_KEY, token.trim());
      }}
      buildBtn.disabled = true;
      buildBtn.textContent = '…';
      try {{
        const res = await fetch(
          `https://api.github.com/repos/${{REPO}}/actions/workflows/${{WORKFLOW}}/dispatches`,
          {{
            method: 'POST',
            headers: {{
              'Authorization': `Bearer ${{token}}`,
              'Accept': 'application/vnd.github+json',
              'Content-Type': 'application/json',
            }},
            body: JSON.stringify({{ ref: 'main' }}),
          }}
        );
        if (res.status === 204) {{
          showMsg('ビルドを開始しました（数分後に反映されます）', 'var(--accent)');
        }} else if (res.status === 401) {{
          localStorage.removeItem(TOKEN_KEY);
          showMsg('トークンが無効です。もう一度クリックして再入力してください', '#c0392b');
        }} else {{
          showMsg(`エラー: ${{res.status}}`, '#c0392b');
        }}
      }} catch(e) {{
        showMsg('ネットワークエラー', '#c0392b');
      }} finally {{
        buildBtn.disabled = false;
        buildBtn.textContent = '↺';
      }}
    }});
  </script>

</body>
</html>
"""


def _save_image(url, local_path):
    """URL から画像をダウンロードして保存。成功したら True を返す"""
    import urllib.request as _req
    try:
        _req.urlretrieve(url, local_path)
        return True
    except Exception as ex:
        print(f"  画像取得失敗 ({local_path}): {ex}")
        return False


def _ext_from_url(url):
    ext = url.split("?")[0].rsplit(".", 1)[-1].lower()
    return ext if ext in ("jpg", "jpeg", "png", "gif", "webp") else "jpg"


def download_images(recipes):
    """Notion の画像 URL をローカルに保存し、パスを相対パスに書き換える"""
    os.makedirs("output/images", exist_ok=True)

    for r in recipes:
        slug = r["slug"]

        # サムネイル
        url = r.get("thumbnail", "")
        if url and not url.startswith("images/"):
            ext = _ext_from_url(url)
            local_path = f"output/images/{slug}.{ext}"
            if _save_image(url, local_path):
                r["thumbnail"] = f"../images/{slug}.{ext}"
                r["thumbnail_index"] = f"images/{slug}.{ext}"
                print(f"  サムネイル保存: {local_path}")
            else:
                r["thumbnail"] = r["thumbnail_index"] = ""

        # 本文中の画像ブロック
        images = r.get("sections", {}).get("images", [])
        for i, img in enumerate(images):
            img_url = img.get("url", "")
            if not img_url or img_url.startswith("../images/"):
                continue
            ext = _ext_from_url(img_url)
            local_path = f"output/images/{slug}-{i}.{ext}"
            if _save_image(img_url, local_path):
                img["local"] = f"../images/{slug}-{i}.{ext}"
                print(f"  画像保存: {local_path}")
            else:
                img["local"] = ""


def generate(data_path="output/recipes_data.json"):
    with open(data_path, encoding="utf-8") as f:
        recipes = json.load(f)

    os.makedirs("output/recipes", exist_ok=True)

    # 画像ダウンロード
    download_images(recipes)

    # styles.css をコピー
    import shutil
    shutil.copy("templates/styles.css", "output/styles.css")

    # レシピ個別 HTML
    meta_list = []
    for r in recipes:
        html = build_recipe_card(r)
        slug = r["slug"]
        path = f"output/recipes/{slug}.html"
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  生成: {path}")
        meta_list.append({
            "id": r["id"],
            "slug": slug,
            "name": r["name"],
            "genre": r["genre"],
            "categories": r["categories"],
            "tags": r["tags"],
            "cook_time": r["cook_time"],
            "total_time": r["total_time"],
            "difficulty": r["difficulty"],
            "serving": r["serving"],
            "rating": r["rating"],
            "thumbnail": r.get("thumbnail_index") or r.get("thumbnail", ""),
        })

    # recipes.json（一覧用メタデータ）
    with open("output/recipes.json", "w", encoding="utf-8") as f:
        json.dump(meta_list, f, ensure_ascii=False, indent=2)

    # index.html
    index_html = build_index(recipes)
    with open("output/index.html", "w", encoding="utf-8") as f:
        f.write(index_html)
    print("  生成: output/index.html")

    print(f"\n✅ {len(recipes)}件のレシピを生成しました")


if __name__ == "__main__":
    generate()
