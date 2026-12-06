# GRIMOIRE 地面タイル v4 — 原画投影版

完成ドット絵の素材見本（references/texture_board.png）から直接切り出した画像を使用。v2/v3のプロシージャル石畳は使用していない。灰色版は直近の12×10mの生成見本から別途切り出した。

- models/cobble_[A-D]_2m.glb: 大通り石畳4種、2×2m、厚さ0.12m、上面Y=0、XZ中央原点、12三角形、256×256 PNG。A-Dの石の列の境界を合わせるため原画から7列を切り出してNEARESTで整形、外周2pxを共通化し3pxで接続。反対端の画素一致は検証済みだが視覚的な反復・目地のずれが完全に消えたことは保証しない。
- cobble_gray_2m.glb: 灰褐色版、同寸法。gray_reference_12x10m.glb: 直近の灰色広場見本を1枚に投影した12×10mの比較用モデル。後者は繰り返しタイルではない。
- dirt_2m / grass_2m: 土・草の試作単体（接続見本の素材部分を拡張）。dirt_transition_2m / grass_transition_2m: 石畳と土・草の接続例。四辺のオートタイル互換性は未保証。
- plaza_emblem_2m: 広場の円形紋章。
- curb_straight_2m: 幅2m、奥行0.28m、高さ0.16m。curb_corner_2m: 2m角内のL字縁石。
- single_step_2m_rise_015: 幅2m、踏面0.5m、高さ0.15m。stairs_2m_rise_060: 幅2m、奥行2m、4段・高さ0.60m。ramp_2m_rise_060: 幅・奥行2m、高低差0.60m。段差・縁石は実メッシュ、原画の透視表現をそのまま貼らず、素材部分のみ抽出。
- cobble_test_12x10m: 石畳4種類を30枚連続配置したモデル。
- textures/: GLBに使用したPNGと原画の大型石畳切り出し。references/: 元の見本画像、切り出し、比較用の青屋根民家GLB。
- previews/: trimeshで再読込したGLBをVTKオフスクリーンで描画。生成イラストではない。
- validation.json: 実測寸法、三角形数、GLB内蔵画像の画素一致、sampler等。

Godot: 1 unit=1m、Y-up、NEAREST。必要に応じてインポート後のマテリアルフィルタもNearestへ。平面タイルは地表Y=0、厚さは下方向。段差部品は底面Y=0。接続方向は画像とGLBを確認し90度回転で配置。法線マップ、衝突形状、ナビゲーション、Godot実機、スマホ負荷は未検証または未実装。地面は原画の明暗を維持しているため、追加照明の強さはゲーム内で調整すること。今回の副素材は原画見本の解像度に制約があるため初版扱い。

再制作: python source/build.py; python source/render.py（Pillow, NumPy, trimesh, VTK）。
