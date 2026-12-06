# GRIMOIRE — 街小物 立体再制作 v1（採用判定待ち）

直し待ち9分類・10モデル（屋台2色）。木・花の単体・噴水v3は変更しない。

## 収録
|モデル|方式|構造|
|---|---|---|
|rievel_market_stall / rievel_stall_orange|B|厚み付き曲面布、柱、カウンター、商品、背面の返し|
|rievel_merchant_cart|A+B|中空荷台、両輪、スポーク、軸、取っ手、積荷|
|rievel_well_bright|A+B|中空石積み、水面、巻き上げ軸、桶、瓦屋根|
|rievel_bench_bright|A+B|木製座面・背板、脚、金属の曲線装飾|
|rievel_street_lamp|A+B+E|石台、支柱、ランタン枠、独立発光材質、Godot照明スクリプト（未実行）|
|rievel_flower_planter|B+D|立体石枠と土、既存透過花PNGを交差配置|
|rievel_notice_board|B+C|木製構造、瓦屋根、正面の紙デカール|
|memorial_stele|A+B|台座、厚み付き石板、アーチ、両面紋章|
|sage_statue|A+B|頭・顔・髪・袖・ローブ・背面・手・本・杖を立体化|

## 実装仕様
- Y-up、正面-Z、m単位、底面中央原点、GLBにUV/ベースカラー/頂点法線を内包。全テクスチャNEAREST。
- Godot側でもテクスチャフィルタNearestを指定し、Web向けテクスチャ非圧縮を推奨。
- validation.jsonは実際に書き出したGLBの再読込に基づく。寸法は幅・高さ・奥行きの各キーを参照。
- 元の単板GLBの幅は透視投影された原画の比率に由来するため、荷車は奥行2.059m、ベンチは幅1.60m、花壇は幅1.50mとして再設計。その他の幅・高さは元寸法に合わせた。全奥行きは新規設計。
- 花壇の花と掲示板の紙以外を単板化していない。布屋根・ランタンの面は立体構造に固定されている。
- models/ は納品候補。previews/ は実GLBをtrimesh再読込しVTKでオフスクリーン描画したもの。4方向それぞれの一覧と個別画像。Godotの実行画面ではない。

## 原画・制作方法
参照: Kagamimoti9/grimoire-claude-review の以下の実ファイルを確認。
- town-assets/3d_models/props/rievel_props_pack_v1/{README.md,validation.json,png/}
- town-assets/3d_models/props/rievel_props_pack_v2/{README.md,validation.json,png/}
- town-assets/3d_models/props/plaza_decor_artfit_v2/{README.md,previews/memorial_stele_front.png,previews/sage_statue_front.png,source/build.py}
- town-assets/README.md、docs/grimoire-ch1-asset-master-20261206.md
元絵の木材・砂岩・石材の画素を抽出、パレット量子化したパッチを source/artfit_patches.py に記録。これと新規描画のテクスチャを合成してUVへ適用。花壇にはDirector添付 GRIMOIRE_vegetation_artfit_v1(1).zip の実ファイルを使用（reference/）。他の装飾は形状とテクスチャを新規制作。

**制約**：旧PNG全体の正面投影を維持した改修ではなく、新規モデルによる原画参照・部分テクスチャ方式。賢者像は完全な彫刻として造形したが、旧原画の精細な顔・衣装の質感は再現しきれていない。採用判断待ち。法線マップ・衝突判定・Godot実機表示・照明スクリプトの動作は未検証。リポジトリに書き込み・既存ファイル上書きはしていない。

## 再生成
Python 3、numpy、Pillow、trimesh、vtk を使用。
```
python source/build.py
python source/render.py
```
