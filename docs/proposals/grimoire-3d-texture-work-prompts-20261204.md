# v4テクスチャ生成プロンプト｜Work引き継ぎ用

出典：ChatGPT通常チャット「HD2D構成の比較」2026-12-04 12:41 の引き継ぎ回答。
注意（向こうの申告）：v4で実際に内部使用されたプロンプト全文は取得できなかった（会話型の画像生成は指示を内部構成する方式で原文が残らない）。以下はv4の制作条件・生成画像・実際の適用工程に基づく「再構成版」であり、原文の完全な転載ではない。改善提案（§4）を含む。Workでは、この内容に加えてDirector承認済みの完成絵（街角シーン）と民家単体絵を必ず添付すること。

## 1. 全素材共通のスタイル指定

Create a production-ready, hand-painted HD-2D fantasy RPG texture for GRIMOIRE.

The attached approved morning town scene is the definitive visual target. The attached individual cottage illustration is the minimum quality line. Match the painterly environmental art style of the approved illustrations: rich brushwork, carefully layered colors, restrained saturation, and natural material detail.

Combine sophisticated hand-painted environmental art with the visual readability of high-quality pixel art. Do not imitate the exaggerated chunkiness, low resolution, or artificial pixel grid of retro pixel art.

Every surface must contain deliberate material detail, visible brush strokes, subtle color transitions, and restrained wear. Avoid flat color, empty areas, and random noise.

Use a consistent upper-left diagonal lighting convention for local material shading across all textures. This is local shading only.

Do not bake the golden morning sunlight itself into the textures. Preserve the distinction between intrinsic material shading and the engine's lighting.

The texture must look convincing when applied to an actual 3D model, not only when viewed as a standalone image.

Generate only the requested flat texture, viewed directly perpendicular to the surface, edge to edge. Do not add backgrounds, characters, props, scenes, frames, UI elements, text, or presentation layouts.

## 2. ネガティブ指定

v4の失敗を踏まえ、Workでは以下を全素材に共通適用することを推奨。

Avoid:

Photorealistic photography or conventional realistic PBR game textures.

Generic low-poly, cartoon, voxel, or Minecraft-like materials.

Flat pastel-colored surfaces.

Uniform coloring and mechanically repeated patterns.

Random fine-grained noise used as a substitute for painted detail.

Excessive dirt, yellow speckles, stains, or damaged plaster.

Plastic-looking stone, wood, or roofing.

Excessively smooth gradients and blurred brushwork.

Thick black cartoon outlines.

Overly saturated orange wood.

Pure white plaster.

Metallic-looking slate tiles.

Baked golden sunlight, strong specular highlights, lens flare, bloom, or long directional cast shadows.

Perspective distortion or isometric projection.

Unrequested architectural elements.

Changes to the existing positions, dimensions, or silhouettes of windows, doors, beams, and pillars.

Text, labels, watermarks, borders, or asset showcase layouts.

## 3. 個別生成プロンプト（8素材）

以下の各プロンプトに、共通スタイル指定とネガティブ指定を追加して使用すること。

### 01｜正面アトラス
cottage_front_hd2d.png / 最終解像度 512×448 px / Nearest Clamp

Create a highly detailed, clean, hand-painted HD-2D medieval cottage front facade texture.

Use the attached original front facade texture as a STRICT spatial layout reference. Preserve the exact positions, proportions, and dimensions of the timber framing, windows, door, and stone foundation. Do not redesign the architecture or move any structural element.

Repaint the facade to match the approved individual cottage illustration and morning town scene.

The plaster must be warm ivory cream with overlapping painterly brush strokes, subtle ochre and muted gray-beige shading, and restrained tonal variation. It must remain visibly hand-painted without appearing dirty or stained.

The timber framing must feature rich aged honey-brown oak, visible wood grain, worn edges, small chips, and subtle tonal variation.

Paint convincing shadow bands beneath horizontal beams and window sills. Give the recessed windows a sense of depth through carefully shaded inner edges.

The windows must feature deep blue glass with subtle painted reflections and carefully defined wooden frames and diamond-pattern leaded glass.

The central wooden door must show individual boards, grain, knots, aged metal fittings, and recessed panel edges.

The stone foundation must feature irregular hand-cut stones with visible bevels, recessed mortar joints, and subtle color variation.

Use upper-left local material lighting, but do not bake the golden morning sunlight itself into the texture.

Flat orthographic front-facing texture. Fill the entire canvas. Aspect ratio 8:7. Final texture resolution 512 × 448 pixels.

Preserve compatibility with the original fixed UV layout.

