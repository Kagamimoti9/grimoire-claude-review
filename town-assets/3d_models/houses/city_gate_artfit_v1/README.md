# GRIMOIRE 街門・衛兵詰所 v1

正面原画から形状を逆算した外観モデル。Y-up、正面 -Z、単位m、地面Y=0。実測外接寸法20.30×5.81×10.38m（幅×奥行×高さ、旗を含む）。中央開口幅3.92m、肩高さ2.632m、頂点高さ4.382m。門の開口は前後に貫通する。中央通路の床は街側の地形で用意する。

## Godot導入
- city_gate_assembled_v1.glb: 閉門状態。body / door_left / door_right の親ノードあり。door_left / door_right は蝶番を原点に持つ。
- city_gate_body_v1.glb: 扉なしの建物。
- city_gate_door_left.glb / city_gate_door_right.glb: 独立扉。位置はそれぞれ(-1.96,0,-1.95)、(1.96,0,-1.95)。閉門 rotation.y=0。前方（-Z）へ開く場合は左+90°、右-90°。実モデルで開いた状態を描画済み。アニメーション自体は含まない。
- city_wall_module_4m.glb: 4mピッチの直線城壁。中心をx=±12m、z=0に配置して門の城壁芯端x=±10mに接続、以降4mずつ延長。高さ5.42m。屋根の庇は端より0.15m張り出す。
- city_gate_geometry_v1.glb: 無地モデル。

## 制作・検証
原画から切り出した石材、紋章、窓、扉、瓦を内蔵。NEAREST。衛兵・樽・木箱・街灯・地面は含まない。背面原画は門が塞がっていたため、石材と矢狭間を用いて開口のある背面に再構築。側面原画の長い壁は別モジュールにし、塔・詰所の奥行きは近似した。原画の屋根瓦の立体感、装飾や植栽は一部簡略化。巡回通路は外観用で、塔・詰所内装、通行用階段、コリジョン、ナビゲーション、Godot実行確認、スマホ負荷測定は未実施。

previews/ はVTKで実GLBを読み込み、内蔵テクスチャを使用した画像。rear.png は扉を非表示にした状態、doors_rotated.png は独立扉を90°回転させた状態。validation.json に実測値と検証結果。source/build.py、source/render.py で再制作可能（Python、trimesh、Pillow、NumPy、VTK）。
