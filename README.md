# Comfinder

**ComfyUI 用の Tinder スワイプ式トリアージ＋高速画像ギャラリー** — 生成画像の閲覧・検索・評価・整理と、Anima 向けプロンプト合成／キュー管理を 1 本のノードで。スマホファーストのレスポンシブ UI・PWA 対応。

**A Tinder-style swipe triage and high-speed image gallery for ComfyUI** — browse, search, rate and organize your generations, plus prompt composition and queue management for Anima. Mobile-first responsive UI, installable as a PWA.

<p>
  <img alt="Version" src="https://img.shields.io/badge/version-v2.0-3b6ef5">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
  <img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-0.3x+-blueviolet">
  <img alt="Dependencies" src="https://img.shields.io/badge/dependencies-none-orange">
</p>

---

## 🆕 v2.0 の変化 / What's New in v2.0

- **Gallery4ComfyUI → Comfinder に改名**。ノード名「Comfinder」（カテゴリ `Comfinder`）。旧 URL `/gallery4comfyui/` はそのまま `/comfinder/` へリダイレクトされます。
  Renamed from Gallery4ComfyUI to **Comfinder**. The legacy `/gallery4comfyui/` URL keeps redirecting to `/comfinder/`.
- **新規：スワイプトリアージ** — Tinder 方式のカードデックで画像をさばけます。スワイプで評価／ゴミ箱へ、巻き戻し（Undo）対応、デックが空になるとギャラリーへ自動遷移。
  New **swipe triage deck**: rate or trash images Tinder-style, with undo; when the deck is empty it jumps to the gallery.
- **新規：Generate ビュー** — Anima ベース合成・レシピ・タグテンプレート・保存プロンプト・キュー管理（進捗＋ETA・フォームへの読込・先頭投入・シャッフル・削除・割込）・NSFW 表示・直近履歴・合成プレビュー。
  New **Generate view**: Anima base composition, recipes, tag templates, saved prompts, queue management (progress + ETA, load-to-form, front/shuffle/delete/interrupt), NSFW indicator, recent history, composition preview.
- **スマホファースト** — 430px 級以下的でも全機能が使えるレスポンシブ UI。**PWA** としてホーム画面にインストール可能。
  Mobile-first responsive layout; installable as a PWA.
- **日本語 UI 追加**（ja / en 切替・記憶）。
  Japanese UI added (ja/en switch, remembered).
- **削除**：スタンドアロンランチャー（`standalone.py`）と SD WebUI デュアルソースタブ。ComfyUI ソース単一運用に絞りました。
  Removed: the standalone launcher and the SD WebUI dual-source tab — ComfyUI-only now.

---

## 🖼️ 画面 / Interface

ノード「**Comfinder**」の「ギャラリーを開く」ボタン、または `http://127.0.0.1:8188/comfinder/`（ポートは ComfyUI 設定に従う）で開きます。上部に **スワイプ / ギャラリー / Generate** の 3 ビュー、⚙ から言語・テーマ・バックアップを設定します。

Open via the **Comfinder** node's open button or `http://127.0.0.1:8188/comfinder/`. Three views — **Swipe / Gallery / Generate** — plus ⚙ settings for language, theme and backup.

![Main](docs/main.jpg)
![Lightbox](docs/lightbox.jpg)

> スクリーンショットは開発中のもののため、外観が現在と一部異なる場合があります。
> Screenshots may differ slightly from the current build.

---

## ✨ 機能 / Features

### 👆 スワイプトリアージ / Swipe Triage
カードデックで画像を次々と評価。左／右／上スワイプでゴミ箱・評価・スキップ（バリエーションあり）、誤操作は巻き戻しで復元。詳細は ⓘ でパラメータを確認可能。デック消化完了でギャラリーへ自動遷移。

Rate images one by one in a card deck: swipe to trash / rate / skip (variants apply), undo any mistake. Inspect parameters via ⓘ. Finishing the deck jumps to the gallery.

