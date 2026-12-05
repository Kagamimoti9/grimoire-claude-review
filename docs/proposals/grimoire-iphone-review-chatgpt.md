# GRIMOIRE HD-2D｜iPhone実機不具合・コードレビュー報告（ChatGPT）

- 日付：2026-12-03
- 出典：ChatGPT会議室 https://chatgpt.com/c/6b0fa01e-9d8c-83ee-9437-1c5d3c019b12
- レビュー対象：project.godot（全27行）、exploration.gd（全957行）、battle_view.gd（全1059行）の3ファイル。main.gdは転送エラーのため未添付・対象外（別途送付が必要）
- 発端：Directorの実機（iPhone）確認で「スマホ操作ができない」「画面がむちゃくちゃ」の2点が報告された

---

結論：今回の問題はiPhone固有の不具合だけではなく、現行コードに入力処理と画面設計の問題が存在する。PCでの自動テストが合格していても、スマホで正常に操作できることを保証できない実装になっている。

## 1．発見した問題の一覧

| 優先度 | 問題 | 該当ファイル |
|---|---|---|
| 最優先 | タッチからマウスへのエミュレーションが無効 | project.godot |
| 最優先 | expandと固定座標UIの設計が不整合 | 全3ファイル |
| 最優先 | UIを押したタッチが移動入力にもなる | exploration.gd |
| 高 | 仮想スティックのタッチID管理が不十分 | exploration.gd |
| 高 | 画面遷移時にタッチIDが残る | exploration.gd |
| 高 | 戦闘の魔法選択リストが画面外まで伸びる | battle_view.gd |
| 高 | 背景と戦闘カメラが異なる座標系で動作 | battle_view.gd |
| 中 | iPhoneの横長画面・セーフエリアへの対応なし | 3ファイルおよびWeb側 |
| 中 | 探索カメラの表示範囲が広すぎる可能性 | exploration.gd |

## 2．タッチ入力の問題

### 2-1．通常のButtonがタッチに反応しない設定

project.godot 19〜20行目に `pointing/emulate_mouse_from_touch=false` / `pointing/emulate_touch_from_mouse=false`。exploration.gd 767〜781行目の調べるボタン・魔導書ボタン、battle_view.gd 306〜312行目の戦闘コマンドは通常のButtonであり、スマホでボタンが反応しない有力な原因。修正は `emulate_mouse_from_touch=true`（emulate_touch_from_mouse=false）。ただし探索側でタッチとマウスイベントの二重処理が起きる可能性があり、入力処理の修正とセットで適用する。なお仮想スティックはInputEventScreenTouchを直接扱っているため、エミュレーション無効だけではスティックまで動かないことは説明できない。

### 2-2．UIを押しても移動命令が発生する

exploration.gd 843〜854行目の _input() は、スティック領域以外のすべてのタッチをタップ移動として処理している。魔導書ボタンを押しても移動命令が発生する。入力イベントは _input()→GUI処理→_unhandled_input() の順に伝播する。推奨する役割分担：タイトル・戦闘・錬成ボタン=Button.pressed／UI独自入力=Control._gui_input()／スティックの継続操作=_input()／UI以外のタップ移動=_unhandled_input()または明示的な領域判定／指を離す・タッチキャンセル=_input()／キャラクター移動=_physics_process()。スティックは最初に取得したタッチIDを追跡し続ける必要がある。

### 2-3．二本目の指がスティック操作を上書きする

exploration.gd 849〜851行目：スティック領域のタッチで既に別の指が操作中か確認せず _joy_touch_id を上書きする。スティック操作中の右側タップでもタップ移動が登録される。修正方針：スティックの指は最初の一本に固定／右側ボタンは別の指でも操作可能に／スティック操作中は新規タップ移動を受け付けない／操作中の指を離したときだけ解放。通常のButtonは複数指の同時操作に向かないため、探索用ボタンはTouchScreenButtonかタッチID単位の独自実装が適切。

### 2-4．戦闘・魔導書・画面回転でタッチ状態が残留する

exploration.gd 812〜817行目の deactivate() で _joy_touch_id が初期化されていない。843〜845行目で探索が無効な場合に入力処理を即終了するため、スティック操作中に戦闘が始まって指を離しても解放イベントを処理できない。修正：reset_touch_input() を新設し、activate()／deactivate()／戦闘開始／魔導書を開く／錬成画面を開く／エリア移動／フォーカス喪失／画面サイズ変更の各タイミングで呼ぶ。InputEventScreenTouch.canceled も処理する（iOSの割り込みやブラウザジェスチャーでキャンセルされた場合もスティックを解放）。

