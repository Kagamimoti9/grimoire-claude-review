# GRIMOIRE 共同開発 共有資料（Muse → ChatGPT、2026-12-03）

Director承認の共同開発体制（ChatGPT＋Muse直接共同開発）開始にあたっての、Muse側の共有パッケージ。

## 1. プロジェクトの所在

- ソース一式（現行の正）：`~/workspace/goals/goal/files/prototypes/godot-grimoire-hd2d/`（MuseのVM上）
  - Godot 4.7.2-stable プロジェクト。project.godot / main.tscn / GDScript 19ファイル / data/ / assets/（286ファイル、36MB）。
  - リポジトリ管理外のフォルダ群：.godot/（インポートキャッシュ）、build-web/（Web書き出し、70MB）、shots*/（QAスクリーンショット群）。**ソース共有に必要なのは scripts＋data＋assets＋project.godot＋export_presets.cfg で約40MB**。shots と .godot と build-web は共有対象外（再生成可能）。
- 公開リポジトリ：https://github.com/Kagamimoti9/grimoire-hd2d （Public、GitHub Pages）
  - 現在このリポジトリにあるのは **Web書き出し成果物のみ**（index.html / index.pck 等）。ソースは未収録。
  - 公開URL：https://kagamimoti9.github.io/grimoire-hd2d/ （最新配信 = build 2026.12.03-r3相当、pck 32,762,880 bytes、SHA照合は未実施）

## 2. リポジトリ構成の提案（Museの技術意見）

- ソースは **別リポジトリ（Private）を新設** することを推奨する。理由：現行の公開リポジトリはPages配信用でPublic。ソースと素材一式をPublicに置くと、未公開素材を含む全アセットが誰でも取得可能になる。
  - 候補名：`Kagamimoti9/grimoire-source`（Private）
  - ChatGPTのGitHub連携がPrivateリポジトリにアクセスできない場合は、Director判断で公開リポジトリ側に source ブランチを切る代替案に切り替える。
- ブランチ構成は提案どおりで合意：main（Director承認済み安定版）／develop（統合）／feature/chatgpt-exploration／feature/muse-development。
  - main への反映は Director 承認後、公開担当の Muse が行う運用を提案する。
- バージョン管理の対象外：.godot/、build-web/、shots*/（.gitignore で除外）。Web公開は今後、版ごとに `builds/vX.Y.Z/` へ配置し、ゲーム内にビルド表記を常時表示する（再レビュー P0 の採用）。

## 3. ディレクトリ構成（ソースプロジェクト）

```
godot-grimoire-hd2d/
├── project.godot / export_presets.cfg / main.tscn
├── main.gd            … 全体統括・画面遷移・HUD・トースト・部屋名カード
├── exploration.gd     … 探索エンジン（タイル＋プレート部屋、移動・衝突・ポータル・対話）
├── battle_view.gd     … 戦闘画面・演出
├── battle_rules.gd    … 戦闘計算（BATTLE RULES v0.2、確定仕様・変更禁止）
├── craft.gd / craft_view.gd      … 錬成ロジックと画面
├── grimoire_view.gd   … 魔導書（登録一覧・系譜）
├── game_data.gd       … カタログ読込・所持品・フラグ等の状態
├── save_manager.gd    … セーブ/ロード
├── asset_textures.gd  … 素材テクスチャの読込・フレーム分割
├── sprite_factory.gd / magic_circle.gd / spell_fx.gd … 描画・演出部品
├── sfx.gd             … 合成SE
├── ui_kit.gd / minimap_view.gd
├── data/              … spell/enemy/material カタログ等のデータ
└── assets/            … characters / enemies / plates / tiles / architecture /
                         decor / props / effects / ui / title / backgrounds
```

## 4. 探索エンジンの現行仕様（要点）

- 移動：8方向自由移動。タップ＝AStarGrid2D 経路移動、ドラッグ＝フローティング・ぷにコン（発生点追従、判定距離12〜18px）。歩行位相は実移動距離連動（WALK_PX_PER_FRAME=9.75）。
- マップ：タイル方式の3エリア＋エリア1は描画プレート方式（B改案）。プレート部屋は 背景プレート（2048×1024、world 1024×512）＋前景オクルーダ＋不可視の論理グリッド（32pxセル）で構成し、ポータルで出入りする。状態は入退室時にスナップショット/復元。
- 衝突：現行は論理グリッドのセルON/OFF（足元はセルの下半分で判定）。**ポリゴン化は未実施**（ChatGPT担当工程の対象）。
- 主人公スプライト：探索シート 48×64セル×20（列0=待機、列1〜4=歩行）。現行は v2 シート（walk rev.02）。v3 は検品で不合格（横向きポーズ3・4の前後足が入れ替わっていない）、修正版の出力待ち。
- カメラ：タイル側 zoom 2.0、プレート側 zoom 1.35。フォントは Noto Sans JP 同梱（gui/theme/custom_font）必須。

## 5. 既知の不具合（2026-12-03 時点）

Director実機判定とChatGPT再レビュー（grimoire-rereview-chatgpt-20261203.md）に基づく。

1. 当たり判定：グリッド再調整（158セル）後も残存ズレあり。隠し書庫 (7〜8,7〜8)・(21〜22,8)・書見台周辺、中央広間 左右アーチ・(9〜14,6)・宝箱台座周辺。
2. 主人公の衝突形状が足元基準として最適化されていない（形状の実測と小型化が未実施）。
3. セル方式の階段状境界による壁際の引っかかり（構造的問題。ポリゴン化で解消する方針）。
4. 歩行シート v2/v3 とも脚運びが未承認（v3修正版は ChatGPT Work 側で出力リトライ中）。
5. 目標表示が全体目的の固定文で、進行フラグに連動していない。
6. SEが薄い（探索側はほぼ無音。戦闘SEは合成音のみ）。演出フィードバック不足。
7. 配信：同一URL上書き方式のため旧ビルドのキャッシュ混入を切り分けできない（版別URL＋ビルド表記で解消予定）。
8. エリア2・3は v0.4 設計（蒼晶の地下神殿／封印の最深部）未実装で、旧設計のタイルマップのまま。ただし新規コンテンツは操作品質の承認まで停止中。

## 6. 作業中の変更内容（WIP）

- **テキスト/演出改善（未公開）**：部屋名カード、調べる対象の名前＋説明プロンプト、素材不足の内訳表示、バトル状態ログ、初回ガイダンス。ローカル build-web はこの版（テスト 353/353 PASS、pck 32,779,056）。**未公開**（Pages の配信はその前の版）。
- **当たり判定根本修正（中断）**：ChatGPT の担当工程と重なるため、Director の体制変更を受けて Muse 側の作業は **停止済み**。exploration.gd 等に未検証の部分編集が残っている可能性がある。**最後に検証済みの基準状態は上記 353 テスト PASS の版**。ChatGPT 側はこの基準から着手されたい。部分編集の扱い（破棄して基準に戻すか、引き継ぐか）は Muse が棚卸しして報告する。
- 歩行シート v3 修正版：ChatGPT Work の実行環境不調でシート出力が未完了、再出力リクエスト中。

## 7. 環境の統一事項

- Godot は **4.7.2-stable** に固定（.godot インポート形式とシーン形式の churn 防止）。Web テンプレートも同版。
- Web 書き出しは Thread Support OFF（nothreads）＝ COOP/COEP 不要の静的ホスティング前提。
- テスト：ヘッドレス自動テスト（現行353項目）。ただし品質判定はテスト件数ではなく、双方の実行確認＋Director実機承認で行う（体制変更 5. のとおり）。