### 02｜側面アトラス
cottage_side_hd2d.png / 640×448 px / Nearest Clamp

Create a highly detailed hand-painted HD-2D side facade texture for the same medieval cottage.

Strictly preserve the attached original side facade texture's architectural layout, including vertical columns, horizontal beams, windows, and the stone foundation. Maintain exact UV compatibility. Do not change the positions or dimensions of architectural elements.

Paint the wall in warm cream plaster with large, deliberate brush strokes and subtle material variation. Avoid yellow speckles and excessive damage.

Match the aged amber-brown oak used in the front facade. Paint directional wood grain along each beam and emphasize worn edges and recessed contact shadows.

Create convincing contact shadows beneath the horizontal beams, along the sides of vertical columns, and around the windows.

The two recessed windows should contain deep blue diamond-pattern leaded glass with subtle differences between individual panes.

Keep the wall visually clean, with only occasional restrained areas of worn plaster.

Paint the bottom stone foundation with irregular limestone blocks, distinct stone faces, beveled edges, and recessed mortar joints.

Use the shared upper-left material shading convention without baking direct golden sunlight.

This texture will be shared by existing side and rear surfaces. Avoid face-specific broad cast shadows that would be incorrect on a mirrored or reused face.

Flat orthographic texture, edge to edge. Aspect ratio 10:7. Final resolution 640 × 448 pixels.

### 03｜屋根スレート
slate_roofing_hd2d.png / 256×256 px / Nearest Repeat

Create a seamless, tileable, hand-painted HD-2D slate roofing texture for a medieval fantasy RPG cottage.

Match the blue-violet slate roof of the approved cottage illustration.

Show staggered rows of overlapping individual slate tiles, each with its own subtle color variation, worn edges, and small chips.

Use a restrained palette of deep slate blue, muted indigo, gray-blue, and occasional desaturated violet accents.

Every tile must have a readable face, a thin worn edge, and a convincing dark overlap shadow beneath it.

The rows must feel layered and substantial rather than resembling a flat grid of rectangles.

Maintain a balance between large painterly color clusters and smaller edge details that remain readable at the final texture resolution.

Use consistent upper-left material shading. Do not paint golden sunlight patches or broad directional shadows.

The texture must repeat seamlessly horizontally and vertically, including the staggered row structure.

Flat perpendicular view of the roofing surface, no perspective.

Square texture, final resolution 256 × 256 pixels.

### 04｜石積み・土台
masonry_wall_hd2d.png / 256×384 px / Nearest Repeat

Create a seamless, highly detailed, hand-painted HD-2D medieval limestone masonry texture.

The stonework must match the substantial stone foundations and canal walls in the approved morning town scene.

Paint irregular rectangular hand-cut limestone blocks arranged in staggered masonry courses.

Each block must possess an individually painted stone face, visible mineral color variation, worn corners, beveled edges, and shallow relief.

Use warm beige-gray, muted taupe, cool gray-violet shadows, and restrained cream-colored worn edges.

Mortar joints must be visibly recessed and darker than the stone faces.

Give every stone substantial visual weight and thickness. Avoid soft rounded pillow-like shapes, pastel surfaces, and random noise.

Paint broad material facets and smaller angular details instead of random noise.

Use upper-left local relief shading, but avoid baked direct sunlight.

Ensure seamless repetition in both directions while preserving continuous masonry courses.

Flat orthographic surface texture. Aspect ratio 2:3. Final resolution 256 × 384 pixels.

### 05｜木材・立体梁
oak_joinery_hd2d.png / 256×256 px / Nearest Repeat

Create a seamless square hand-painted HD-2D aged oak wood texture for the structural timber beams, pillars, and window frames of a medieval cottage.

Use rich natural honey-brown and aged amber-brown oak with darker umber grain, restrained warm worn edges, and subtle tonal variation.

Paint long, irregular wood grain that follows the length of the timber. Include occasional knots, small cracks, and worn edges.

The wood must feel dense, aged, solid, and structurally substantial.

Avoid orange saturation, uniform vertical stripes, glossy varnish, plastic surfaces, and photorealistic textures.

Do not include horizontal reinforcing bars, nails, metal straps, door handles, or other features that would restrict reuse.

This is a reusable structural wood material, not a complete door texture.

Preserve rich midtones and readable material contrast when used with the existing model's brown base color.

Use subtle intrinsic material shading only. Do not paint external cast shadows or golden directional sunlight into the texture.

Make the texture seamless in both directions.

Flat perpendicular surface view, square texture, final resolution 256 × 256 pixels.