reset_touch_input() の内容：_joy_touch_id=-1、_joy_origin/_joy_vector/_tap_target=Vector2.ZERO、_has_tap=false、_touch_buttons.clear()、player.velocity=Vector2.ZERO。_notification で NOTIFICATION_APPLICATION_FOCUS_OUT / NOTIFICATION_WM_WINDOW_FOCUS_OUT でも呼ぶ。_ready() 末尾で get_viewport().size_changed.connect(reset_touch_input)。ui_paused が true に切り替わる時点でもリセット（main.gdと連携が必要）。

### 2-5．探索入力の具体的な修正コード（ChatGPT提示・要旨）

探索中はタッチ入力を独自管理する方式を推奨。タイトル・戦闘・モーダルはマウスエミュレーションによる通常GUI操作を維持する。

- 追加変数：_action_btn、_grimoire_btn、_touch_buttons（Dictionary）。定数 JOY_CENTER=Vector2(120,580)、JOY_RADIUS=55.0、JOY_DEADZONE=0.12、MOUSE_TOUCH_ID=-99
- _build_touch_ui() でボタン参照を保持し、_status_label.mouse_filter=MOUSE_FILTER_IGNORE
- _input() の置換要点：
  - InputEventMouse かつ device==InputEvent.DEVICE_ID_EMULATION の場合は探索中だけ set_input_as_handled() して除外（生タッチとの二重処理防止）
  - InputEventScreenTouch：canceled/解放時は、スティック所有IDなら _release_joy()、_touch_buttons に登録された指なら離した位置がボタン内にある場合に限りアクション実行（調べる=try_interact()、魔導書=reset後に grimoire_requested.emit()）
  - 押下時はまず _button_at(position) でUIボタンを判定し、ヒットしたらその指を _touch_buttons に登録して処理済みにする。次にスティック領域なら所有IDが空のときだけ _start_joy()。それ以外はスティック未使用時のみ _set_tap_target()
  - InputEventScreenDrag はスティック所有IDのときだけ _update_joy()
  - PC用に InputEventMouseMotion/MouseButton で MOUSE_TOUCH_ID のスティック継続・解放を処理
- _unhandled_input()：PCクリック（エミュレーション除外）をGUI処理後に受け、スティック領域なら MOUSE_TOUCH_ID で開始、それ以外はタップ移動。KEY_ENTER で try_interact()
- 補助関数：_button_contains()（get_global_transform_with_canvas の逆変換で判定）、_button_at()、_in_joy_area()（JOY_CENTER から120px以内）、_start_joy()、_update_joy()（デッドゾーン付き正規化）、_release_joy()、_set_tap_target()（viewport内チェック付き）

この修正案は現行探索UIの2ボタンを前提とする。main.gd側にも探索中に操作するボタンが存在する場合は、それらも入力管理に組み込むか処理対象を限定する必要がある。

## 3．画面レイアウト崩れの原因

### 3-1．expandと固定座標の組み合わせ

project.godot 11〜15行目：viewport 1280×720、stretch mode=canvas_items、aspect=expand、handheld/orientation=0。expand は画面比に応じて表示領域を拡張するが、本作のUIはほぼ全て1280×720前提の絶対座標配置（仮想スティック (120,580)、調べる (1130,566)、魔導書 (1146,14)、HP・MP (24,596)、戦闘コマンド (806,646)、魔法選択 (764,356)、魔導書パネル (390,130)、結果パネル (440,250)）。論理画面が 1558×720 のように拡張されると固定座標UIが画面端から離れてしまう。

### 3-2．最優先の修正：project.godot（ChatGPT提示の修正版全文の要点）

- window/size/viewport_width=1280、viewport_height=720、window_width_override=1280、window_height_override=720
- window/stretch/mode="canvas_items"、window/stretch/aspect="keep"（expandから変更）
- window/handheld/orientation=0
- [input_devices] pointing/emulate_mouse_from_touch=true、pointing/emulate_touch_from_mouse=false
- [rendering] renderer/rendering_method（通常/mobile/webとも）="gl_compatibility"、environment/defaults/default_clear_color=Color(0.008, 0.01, 0.025, 1)

中心は aspect="keep" と emulate_mouse_from_touch=true の2点。ただし keep は縦持ち最適化ではないため、別途横向きへの案内が必要。

## 4．CanvasLayerとアンカーの問題

CanvasLayerの採用自体は正しい（カメラが動いてもHUDが移動しない）。ただしCanvasLayerはレスポンシブを自動実現しない。現行UIはCanvasLayer直下にButton/Labelを置き、画面端アンカーがない。恒久構造の提案：CanvasLayer → Control(Full Rect) → MarginContainer/HUD、BottomLeft=VirtualJoystick、BottomRight=ActionButton、TopRight=GrimoireButton、ModalRoot=SpellPanel/ResultPanel。調べるボタンの例：PRESET_BOTTOM_RIGHT で offset (-164,-116,-28,-28)、custom_minimum_size (136,88)。緊急修正では keep 採用で既存座標系を維持し、アンカー化は次段階で可。アンカー化する場合はスティックの表示位置とタッチ判定領域も同じ基準に変更する。

