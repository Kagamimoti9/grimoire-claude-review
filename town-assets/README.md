# GRIMOIRE 街アセット置き場

街まわりの素材を種類別に集めた保管庫（コピー）。作業用プロジェクト側の原本はそのまま。
整理: 2026-12-06 Muse（Director指示）

## 3d_models/
- houses/hero_house_v3_2/ — 本編の主人公宅 v3.2（ChatGPT作、2026-12-06納品）。GLB＋顔別テクスチャ一式＋README＋validation.json。Godot描画検証済み。法線なし。
- houses/cottage_blue_artfit_v1/ — 普通の民家（青瓦）cottage_blue_artfit_v1.glb。庭シーン採用モデル（Director決定 2026-12-06、旧ファサード民家と入替）。法線なし。
- props/fountain_remake.glb — 噴水リメイク（Work作、2026-12-04）。3D採用判断まで保留中。changes.md 同梱。
- props/plaza_fountain_artfit_v1/ — 中央広場の大型噴水 v1（2026-12-06納品）。八角水盤＋二段受け皿＋金環紋章。水面 Y=.59/1.52/2.25、落水14箇所。法線なし。
- props/plaza_fountain_artfit_v3/ — 大型噴水 v3（2026-12-07納品、v1の差替）。石積みUV・縁石・受け皿UV・金環断面を再構築。水面 Y=.63/1.54/2.34、紋章配置 (0,2.28,0)、全体 5.876×4.61m、組立6,112 tris。法線なし（GLBにNORMAL属性なし＝検証JSONの法線記録と実物は不一致、Godot側生成で対応）。街ビルド v1.3 で採用。
- props/props_solid_v1/ — 街小物 立体再制作 v1（2026-12-07納品、採用判定待ち）。単板ビルボードの直し待ち9分類・10モデルを実体モデル化：屋台×2色（B、11,728／7,680 tris）、荷車（A+B、9,320 tris、奥行2.059m新設計）、井戸（A+B、6,648 tris、中空石積み＋水面＋桶＋瓦屋根）、ベンチ（A+B、2,952 tris、1.60×0.95×0.69m）、街灯（A+B+E、4,040 tris、発光材質＋照明スクリプト godot/street_lamp_fx.gd 同梱・未実行）、花壇（B+D、268 tris、石枠＋土＋既存花PNG交差配置）、掲示板（B+C、3,228 tris、紙デカール4枚のみ平面＝申告通り）、記念碑ステレ（A+B、12,048 tris、側面・背面あり）、賢者像（A+B、15,020 tris、側面・背面あり）。全GLB実測：validation.json の tris・メッシュ数・寸法・min_y=0 と全項目一致、**全プリミティブにNORMAL属性あり**、埋め込み画像＝メッシュ数と同数。単板なのは掲示板の紙・井戸の水面など申告済み要素のみで、構造部は全て厚みあり（側面プレビュー目視でも立体確認）。注意：寸法の一部は再設計値（荷車・ベンチ・花壇）、衝突判定なし、法線マップなし、Godot実機表示・照明スクリプト動作は未検証。賢者像の顔・衣装の質感は作り手自己申告で原画再現に届いていない。旧単板props（pack v1/v2、plaza_decor v2）の置換候補。
- scenery/surroundings.glb — 庭シーンの周囲（木・丘）。
- scenery/cottage_reference_refined.glb — 初期コテージ（庭シーン初版）。

## 2d_assets/
- props_garden_v1/ — 庭シーン小物9点（樽・木箱・ベンチ・街灯・吊り看板・植木鉢・花箱・袋・当たり影）。props v1納品分。
- props_bakery_v1/ — パン屋小物8点（パン木箱・りんご箱・小麦粉袋・看板・樽・花樽・花箱・積み木箱）＋placement.json＋プレビュー。2026-12-06納品。
- characters/hero.png — 主人公スプライト（庭シーン用）。

## floor_materials/
- ground_cobblestone.png / ground_grass.png — 地面テクスチャ2種。
- ground.gdshader — 地面ブレンド用シェーダー（庭シーンのもの）。

## 注意
- 家GLBは両方とも法線データなし。点光源を当てる場合は読み込み時に法線生成が要る。
- 民家のiPhone白飛び問題は解決済み（walk13。原因はGLB埋め込みテクスチャのS3TC圧縮で、iPhoneが読めない形式だった。Web公開時はテクスチャ非圧縮が必須）。

