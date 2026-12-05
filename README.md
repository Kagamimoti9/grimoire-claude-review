# GRIMOIRE — 仕様書・素材アーカイブ（レビュー用）

AIゲームスタジオの新作RPG「GRIMOIRE」の仕様書と素材を、外部レビュー用にまとめたリポジトリ。
最終決定権はDirector（人間）にあり、本リポジトリの内容はレビュー対象のスナップショット（2026-12-06時点）。

## 構成
- `docs/` — 仕様書一式
  - `docs/charter-v1.0.md` — プロジェクト憲章
  - `docs/proposals/` — 企画書・詳細設計・数値表・監査記録（61本）
    - 正典は `grimoire-integrated-plan-v1.0-20261203.md`（統合企画書v1.0）
    - 本番仕様は `grimoire-production-v2.0-20261203.md`、数値の正は敵数値v1.1（Plan C）
    - 仕様の優先順位: Director裁定 > 統合企画書v1.0 > 承認済み補足（敵数値v1.1等） > 本番仕様v2.0 > 未承認ドラフト
  - `docs/research/` — 市場調査
  - `docs/references/` — 目標画（HD-2D目標シーン画、戦闘モック、街モック等）
- `production-assets/` — 2D本編の素材（プレート、キャラクター、敵、エフェクト、UI等 241点）
- `town-assets/` — 街まわりの3D/2D素材
  - `3d_models/houses/hero_house_v3_2/` — 本編の主人公宅v3.2（GLB＋テクスチャ）
  - `3d_models/houses/cottage_blue_artfit_v1/` — 普通の民家（青瓦GLB、庭シーン採用・旧ファサード民家と入替 2026-12-06）
  - `3d_models/houses/cottage_red_artfit_v1/` — 民家2（赤瓦バリエーション）
  - `3d_models/houses/cottage_green_artfit_v1/` — 民家3（緑瓦バリエーション）
  - `3d_models/houses/item_shop_artfit_v1/` — 道具屋（5,072 tris）
  - `3d_models/houses/bakery_artfit_v1/` — パン屋（6,389 tris）
  - `3d_models/houses/magic_lab_artfit_v1/` — 魔法研究工房（10,378 tris）
  - `3d_models/houses/library_artfit_v1/` — 図書館（24,539 tris）
  - `3d_models/houses/academy_artfit_v1/` — 養成所（全施設揃った 2026-12-06）
  - `3d_models/props/` `3d_models/scenery/` — 噴水、周囲モデル
  - `2d_assets/` — 小物PNG（庭v1、パン屋v1）、主人公スプライト
  - `floor_materials/` — 地面テクスチャとシェーダー

## ゲーム概要
ダンジョン探索＋演出重視のターン制バトル。魔法研究・育成RPG。
ループ: 強い敵 → 研究 → 新しい魔法を作って命名 → 威力を目撃 → グリモワールに記録。
開始魔法は炎・氷・雷。スタミナなし。Godot製、スマホWeb優先。

## 現状メモ
- 2D本編: 第1章の完成作業中（クラスメイト4人の公式絵・卒業写真・図書館/市場/住宅街プレート統合済み）。
- 3Dライン: 2D第1章の完成後に採用判断。民家GLBは法線データなし（点光源利用時は要生成）。
- 民家モデルのiPhone Web表示の壁白飛びは解決済み（walk13。原因はGLB埋め込みテクスチャのS3TC圧縮。Web公開時はテクスチャ非圧縮が必須）。
- 制作原則の変更（Director裁定 2026-12-06 06:27–06:29）：「背景歩き」（描画プレートの上を歩く方式）は原則禁止。環境は3Dタイルで構築し2Dキャラ等を配置する本来のHD-2D構造。エンカウントはランダム。詳細は `docs/grimoire-ch1-asset-master-20261206.md` §0・§3 および `docs/proposals/grimoire-env-design-v2-20261206.md`。旧プレート歩行方式の提案書（`grimoire-dungeon-method-20261206.md`）は不採用。
