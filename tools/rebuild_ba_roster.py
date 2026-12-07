#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rebuild_ba_roster — userdata/ba_roster.json の再構築スクリプト

経緯: 2026-12-07、テスト中のファイル上書きで元ロースター（147名、
「bluearchive_roster.json + ba_partner_data.json / Anima side chat, 2026-12-03」
由来）を失った。userdata/ は gitignore のため git 復旧不可。本スクリプトで
以下から再構築する:

  1. name_en / prompt_tag / danbooru_posts
     → data/danbooru_tags.jsonl のベースキャラタグ（英数_+(blue_archive)、
       category=4）から正確に抽出。变体タグ（_(swimsuit) 等）は除外。
  2. features（種族特性）
     → ComfyUI output の Anima_BA36_*.png メタデータ（バッチ投入時の实际
       プロンプト）から単独キャラ画像のものを確定取得。それ以外は
       KNOWLEDGE テーブルの知識ベース付与（確信のないものは ["halo"] のみ）。
  3. name_ja / school / club / leader / twin
     → KNOWLEDGE テーブル（Knowledge は best-effort。確信低い項目は null）。
       twin は元データの正値が不明なため全 null（x50 倍率は発火しない）。

元データ（Anima 側）が残っていれば userdata/ba_roster.json を上書きするだけで
よく、このスクリプトの実行は不要。