- houses/item_shop_artfit_v1/ — 道具屋 (ChatGPT artfit, 2026-12-06): GLB 5,072 tris, 28 textures, 法線なし（Godot生成）。約8.0×6.0×5.9m。正面=売り場カウンター＋日よけ＋壺看板＋塔。Muse検品済み（正面・側面レンダ確認）
- houses/bakery_artfit_v1/ — パン屋 (ChatGPT artfit, 2026-12-06): GLB 6,389 tris, 22 textures, 法線なし。赤瓦＋パンの看板＋店頭パン棚＋赤白日よけ。Muse検品済み（正面・側面レンダ確認）
- houses/magic_lab_artfit_v1/ — 魔法研究工房 (ChatGPT artfit, 2026-12-06): GLB 10,378 tris, 43 textures, 法線なし。約9.6×6.9×6.9m。紫屋根＋星のバラ窓＋塔＋温室棟。Muse検品済み（正面・側面レンダ確認）
- 2d_assets/chapter1_work_v1/ — 第1章素材一式（ChatGPT Work / Astra軽、2026-12-06）: キャラ絵5・キャラドット5（各24コマ）・モンスター8種（各16コマ）・UIアトラス12部品。Director承認済み。描き直し済み（characters_art/redraw/：エルナ顔・ノア全身・ノア顔、ドット準拠、透過PNG。輪郭に色フリンジあり＝統合時にデフリンジ処理する）。背景は透過未処理（まだら背景のためマッティング処理が必要）
- houses/library_artfit_v1/ — 図書館 (ChatGPT artfit, 2026-12-06): GLB 24,539 tris, 25 textures, 法線なし。約17.4×10.5×12.2m。双子の紫ドーム塔＋星のバラ窓＋開いた本のレリーフ。Muse検品済み（正面・斜めレンダ確認）
- 2d_assets/chapter1_magic_fx/ — 第1章追加魔法FX（ChatGPT Work、2026-12-06）: 35シート全300コマ＋状態アイコン8種。Muse検証済み：全シート寸法＝仕様通り、RGBA透過、セル境界のはみ出し0、空コマなし。そのままGodotに載せられる
- houses/cottage_red_artfit_v1/ — 民家2（赤瓦バリエーション）cottage_red_artfit_v1.glb。家バリエーションとして保存（Director 2026-12-06）。
- houses/cottage_green_artfit_v1/ — 民家3（緑瓦バリエーション）cottage_green_artfit_v1.glb。家バリエーションとして保存（Director 2026-12-06）。
- houses/academy_artfit_v1/ — 養成所 academy_artfit_v1.glb。街の中心施設（Director納品 2026-12-06）。
- 2d_assets/chapter1_core_ui/ — 根幹UI 42項目（新規25＋流用11＋Godot対象6）。Muse検品済（寸法・透過・セル境界、全36ファイル manifest一致）。
- trees/trees_rebuild_v1/ — 樹木6種 再制作版（2026-12-07納品、暫定・Director承認前）。oak_sun/street_tree/fir/blossom/oak_dark/sapling。各GLB=幹枝メッシュ（5,528〜8,344 tris）＋樹冠メッシュ（1,728〜3,496 tris）の2メッシュ構成、テクスチャ各2枚埋め込み、**法線あり**（実測でNORMAL属性確認）。幹・枝は立体（A）、樹冠は複数方向の湾曲面に透過ドット調テクスチャ（D面の集合）でカメラ追従ビルボードではない＝v2.0基準のA＋D構成。原点は根元Y=0、寸法は暫定（oak系 約9.6〜9.8m幅×7.4〜7.6m高、fir 6.0×6.7m、street_tree 5.3×6.1m、sapling 3.8×4.1m）。テクスチャは新規プログラム描画（元絵の貼り付けなし）。manifest の tris・寸法は実測一致。衝突形状なし、Godot実機描画は未検証。旧propsパックの単板樹木の置換候補。
- 2d_assets/flowers_v1/ — 花スプライト10種（2026-12-07納品）。blue/hanging_ivy/hydrangea/lavender/mixed_bed/pink/red/white/wildflower_rocks/yellow。全てRGBA透過PNG（実測：完全透明ピクセル10〜25%、ドット調）。寸法は不揃い（277×220〜653×350）。D区分スプライト。実寸スケール情報なし（配置時に要調整）。
