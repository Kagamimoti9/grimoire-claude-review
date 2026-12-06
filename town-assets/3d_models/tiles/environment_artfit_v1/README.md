# GRIMOIRE 環境タイルセット v1

Director承認の素材見本を基準にした実メッシュ。色テクスチャは references/approved_board.png の切り出し・透視補正・NEAREST拡大を使用。別作品のテクスチャやプログラムで描いた石模様は使用していない。

## Godotへの導入
- glTF 2.0 / GLB、1 unit=1m、Y-up。直線壁はX方向、橋はZ方向。底面中央を基準に配置。
- 石垣・護岸は2mピッチ。手すりは2mピッチ（柱の飾りによる外接寸法2.004m）。L字の内・外は同形状の180度回転版で、必要に応じて回転して使用。
- 石橋の両端の歩行面はY=1.42m、中央Y=2.05m。護岸の歩行面もY=1.42m、手すり上端Y=2m。橋脚を水面より下に設置する。石橋の床幅4m、長さ6m。柱・装飾を含む外接寸法は表参照。
- 水面はY=0の平面、2m角。canal_demoでは水面Y=.10m。静止画4種（基本、流れ、浅瀬風、夜反射）。浅瀬は透過ではなく絵で表現。水の縁のシームレス性・アニメーション未検証。
- 石段は1/4/8段、各段高さ0.15m、踏面0.35m。縁石は踏面より0.10m高い。スロープは長さ2.4m、歩行面高低差0.60m。
- 木橋の端の歩行面Y=.21m、中央Y=.37m。
- 花・ランタン上部は原画からの透過交差平面、柱は3D。発光・炎のアニメーションは別途実装。
- NEARESTを使用。Godotの材質側でもテクスチャフィルターをNearestに設定する。
- 当たり判定、ナビメッシュ、法線マップ、Godot実機表示は未実施。石材の反復、原画の小さな切り出しに起因する粗さ、石橋の裏面等には簡略化あり。

## 検証
全28 GLBをtrimeshで再読み込み。内蔵テクスチャはtexturesのPNGと画素一致を確認。previewsは再読み込みしたモデルをVTKでオフスクリーン描画したもの（Godotではない）。

## モデル一覧
|GLB|外接幅×高さ×奥行 m|三角形|容量 KB|
|---|---|---:|---:|
|balustrade_corner_inner_2m.glb|2.004 × 0.88 × 2.004|228|35.4|
|balustrade_corner_outer_2m.glb|2.004 × 0.88 × 2.004|228|35.4|
|balustrade_end_post.glb|0.384 × 0.88 × 0.384|36|18.1|
|balustrade_straight_2m.glb|2.004 × 0.88 × 0.384|132|30.3|
|canal_demo.glb|12.0 × 2.86 × 10.0|2368|256.5|
|canal_quay_h200_2m.glb|2.0 × 2.0 × 0.5|156|71.8|
|decorative_flower_post.glb|0.57 × 1.62 × 0.57|40|28.7|
|decorative_lantern_post.glb|0.456 × 1.92 × 0.456|40|28.6|
|ramp_rise060_2m.glb|2.0 × 0.7 × 2.4|34|57.9|
|retaining_wall_h050_2m.glb|2.0 × 0.5 × 0.58|72|37.7|
|retaining_wall_h100_2m.glb|2.0 × 1.0 × 0.58|120|43.0|
|retaining_wall_h200_2m.glb|2.0 × 2.0 × 0.58|120|43.0|
|retaining_wall_variant_A_2m.glb|2.0 × 1.0 × 0.58|120|43.0|
|retaining_wall_variant_B_2m.glb|2.0 × 1.0 × 0.58|120|43.0|
|retaining_wall_variant_C_2m.glb|2.0 × 1.0 × 0.58|120|43.1|
|stairs_1_steps_2m.glb|2.0 × 0.25 × 0.35|36|34.6|
|stairs_4_steps_2m.glb|2.0 × 0.7 × 1.4|72|36.5|
|stairs_8_steps_2m.glb|2.0 × 1.3 × 2.8|120|38.5|
|stone_arch_bridge_4x6m.glb|4.036 × 2.86 × 6.096|1060|127.2|
|stone_bridge_geometry.glb|4.036 × 2.86 × 6.096|1060|40.8|
|wall_corner_inner_2m.glb|2.0 × 1.0 × 2.0|48|48.7|
|wall_corner_outer_2m.glb|2.0 × 1.0 × 2.0|48|48.7|
|wall_curve_45deg.glb|1.699 × 1.0 × 0.637|192|38.4|
|water_base_2m.glb|2.0 × 0.0 × 2.0|2|24.9|
|water_flow_2m.glb|2.0 × 0.0 × 2.0|2|28.6|
|water_night_2m.glb|2.0 × 0.0 × 2.0|2|26.3|
|water_shallow_2m.glb|2.0 × 0.0 × 2.0|2|30.8|
|wood_bridge_2x4m.glb|2.0 × 1.113 × 4.0|696|56.3|
