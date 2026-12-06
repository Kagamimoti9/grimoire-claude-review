# GRIMOIRE 古代遺跡・試験遺跡入口 v1

## 納品
- models/trial_ruins_assembled_v1.glb: 本体＋魔法文字・紋章発光面＋燭台。
- models/trial_ruins_body_v1.glb: 建物本体のみ。
- models/trial_ruins_magic_glow.glb: 発光オーバーレイ（本体と同じ原点）。
- models/trial_ruins_braziers.glb: 炎なし燭台2基（本体と同じ原点）。
- models/trial_ruins_rubble.glb: 独立瓦礫3個、別配置。
- models/trial_ruins_geometry_v1.glb: 無地確認用。

## 導入
1 unit = 1 m / Y-up / 正面 -Z。最低点Y=0。建物の中心付近を原点とした。中央入口幅3.075 m、床上の開口高3.7375 m、床高1.15 m。入口の奥は背面原画に合わせて閉じた壁とした。迷宮への遷移は推奨座標 (0, 1.15, 2.5) 付近にArea3Dを設定。入口階段は3段。プレイヤーの当たり判定や階段移動はMuse側で調整する。

## 制作・検証
四面原画から壁面一体型テクスチャを切り出し、開口をポリゴンから除去。アーチの奥行き、石柱、段状屋根、内部アーチ、階段を立体化。原画間で側面の奥行き・アーチ数が異なるため左右を共通寸法に補正、背面上部を8%低くした。屋根と瓦礫、経年欠損は簡略化。原画の地面置き小物は除外。魔法文字の原画の青い色味は本体にも残り、追加発光のみ独立制御可能。炎は別途FX。側面テクスチャのアーチ位置に一部近似あり。NEAREST・繰り返しUV。Godot側でテクスチャフィルタをNearestに設定。発光マテリアルはGodot側で確認。

GLBの再読み込み、内蔵画像の画素照合、VTKによる実モデル6視点描画を実施。Godotの起動・衝突・移動・発光は未検証。詳細はvalidation.json。source/build.py と render.py にて再構築可能（Python、NumPy、Pillow、OpenCV、Shapely 2.1、trimesh、VTK）。