使い方: python3 tools/rebuild_ba_roster.py [--dry-run] [--out PATH]
"""
import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_DIR = os.path.dirname(HERE)
sys.path.insert(0, PLUGIN_DIR)

TAGS_FILE = os.path.join(PLUGIN_DIR, "data", "danbooru_tags.jsonl")
OUTPUT_DIR = "/mnt_ssd_sata/comfyui/output"
DEFAULT_OUT = os.path.join(PLUGIN_DIR, "userdata", "ba_roster.json")

# 学生・キャラではないタグ / 变体 / コラボ mascot 系（元ロースター 147 名からの
# 推定除外リスト。正確な内訳は元データloss により不明）
EXCLUDE = {
    "sensei", "female_sensei", "doodle_sensei",          # 先生系
    "professor_niyaniya",                                 # 教員
    "skullman",                                           # 怪奇实体
    "justice_task_force_member",                          # 泛用タグ
    "false_student_council_president",                    # 肩書きタグ
    "general_student_council_president",
    "shiroko_terror",                                     # shiroko の变体
    "peroro",                                             # マスコット
    "malkuth",                                            # Library of Ruina コラボ
}

# name_en -> (name_ja, school, club, leader, feats)
#   - 確信高いもののみ記載。not-listed は (None, None, None, False, ["halo"])。
#   - school: Trinity / Gehenna / Millennium / Arius / Red Winter / Abydos 等
#   - club は equality マッチでのみ使用されるため表記統一が重要
KNOWLEDGE = {
    # --- Trinity ---
    "yuuka":   ("早瀬ユウカ", "Trinity", "Seminar", True,  ["halo"]),
    "mika":    ("橙星ミカ",   "Trinity", None,       False, ["halo", "feathered wings"]),
    "hifumi":  ("阿慈谷ヒフミ", "Trinity", None,      False, ["halo"]),
    "nagisa":  ("霧藤ナギサ", "Trinity", None,       False, ["halo"]),
    # --- Gehenna ---
    "aru":     ("陸八魔アル", "Gehenna", "Kohshinjo68", False, ["halo", "horns"]),   # 元データそのまま
    "haruna":  ("黒見ハルナ", "Gehenna", "Kohshinjo68", False, ["halo"]),
    "ako":     ("青江アコ",   "Gehenna", "Kohshinjo68", False, ["halo", "horns"]),
    "koharu":  ("下江コハル", "Gehenna", "Make-up Work Club", False, ["halo", "feathered wings"]),
    "azusa":   ("下江アズサ", "Gehenna", "Make-up Work Club", False, ["halo"]),
    "nonomi":  ("調月ノノミ", "Gehenna", "Make-up Work Club", False, ["halo"]),
    "serika":  ("黒見セリカ", "Gehenna", None,       False, ["halo"]),
    "hina":    ("空崎ヒナ",   "Gehenna", None,       True,  ["halo", "horns", "demon wings"]),
    "ibuki":   (None,         "Gehenna", None,       False, ["halo", "horns", "demon wings", "demon tail", "pointy ears"]),
    "kayoko":  ("鬼方カヨコ", "Gehenna", None,       False, ["halo", "horns", "demon tail"]),
    # --- Millennium ---
    "aris":    ("アリス",     "Millennium", "Game Development Department", False, ["halo", "cat ears", "cat tail"]),
    # --- Abydos ---
    "shiroko": ("スナオオカミシロコ", "Abydos", "Countermeasures Committee", False, ["halo", "wolf ears"]),
    # --- 確信高い種族特性のみ（学校不明でも feats は付与） ---
    "izuna":   (None, None, None, False, ["halo", "fox ears", "fox tail"]),
    "wakamo":  (None, None, None, False, ["halo", "fox ears", "fox tail"]),
    "midori":  (None, None, None, False, ["halo", "cat ears", "cat tail"]),   # BA36 ペアデータから復元
    "momoi":   (None, None, None, False, ["halo"]),                            # 同上（猫特性はaris/midori由来）
    "miyu":    (None, None, None, False, ["halo", "glasses"]),
    "moe":     (None, None, None, False, ["halo", "glasses"]),
    "seia":    (None, None, None, False, ["halo", "feathered wings"]),         # BA36 ペアデータから復元
    "hikari":  (None, None, None, False, ["halo", "demon tail", "pointy ears"]),  # BA36 単独画像から確定
    "nozomi":  (None, None, None, False, ["halo", "demon tail", "pointy ears"]),  # BA36 単独画像から確定
}

# BA36 単独キャラ画像から確定した features（最優先）
SINGLE_IMAGE_FEATURES = {
    "hikari": ["halo", "demon tail", "pointy ears"],
    "nozomi": ["halo", "demon tail", "pointy ears"],
    "ibuki":  ["halo", "horns", "demon wings", "demon tail", "pointy ears"],
}


def load_base_tags():
    """data/danbooru_tags.jsonl からベース BA キャラタグ (base, post_count) を抽出。"""
    tags = []
    with open(TAGS_FILE, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            n = d.get("name", "")
            if d.get("category") == 4 and re.fullmatch(r"[a-z0-9_]+_\(blue_archive\)", n):
                base = n[:-len("_(blue_archive)")]
                if base in EXCLUDE:
                    continue
                tags.append((base, int(d.get("post_count") or 0)))
    tags.sort(key=lambda x: (-x[1], x[0]))
    return tags


def scan_single_image_features():
    """Anima_BA36_*.png の単独キャラ（1girl）プロンプトから features を確定取得。"""
    found = {}
    if not os.path.isdir(OUTPUT_DIR):
        return found
    try:
        from gallery_core import read_png_texts
    except Exception:
        return found
    for fn in sorted(os.listdir(OUTPUT_DIR)):
        if not (fn.startswith("Anima_BA36_") and fn.endswith(".png")):
            continue
        m = re.match(r"Anima_BA36_([a-z0-9_]+?)_\d+_", fn)
        if not m:
            continue
        try:
            texts = read_png_texts(os.path.join(OUTPUT_DIR, fn))
        except Exception:
            continue
        pos = None
        for _k, v in (texts or {}).items():
            if not isinstance(v, str) or not v.strip().startswith("{"):
                continue
            try:
                d = json.loads(v)
            except Exception:
                continue
            best = ""
            for node in d.values():
                if isinstance(node, dict) and node.get("class_type") == "CLIPTextEncode":
                    t = (node.get("inputs") or {}).get("text") or ""
                    if len(t) > len(best):
                        best = t
            if best:
                pos = best
                break
        if not pos:
            continue
        toks = [t.strip() for t in pos.split(",") if t.strip()]
        try:
            cut = next(i for i, t in enumerate(toks) if t.startswith("flat color"))
            toks = toks[:cut]
        except StopIteration:
            pass
        chartoks = [t for t in toks if re.search(r"\(blue[_ ]archive\)", t, re.I)]
        if len(chartoks) != 1:
            continue  # 2girls は特徴が混在するため単独画像のみ採用
        feats = []
        for t in toks:
            if t in chartoks or t.startswith("@"):
                continue
            if re.match(r"^\d(girls?|boys?)$", t):
                continue
            if t.lower() in ("nsfw", "masterpiece", "best quality", "score_7"):
                continue
            if t not in feats:
                feats.append(t)
        base = chartoks[0].split(" (")[0].replace(" ", "_").lower()
        if base and base not in found:
            found[base] = feats
    return found


def build():
    tags = load_base_tags()
    singles = scan_single_image_features()
    characters = []
    for base, posts in tags:
        ja, school, club, leader, feats = KNOWLEDGE.get(base, (None, None, None, False, ["halo"]))
        if base in singles:
            feats = list(singles[base])
        elif base in SINGLE_IMAGE_FEATURES and base not in singles:
            feats = list(SINGLE_IMAGE_FEATURES[base])
        name_en = base.replace("_", " ").title().replace(" ", "")
        characters.append({
            "name_en": name_en,
            "name_ja": ja,
            "prompt_tag": "%s (blue archive)" % base.replace("_", " "),
            "features": feats,
            "school": school,
            "club": club,
            "leader": bool(leader),
            "twin": None,
            "danbooru_posts": posts,
        })
    roster = {
        "version": 1,
        "source": ("RECONSTRUCTED 2026-12-07 (original lost; see tools/rebuild_ba_roster.py). "
                   "post counts: data/danbooru_tags.jsonl; features: Anima_BA36_*.png metadata + knowledge; "
                   "school/club/name_ja best-effort; twin unknown (all null)."),
        "characters": characters,
    }
    return roster


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    roster = build()
    chars = roster["characters"]
    print("characters: %d" % len(chars))
    with_k = sum(1 for c in chars if c["school"])
    print("with school metadata: %d" % with_k)
    print("sample:", json.dumps(chars[2], ensure_ascii=False))
    if args.dry_run:
        return
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    tmp = args.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(roster, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, args.out)
    print("written:", args.out)


if __name__ == "__main__":
    main()