### 🖼️ ギャラリーと検索 / Gallery & Search
ファイル名・プロンプト（表／裏）検索、**モデル・サンプラー・ステップ数・CFG・サイズ・タグ（AND）・絵師**での絞り込み、新着／古い順／ランダム／名前順ソート、ページサイズ 30/60/120/240。LoRA はフォルダツリーで絞り込み。**高度検索**は履歴タグ統計＋キーボード補完付き。評価（1–3★）・ゴミ箱・ブラックリスト・動画（インライン再生）にも対応。

Search by filename/prompt; filter by model, sampler, steps, CFG, size, tags (AND) and artists; sort newest/oldest/random/name; page sizes 30–240. Tree-collapsible LoRA filter. **Advanced search** with usage-ranked tag stats and autocomplete. Ratings (1–3★), trash, blacklist and inline video playback included.

### 💡 ライトボックス / Lightbox
パラメータバッジ（シード／ステップ／CFG／サンプラー／サイズ／モデル）、プロンプトパネル、PNG 生情報、ページをまたぐ連続めくり（グローバル通し番号）、⛶ フルスクリーン（ホイールで切替）、お気に入り追加・絵師のお気に入り・ダウンロード。

Parameter badges, prompt panel, raw PNG info, cross-page paging with a global counter, ⛶ fullscreen (wheel navigation), favorites, artist favoriting and download.

### ⭐ お気に入り・フォルダ / Favorites & Folders
複数フォルダ作成、ドラッグでのフォルダ追加、範囲ドラッグによる一括操作。★ スターは「デフォルト」フォルダに保存。

Multiple folders, drag-and-drop, drag-select batch operations; the ★ star saves to "Default favorites".

### 🎨 絵師と絵師DB / Artists & Artist DB
履歴から @絵師 タグを自動集約（作品数・カバー切替・備考・既定ウェイト・重みチェーン）。**Danbooru 絵師DB**は約 4.8 万人を検索可能（初回は 3.3 MB をその場でダウンロード・再読込不要）。AI 生成の定性タグには精度限界あり — 正は Danbooru 本家。

@artist tags are aggregated from your history (counts, covers, notes, default weights, weight chains). The **Artist DB** searches ~48k Danbooru artists (3.3 MB downloaded on demand, no restart). AI-generated specialty tags are best-effort — Danbooru remains authoritative.

### ⚡ Generate ビュー / Generate View
- **Anima ベース合成**：ベース接頭辞／後置辞の編集・保存、use_base トグル、SFW/NSFW の付与と剥がし表示
- **レシピ**（あいまい検索コンボボックス）・**タグテンプレート**（作成・行内編集）・**保存プロンプト**
- タグ補完とタグチップ（重み表示・クリックで該当位置へ）、**合成プレビュー**、NSFW インジケータと文字数メタ
- **キュー管理**：進捗バー＋**残り時間 ETA**、行からフォームへの読込（pending/running 両方）、先頭投入・シャッフル／戻し・削除・割込
- **直近履歴**（最大 10 件・個別削除可）、設定（ステップ数／サイズ／枚数／レシピ）の永続化

Anima base composition (editable prefix/postfix, use_base toggle, SFW/NSFW handling), recipes with fuzzy combobox, editable tag templates, saved prompts, tag autocomplete + chips, composition preview, NSFW indicator, queue management with ETA and load-to-form, recent history (10 entries, individually removable) and persisted generation settings.

### 💾 バックアップと設定 / Backup & Settings
⚙ から **設定のエクスポート／インポート**（settings・プロンプト・タグテンプレート・絵師のお気に入り・チェーン・評価を 1 ファイルに）。言語（ja/en）・テーマ（light/dark）・スキャンモード（incremental/full）は自動保存。

One-file **export/import** of settings, prompts, tag templates, artist favorites, chains and ratings. Language, theme and scan mode persist automatically.