### 06｜独立漆喰・切妻部分
cottage_plaster_hd2d.png / 128×128 px / Nearest Repeat

Create a seamless hand-painted HD-2D warm cream plaster texture matching the plaster of the approved cottage illustration.

The surface should consist of clean, overlapping, irregular painterly brush strokes and subtle broad tonal variation.

Use warm ivory, pale cream, muted beige, and restrained gray-beige shading.

The material should feel handcrafted and slightly aged but well maintained.

Paint subtle raised plaster edges and shallow surface relief without making the surface look dirty or damaged.

Avoid yellow speckles, random dots, excessive cracks, large exposed brick patches, high-frequency noise, and baked sunlight.

Do not include beams, windows, architectural shadows, or baked sunlight.

The texture must integrate naturally with the front and side facade plaster.

Seamless in both directions. Flat orthographic texture. Final resolution 128 × 128 pixels.

### 07｜独立窓ガラス
blue_leaded_glass_hd2d.png / 128×128 px / Nearest Repeat

Create a seamless, detailed, hand-painted HD-2D blue leaded glass texture for the windows of a medieval fantasy cottage.

Paint a regular diamond-pattern lead lattice with carefully defined narrow metal strips and individual glass panes.

Use deep navy, slate blue, muted sapphire, and restrained lighter blue accents.

Each glass pane must have its own subtle painterly color variation, slight unevenness, and convincing hand-painted edges.

Create a rich glass-like material without using strong mirror reflections, photorealistic transparency, or glowing effects.

Keep the glass dark enough to contrast naturally against warm cream plaster and aged amber-brown timber.

Do not include exterior wooden window frames, light emission, golden sunlight reflections, or reflections of surrounding scenery.

Preserve the lattice density of the original texture so the existing UV mapping remains appropriate.

Seamless diamond lattice in both directions. Flat perpendicular view. Final resolution 128 × 128 pixels.

### 08｜石灰岩の縁取り
limestone_trim_hd2d.png / 128×128 px / Nearest Repeat

Create a seamless hand-painted HD-2D limestone surface texture for architectural trims, window sills, and foundation edges.

Match the limestone material of the approved cottage foundation and the stone architecture in the morning town scene.

Paint a substantial cut-stone surface with subtle mineral variations, overlapping angular brush strokes, and restrained tonal transitions.

Use warm cream-gray, muted beige, taupe, and restrained cool gray shadow tones.

The material should look like solid carved limestone, not flat plaster or soft pastel blocks.

Do not include entire masonry courses, large mortar joints, repeated brick outlines, carved symbols, or decorative relief patterns.

The existing 3D geometry already defines the shape of the trim. The texture should supply only the material surface.

Use subtle local relief shading consistent with the shared upper-left convention.

No golden direct sunlight or baked external shadows.

Seamless in both directions. Flat perpendicular surface view. Final resolution 128 × 128 pixels.

## 4. Work側で重点的に改善すべき3点

ここからはv4の再構成ではなく、新たな改善提案。

### ① 木組みの色彩・縁の立体感

v4では木材の生成画像自体は良かったものの、実モデルに貼ると色が沈み、梁の立体感が弱くなった。既存GLBのOak Joineryにはベースカラーマルチプライヤー R 0.659 / G 0.569 / B 0.478 が設定されている。テクスチャにこの色が乗るため、生成画像単体の色と適用後の色は一致しない。今回はマテリアル設定を勝手に変更せず、この条件を前提に生成・調整するべき。

追加プロンプト：

Prioritize the appearance of the timber AFTER application to the existing 3D model and its unchanged material settings.

Preserve sufficiently bright, rich wood midtones so the timber does not become muddy or excessively dark after the base color multiplier is applied.

On the facade atlases, distinguish the face, worn bevel, side edge, and recessed contact area of each timber element.

Use narrow, irregular, broken highlights to describe worn wooden edges. Avoid continuous artificial outlines.

The timber must appear structurally raised from the plaster rather than printed onto it.

Maintain the approved cottage illustration's material depth without baking direct sunlight.

### ② 石積みの重厚感

v4では石材の筆致は改善したが、モデルへの貼り付け後は石の厚みが弱くなった。石の色数を増やすことより、一つの石の中に複数の面を描き、その境界に意味のある陰影を持たせることが重要。

Every stone must read as a heavy, solid, individually carved limestone block.

Construct each stone visually from several irregular angular facets with distinct values and subtle tonal transitions.

Clearly separate the main stone face, worn upper bevel, chipped corners, darker lower bevel, and deep recessed mortar joint.

Use stronger structural contrast at the joints and edges while preserving readable stone midtones.