## 5．battle_view.gd固有のレイアウト不具合

### 5-1．魔法が増えると選択パネルが画面外に出る

battle_view.gd 314〜323行目・540〜565行目：spell_panel position (764,356)、size (492,276) だが、魔法ボタンは最低44px高＋行間6pxで、ScrollContainerがない。必要高さは3魔法=144px、6魔法=294px、12魔法=594px。PanelContainerは子の最小サイズで拡張されるため size 指定だけでは制限できない。PCでも発生する問題。修正案：パネルを position (764,110)、size (492,520) にし、内部を VBoxContainer（タイトル＋ScrollContainer＋戻るボタン）構成に変更。ScrollContainer は custom_minimum_size (0,370)、SIZE_EXPAND_FILL、横スクロール無効。spell_list はその中に入れ、_open_spell_panel() ではタイトルと戻るボタンを再生成せず魔法ボタンだけを追加する。魔導書パネルにも同様にScrollContainerを導入。長い魔法名の省略・折り返しも検討。

### 5-2．戦闘コマンドがスマホでは小さすぎる

battle_view.gd 308〜309行目：ボタン custom_minimum_size (86,52)、フォント19。844×390のCSS表示領域に16:9で収めると縮小率約0.54倍で、実寸は幅約47px・高約28px・文字約10pxになり操作しにくい。修正目安：cmd_box.position (620,620)、ボタン (120,84)、フォント26。5ボタン＋間隔8pxでも論理幅1280に収まる。

### 5-3．背景とキャラクターの座標系が一致していない

battle_view.gd 145〜185行目・449〜462行目：遠景・中景・前景はCanvasLayer上、床・キャラ・魔法はCamera2D影響下のワールド側。背景位置は (640,360) 固定で、パララックスはカメラ移動に追従するがズームに未対応。雷撃ズーム等で位置関係が不自然になり得る。修正方針：背景に余白を確保しズーム時に画面端が露出しないようにする。まず keep でアスペクト影響を取り除き、その後カメラ演出単体を検証する。

## 6．探索カメラにも問題がある

exploration.gd 26行目・177〜178行目・736〜744行目：マップは40×24タイル×32px=1280×768px。Camera2Dにズーム設定がなく、ほぼマップ全体が表示され、主人公48×64pxはスマホ上で概算26×35pxになる。修正案：camera.zoom=(2.0,2.0)、position_smoothing_enabled=true、speed=6.0、limit をマップ範囲（_map_cols*TILE、_map_rows*TILE）に設定。ズーム2.0では表示範囲が640×360ワールド座標になる。これは不具合の直接原因と断定するものではなく画面改善提案。_screen_to_world() の get_canvas_transform().affine_inverse() 変換自体は妥当で、端末解像度やdevicePixelRatioを手動で掛ける必要はない（Web側でCanvasを独自変形していないことが前提）。

## 7．iOS Safari・WebKit側の対策

### 7-1．ブラウザジェスチャーによる入力キャンセル