### 📱 PWA / モバイル
`manifest.json` + Service Worker 同梱。「ホーム画面に追加」でアプリとして起動可能。タッチ操作最適化（スワイプデック・大きめのタップターゲット・広め入力欄）。

Ships a manifest + service worker — install to the home screen. Touch-optimized throughout.

---

## 📦 インストール / Installation

**ComfyUI Manager（推奨）**：*Install Custom Nodes* → **`Comfinder`** で検索 → Install → ComfyUI 再起動。
または `git clone` を `ComfyUI/custom_nodes/Comfinder` へ → 再起動 → キャンバスにノード **Comfinder**（カテゴリ `Comfinder`）を追加して開く、もしくは直接 `http://127.0.0.1:8188/comfinder/` へ。

初回開放はインデックスをバックグラウンドで構築（上部進捗バー・数万枚で数分）。以降は増分キャッシュで即時表示。

**ComfyUI Manager (recommended)**: search **`Comfinder`** → Install → restart. Or `git clone` into `ComfyUI/custom_nodes/Comfinder`, restart, add the **Comfinder** node — or open `http://127.0.0.1:8188/comfinder/` directly.

The first open builds the index in the background (progress bar; minutes for tens of thousands of images); afterwards it loads from cache instantly.

---

## 🗂️ データ保存先 / Data Storage

すべてプラグインディレクトリ内。ComfyUI 本体のファイルは変更しません。

```
custom_nodes/Comfinder/userdata/
├── index/                   # ギャラリー索引（増分キャッシュ）
├── settings.json          # スキャンモード等
├── folders.json           # お気に入りフォルダ
├── ratings.json / trashed.json / blacklist.json
├── prompts.json / recipes.json / tag_templates.json
├── anima_base.json (+history)   # ベース合成の編集履歴
├── artist_notes/covers/weights/favs/chains.json
└── danbooru_cron.json

custom_nodes/Comfinder/data/     # 絵師DBデータ（リポジトリ同梱なし・UIからダウンロード）
```

プラグインフォルダを削除すれば完全アンインストール（索引は次回使用時に再構築）。

Everything lives inside the plugin folder; deleting it fully uninstalls.

---

## 🧩 互換性 / Compatibility

- ComfyUI 0.3x+、Chrome / Edge / Firefox / Safari（モバイル含む）
- サードパーティ依存ゼロ（ComfyUI 内蔵の aiohttp / folder_paths のみ使用）

---

## ❓ FAQ

**Q: 初回 なぜ遅い？ / Why is the first open slow?**
A: 初回はインデックス構築に数分かかります（進捗バー表示）。以降は増分キャッシュで秒開します。
The first index build takes minutes with a visible progress bar; afterwards it's instant.

**Q: NSFW は？ / What about NSFW content?**
A: ギャラリー／絵師DBには成人向けが含まれ得ます。プラグインはフィルタリングしません（Generate ビューには NSFW 表示と剥がしオプションあり）。閲覧の責任は利用者負担。
The gallery and artist DB may include adult content; no filtering is applied (the Generate view has an NSFW indicator and strip option).

**Q: 旧 URL は使える？ / Does the old URL still work?**
A: `/gallery4comfyui/` は `/comfinder/` へリダイレクトされます。ノードの旧名 `Gallery4ComfyUIOpener` も互換維持です。
Yes — legacy URLs and the old node alias keep working.

---

## 🙏 Credits / 謝辞

Originally **Gallery4ComfyUI** by [ainghhh](https://github.com/ainghhh/Gallery-for-ComfyUI) (MIT). Continued and rebranded as **Comfinder** with the swipe triage deck, Generate view, ja/en UI and PWA support.

## ⚖️ License / ライセンス

[MIT](./LICENSE) — 不具合・提案は [Issues](https://github.com/KikuchiMakoto/Comfinder/issues) へ。