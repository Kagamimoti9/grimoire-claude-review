# GRIMOIRE 大型噴水 artfit v3
初代の八角水盤・二段の受け皿・金環・青い菱形魔石の構成を維持し、石造本体、金環の断面、UV、落水を再構築。単位 m、Y-up、正面 -Z、底面中心原点。

## 納品・Godot配置
- fountain_assembled_v3.glb: 全体の静止表示用。分離部品とは二重配置しない。
- fountain_body_v3.glb: 石造本体と魔導紋章。水面・落水なし。
- fountain_stone_v3.glb: 石造本体のみ。fountain_armillary.glb を (0,2.28,0) に配置。紋章の原点は台座底面、Y軸回転可能。
- fountain_water_surfaces.glb / fountain_waterfalls_fx.glb: 全体と同一原点で重ねる。水面高さ Y=.63/1.54/2.34 m、落水14箇所。
- 個別部品: basin (0,0,0)、middle_column (0,.12,0)、middle_bowl (0,1.12,0)、upper_column (0,1.36,0)、upper_bowl (0,2.0,0)。
- テクスチャはGLB内蔵、NEAREST。Godotでインポート後もフィルタと透明設定を確認。

## V3の修正
承認された approved_v3.png から水盤の正面石積み、対応する縁石の上面と側面、紋章、受け皿を抽出。八角形の各側面を6区画とし、石積みのUVは各面全体で連続、縁石は上面と側面で同じU境界を使用。縁石の二重線を避けるため単一の目地を補正。受け皿の下部2帯のUVを連続化。旧版の金属環・魔石・水流・水面、部品座標は維持。柱等の一部には旧版の補助石材を使用。原画の完全再現ではなく、背面の石積みは共通。石材の自然な目地・反復は残る。sprites/fountain_full_v3.png は承認原画のRGBAコピーであり3Dとは別の代替素材。

## 検証
validation.json に12 GLBの再読込・実測寸法・三角形数・内蔵画像の画素一致・NEAREST・有限頂点法線を記録。previews は再読込GLBをVTKで描画した画像と同条件の比較・拡大。Godot実行、当たり判定、法線マップ、落水アニメーションは未実施。水は静止テクスチャと透過メッシュ。

## 再生成
Python 3 / numpy / Pillow / OpenCV / trimesh / VTK。python source/build.py、python source/render.py。