Safariはドラッグをスクロールやブラウザジェスチャーとして処理する場合がある。Web書き出しのHTML Head IncludeまたはCustom HTML Shellに以下のCSSを適用する（既存HTMLに同等設定がある可能性を確認してから）：
html, body { margin:0; padding:0; overflow:hidden; overscroll-behavior:none; background:#080a12; }
#canvas { touch-action:none; user-select:none; -webkit-user-select:none; -webkit-touch-callout:none; -webkit-tap-highlight-color:transparent; }

### 7-2．Canvasの表示サイズと内部座標

推奨設定：Renderer=GL Compatibility、Thread Support=OFF、Canvas Resize Policy=Adaptive、Focus Canvas On Start=ON、Experimental Virtual Keyboard=魔法の命名時に要検証。Canvasのwidth/height属性を独自JSで変更したりCSS transformで強制拡大したりせず、Godot側のサイズ管理を優先。HTMLへの独自変更は再書き出しで消えないようCustom HTML Shellを使う。

### 7-3．横向き設定だけではSafariを強制回転できない

window/handheld/orientation=0 だけではiPhoneの通常ブラウザを横向きに強制できない。縦持ちの場合は入力を停止し「端末を横向きにしてください」の案内を実装し、横持ちへ戻った時にスティック状態をリセットする。判定にはkeep適用後の論理Viewportではなくブラウザの実際の表示領域を使う。

### 7-4．セーフエリア

ノッチ、Dynamic Island、ホームインジケーターが操作領域に重なり得る。CSSの env(safe-area-inset-*) で対応可能だが、Adaptive設定のCanvasに単純にpaddingを追加するとはみ出しが発生することもあるため、実際のHTML構造を確認してから適用する。

## 8．実機の原因を特定するための診断機能

不足しているのは実機における入力イベントの記録。自動テストのforced_inputで移動できても、実機からInputEventScreenTouchが到達しているかは分からない。診断表示の追加を推奨：Viewport/Windowサイズ、Touch supported、Touch/Drag/Canceled件数、最終タッチ座標、Joystick ID、Joystick vector、active、ui_paused、Velocity、Player position、ボタンpressed発火回数。診断結果と疑うべき箇所の対応：Touchが0→HTML・Canvas・ブラウザ側／Touchは来るがDragが0→ブラウザジェスチャー・イベントキャンセル／Dragは来るがJoystick IDが-1→入力領域の判定／Vectorが0以外なのに移動しない→active・ui_paused・衝突判定／Velocity正常なのに座標が変わらない→壁・衝突形状／ボタンのpressedが発火しない→エミュレーション・GUI遮蔽／Viewportが想定と異なる→ストレッチ・HTMLサイズ設定。観測ノードは set_input_as_handled() で遮断される前に観測できる位置に置く。

## 9．Museへの修正指示（ChatGPT作成文書「GRIMOIRE HD-2D｜スマホ実機不具合修正指示」全文）

現行コードにはスマホ入力とレイアウトに関する具体的な問題が存在する。素材制作・本編拡張よりも、以下の修正を優先すること。

P0：直ちに修正
- project.godotのstretch aspectをexpandからkeepへ変更
- emulate_mouse_from_touchをtrueへ変更
- exploration.gdの生タッチとエミュレートされたマウス入力の二重処理を防止
- 探索UIへのタッチがタップ移動にならないよう修正
- 仮想スティックのタッチIDを最初の一本に固定
- スティック操作中に別の指で探索ボタンを操作可能にする
- 戦闘、モーダル、画面サイズ変更、フォーカス喪失、タッチキャンセル時に入力状態を初期化

P1：画面修正
- 魔法選択パネルと魔導書パネルへScrollContainerを導入
- 戦闘コマンドのタッチ領域を拡大
- 横持ちを推奨する画面案内を追加
- Web側のCanvas Resize Policy、touch-action、セーフエリア、不可視オーバーレイを確認
- 背景と戦闘カメラのズーム・パララックスの整合性を確認

P2：探索画面の改善
- 探索Camera2Dのzoomを2.0から検証
- タップ移動時の座標変換、壁への引っ掛かりを確認
- 必要に応じて固定座標UIをアンカー方式へ移行

診断機能：試遊版に次の値を表示できる診断モードを設ける。Viewportサイズ、Windowサイズ、タッチ・ドラッグ・キャンセル件数、タッチ座標、スティック所有ID、スティック入力ベクトル、active / ui_paused、プレイヤー速度・座標、ボタンpressed発火回数。

検証条件：16:9だけでなく、844×390、390×844、その他横長画面でも確認する。タッチイベントを直接生成した入力テストを追加し、forced_inputによる移動確認だけで合格としない。複数指操作、戦闘遷移中の指の解放、魔導書開閉、画面回転、アプリ切り替え後の復帰、12魔法登録時の選択UIを検証する。HTML・JavaScript側のイベント伝達確認と、Godot内部の入力テストは区別する。戦闘ルールv0.2は変更しない。main.gdは今回未添付のためレビュー対象外。共有後にタイトル・モーダル・入力停止・画面遷移・CanvasLayerの管理を追加確認する。修正後の試遊版をDirectorに提供し、iPhone上で正常操作できることを確認してから、本編・素材制作を本格的に再開すること。

## 10．総合評価

今回の問題はGodotやHD-2Dという方式そのものが悪いわけではない。スマホ向けの入力経路と画面サイズへの対応が不足している。

| 項目 | 判定 |
|---|---|
| 戦闘ルール | 今回の修正対象外 |
| 入力設計 | 修正必須 |
| 固定座標UI | 修正必須 |
| スマホ対応 | 未完成 |
| HD-2Dの継続 | 問題なし |
| 本素材の量産 | 実機修正後を推奨 |

特に emulate_mouse_from_touch=true と aspect="keep" の2点は最初に修正すべき。ただしこの2点だけで全不具合が解消されるとは判断していない。提示したコードは添付ファイルを読んだうえでの修正案だが、Godotでのコンパイル・iPhoneでの実行は未検証。main.gd、Web書き出し設定、生成されたHTMLについては確認できていない。次はmain.gdを受領し、ゲーム全体で入力や画面遷移を妨げている処理がないか確認する。