Avoid uniformly rounded rectangles, soft pillow-like shading, and fine noise covering the entire stone surface.

Evaluate the texture after downsampling to its actual game resolution and applying it to the existing model.

The stone's visual weight and material depth must survive at the gameplay camera distance.

### ③ 陰影の自然さ

今回、一番重要な改善項目。

陰影の担当区分：
- テクスチャ担当：漆喰の筆跡・凹凸／梁と壁の接触影／窓・扉内部の奥行き／瓦の重なりによる影／石積みの目地・面取り
- Muse・Godot担当：朝日の金色の光／建物から地面への長い影／樹木による木漏れ日／ブルーム・被写界深度

Treat shading as an essential part of the painted material, not as an optional finishing effect.

Paint three distinct scales of shading:

Large structural shading: sheltered wall areas, narrow permanent shadow bands beneath eaves, and restrained tonal variation near the foundation.

Medium-scale contact shading: timber-to-plaster intersections, projecting window sills, recessed door frames, roof tile overlaps, and masonry joints.

Small-scale material shading: brush-painted plaster relief, wood grain, chipped slate edges, and individual stone facets.

Use a consistent upper-left diagonal material-lighting convention throughout the asset set.

Make the shadow transitions painterly and irregular where appropriate, while keeping architectural contact edges readable.

Use restrained cool gray-violet shadow colors instead of simply multiplying the entire surface by black.

Do not simulate the complete morning lighting inside the texture. Direct illumination, broad directional shadows, sunlight color, and atmospheric effects remain the responsibility of the Godot engine.

Where UVs are shared or mirrored across different world-facing surfaces, avoid fixed directional highlights that would contradict the actual engine light.

Evaluate the final result under both neutral illumination and the intended morning lighting.

## 5. v4の制作工程から判明した注意点

実際のv4試作では、以下の画像加工を行っていた：
- 正面・側面・木材の彩度を83%に調整
- その他の素材の彩度を92%に調整
- 一部素材の赤成分を97%、青成分を107%に調整
- 木材画像の上下に描かれた横梁を除去するための切り出し
- 石灰岩画像から石の一部分を切り出し
- LANCZOSによる既存テクスチャ解像度への縮小

これらの加工が質感や色彩に与えた影響は、個別には検証できていない。Workでは一律に加工を適用せず、加工前後の実モデルを比較することを推奨。

## 6. Workへの最終制作指示

GRIMOIRE HD-2D テクスチャパイロット｜Work引き継ぎ

通常チャットでのv4試作は、Directorが設定した最低品質ラインに届かなかったため、正式納品を見送っている。

添付された生成プロンプトは、v4の制作条件と成果物に基づく再構成版。実際の生成プロンプト原文ではない。改善提案も含まれている。

添付資料の優先順位
1. Director承認済みの街角完成絵：最終目標
2. Director承認済みの民家単体絵：最低品質ライン
3. 2D中央広場プレート：画風・密度の参考
4. 既存cottage.glb：変更禁止のモデル
5. パイロットv3 ZIP：制作仕様と前回成果
6. 個別生成プロンプト8種

制作条件
- 画像生成機能を積極的に使用する。
- 8素材を個別に生成する。
- 正面・側面アトラスは既存画像を厳密な配置参照として使用する。
- 生成後、窓・扉・梁の境界が既存UVに一致していることを検証する。単純なリサイズだけで一致したと判断しない。
- ジオメトリ・UV・サンプラ・既存マテリアル設定を変更しない。
- GLBの画像データのみを差し替える。
- TEXTURE_RULES.mdの陰影章を、完成絵に合わせた左上斜光の設計へ改訂する。
- テクスチャの局所陰影と、Godot側の照明を明確に区別する。
- 全変更点、再利用箇所、色調補正、切り出し、縮小方法をREADMEに記録する。

品質検査
- 生成したテクスチャ単体の見栄えで合格にしないこと。
- 実際のGLBに適用し、正しいY-up座標系とゲームに近いカメラ角度でレンダリングする。
- 無照明のベースカラー表示、中立照明、朝の斜光を想定した照明の3条件で確認する。
- 民家単体絵と実モデルを並べて、材質、色彩、陰影、立体感、描き込み密度を評価する。
- モデルの形状や固定UVの制約によって最低ラインに到達できない場合は、勝手にモデルを変更せず、必要となる変更をMuseとDirectorへ報告する。
- 最低ライン未達のまま正式納品してはいけない。
- 対象は民家1棟のみ。量産は禁止。
- Museが主開発・導入担当、ChatGPTは素材制作・サブ開発担当。この役割を変更しない。
