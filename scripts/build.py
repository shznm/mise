"""Mise 全体ビルドスクリプト
使い方: python3 scripts/build.py
"""
import sys
import os

# プロジェクトルートを基準に実行
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from fetch_notion import fetch_all_recipes
from generate_html import generate
import json


def main():
    print("=" * 50)
    print("Mise Build")
    print("=" * 50)

    # Step 1: Notion からレシピ取得
    print("\n[1/2] Notion からレシピ取得...")
    recipes = fetch_all_recipes()
    os.makedirs("output", exist_ok=True)
    with open("output/recipes_data.json", "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=2)
    print(f"  → output/recipes_data.json ({len(recipes)}件)")

    # Step 2: HTML 生成
    print("\n[2/2] HTML 生成...")
    generate("output/recipes_data.json")

    print("\n" + "=" * 50)
    print(f"✅ ビルド完了！ output/ を確認してください")
    print(f"   ブラウザで開く: open output/index.html")
    print("=" * 50)


if __name__ == "__main__":
    main()
