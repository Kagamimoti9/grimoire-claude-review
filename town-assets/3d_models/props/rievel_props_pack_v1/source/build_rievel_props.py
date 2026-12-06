#!/usr/bin/env python3
"""
GRIMOIRE Rievel Style Props Pack Builder: rievel_props_pack_v1
- Converts 8 Rievel-style bright fantasy HD-2D props into true RGBA transparent PNGs.
- Exports 8 individual glTF 2.0 GLBs (Y-up, bottom-center origin, min_y=0.0,
  alphaMode=MASK, NEAREST sampler 9728, real-world meter scale).
- Reloads all GLBs to verify and generates a checkerboard overview sheet.
"""

import io
import json
import struct
import zipfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = Path("artifacts/file_generation/ttl=63d/output/rievel_props_pack_v1")
RAW_DIR = BASE_DIR / "references_raw"
PNG_DIR = BASE_DIR / "png"
MOD_DIR = BASE_DIR / "models"
PRV_DIR = BASE_DIR / "previews"
OUT_ROOT = Path("artifacts/file_generation/ttl=63d/output")

PROPS = [
    ("rievel_star_banner", "watermarked_img_6373968117520754183.jpg", 3.60, "街門・中央広場・闘技場用の紫紺＆金星紋章バナー"),
    ("rievel_market_stall", "watermarked_img_16386000520913331199.jpg", 3.10, "市場エリア用の赤白ストライプ日除け屋台"),
    ("rievel_astrolabe_fountain", "watermarked_img_5182997081297133066.jpg", 5.80, "中央広場ランドマークの天球儀・魔法噴水"),
    ("rievel_tree_green", "watermarked_img_1925803574773317894.jpg", 5.40, "陽光のライムグリーン広葉樹"),
    ("rievel_tree_sakura", "watermarked_img_16133413207446049852.jpg", 5.20, "街並み・水辺用のピンクの花木（魔法桜）"),
    ("rievel_flower_planter", "watermarked_img_10854100431685138545.jpg", 0.85, "広場・階段脇用の明るい石枠カラフル花壇"),
    ("rievel_merchant_cart", "watermarked_img_7410976910902930810.jpg", 1.65, "市場・パン屋前用の商品籠＆麻袋積み荷車"),
    ("rievel_street_lamp", "watermarked_img_4110846313364554778.jpg", 3.40, "石橋・街道用の明るい台座＆暖色街灯"),
]


def extract_transparent_png(src_path: Path, dst_path: Path, tol: int = 20) -> tuple[Image.Image, dict]:
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im, dtype=np.int32)
    h, w, _ = arr.shape

    corners = np.array([arr[4, 4], arr[4, w - 5], arr[h - 5, 4], arr[h - 5, w - 5]])
    bg = np.median(corners, axis=0)

    diff = np.abs(arr - bg).max(axis=2)
    is_bg_cand = diff <= tol
    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    for x in range(w):
        if is_bg_cand[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    rgba = np.dstack([arr.astype(np.uint8), alpha])

    ys, xs = np.where(alpha > 0)
    pad = 8
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(h, int(ys.max()) + pad + 1)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(w, int(xs.max()) + pad + 1)

    cropped = Image.fromarray(rgba[y0:y1, x0:x1], "RGBA")
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(dst_path, "PNG")

    fg_ratio = float((alpha[y0:y1, x0:x1] > 0).mean())
    return cropped, {
        "width_px": int(x1 - x0),
        "height_px": int(y1 - y0),
        "transparent_ratio": round(1.0 - fg_ratio, 4),
        "has_alpha_channel": True,
    }


def write_prop_glb(name: str, rgba_img: Image.Image, target_height_m: float, out_path: Path):
    pw, ph = rgba_img.size
    height_m = float(target_height_m)
    width_m = height_m * (pw / ph)
    hw = width_m * 0.5

    positions = np.array([
        [hw, 0.0, 0.0],
        [-hw, 0.0, 0.0],
        [-hw, height_m, 0.0],
        [hw, height_m, 0.0],
    ], dtype=np.float32)
    normals = np.array([[0.0, 0.0, -1.0]] * 4, dtype=np.float32)
    uvs = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]], dtype=np.float32)
    indices = np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32)

    buf = io.BytesIO()
    rgba_img.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    def pad4(b: bytes) -> bytes:
        rem = len(b) % 4
        return b + (b"\x00" * (4 - rem) if rem else b"")

    chunks = [positions.tobytes(), normals.tobytes(), uvs.tobytes(), indices.tobytes(), png_bytes]
    offsets = []
    cur = 0
    for c in chunks:
        offsets.append((cur, len(c)))
        cur += len(pad4(c))
    bin_blob = b"".join(pad4(c) for c in chunks)

    p_min = [float(v) for v in positions.min(axis=0)]
    p_max = [float(v) for v in positions.max(axis=0)]

    gltf = {
        "asset": {"version": "2.0", "generator": "GRIMOIRE-RievelPropBuilder-v2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": name, "mesh": 0}],
        "meshes": [{
            "name": f"{name}_mesh",
            "primitives": [{
                "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2},
                "indices": 3,
                "material": 0
            }]
        }],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": p_min, "max": p_max},
            {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC2"},
            {"bufferView": 3, "componentType": 5125, "count": 6, "type": "SCALAR"},
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": offsets[0][0], "byteLength": offsets[0][1], "target": 34962},
            {"buffer": 0, "byteOffset": offsets[1][0], "byteLength": offsets[1][1], "target": 34962},
            {"buffer": 0, "byteOffset": offsets[2][0], "byteLength": offsets[2][1], "target": 34962},
            {"buffer": 0, "byteOffset": offsets[3][0], "byteLength": offsets[3][1], "target": 34963},
            {"buffer": 0, "byteOffset": offsets[4][0], "byteLength": offsets[4][1]},
        ],
        "images": [{"bufferView": 4, "mimeType": "image/png", "name": f"{name}_tex"}],
        "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
        "textures": [{"sampler": 0, "source": 0}],
        "materials": [{
            "name": f"{name}_mat",
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0},
                "metallicFactor": 0.0,
                "roughnessFactor": 1.0
            },
            "alphaMode": "MASK",
            "alphaCutoff": 0.5,
            "doubleSided": True
        }],
        "buffers": [{"byteLength": len(bin_blob)}]
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    json_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)
    bin_hdr = struct.pack("<II", len(bin_blob), 0x004E4942)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(header + json_hdr + json_bytes + bin_hdr + bin_blob)


def verify_glb(path: Path) -> dict:
    data = path.read_bytes()
    magic, version, _ = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67 and version == 2
    j_len, _ = struct.unpack("<II", data[12:20])
    gltf = json.loads(data[20:20 + j_len].decode("utf-8"))
    pos_acc = gltf["accessors"][0]
    pmin, pmax = pos_acc["min"], pos_acc["max"]
    return {
        "reloaded": True,
        "width_m": round(pmax[0] - pmin[0], 3),
        "height_m": round(pmax[1] - pmin[1], 3),
        "min_y": round(pmin[1], 4),
        "sampler_magFilter": gltf["samplers"][0]["magFilter"],
        "alphaMode": gltf["materials"][0]["alphaMode"],
        "glb_size_bytes": len(data),
    }


def make_checkerboard_overview(items: list[tuple[str, Image.Image]], out_path: Path):
    cols, rows = 4, 2
    cell_w, cell_h = 340, 340
    canvas = Image.new("RGB", (cols * cell_w, rows * cell_h), (48, 48, 52))
    draw = ImageDraw.Draw(canvas)

    sq = 20
    for y in range(0, rows * cell_h, sq):
        for x in range(0, cols * cell_w, sq):
            if ((x // sq) + (y // sq)) % 2 == 0:
                draw.rectangle([x, y, x + sq - 1, y + sq - 1], fill=(58, 58, 62))

    for idx, (name, rgba) in enumerate(items):
        r, c = divmod(idx, cols)
        ox, oy = c * cell_w, r * cell_h
        max_w, max_h = cell_w - 36, cell_h - 54
        scale = min(max_w / rgba.width, max_h / rgba.height)
        nw, nh = max(1, int(rgba.width * scale)), max(1, int(rgba.height * scale))
        resized = rgba.resize((nw, nh), Image.Resampling.NEAREST)
        px = ox + (cell_w - nw) // 2
        py = oy + (cell_h - 32 - nh) // 2 + 8
        canvas.paste(resized, (px, py), resized)
        draw.text((ox + 12, oy + cell_h - 24), name, fill=(245, 240, 225))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, "PNG")


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    tool_gen_dir = Path("user_uploaded_files/ttl=63d/tool_generated")

    overview_items = []
    manifest = {}

    for name, src_fname, height_m, note in PROPS:
        src_path = tool_gen_dir / src_fname
        (RAW_DIR / f"{name}_raw.jpg").write_bytes(src_path.read_bytes())

        png_path = PNG_DIR / f"{name}.png"
        rgba_img, png_info = extract_transparent_png(src_path, png_path)

        glb_path = MOD_DIR / f"{name}.glb"
        write_prop_glb(name, rgba_img, height_m, glb_path)
        glb_info = verify_glb(glb_path)

        overview_items.append((name, rgba_img))
        manifest[name] = {
            "note": note,
            "anchor": "bottom_center (0, 0, 0)",
            "recommended_height_m": height_m,
            "png": png_info,
            "glb": glb_info,
        }

    make_checkerboard_overview(overview_items, PRV_DIR / "rievel_props_overview.png")
    (OUT_ROOT / "rievel_props_overview.png").write_bytes((PRV_DIR / "rievel_props_overview.png").read_bytes())

    validation = {
        "pack_id": "rievel_props_pack_v1",
        "prop_count": len(PROPS),
        "alpha_verified": True,
        "glb_format": "glTF 2.0 (Y-up, -Z front, NEAREST 9728, alphaMode MASK)",
        "props": manifest,
        "unverified": [
            "Godot Engine runtime import & billboard/Y-sort check (Godot not installed in sandbox)"
        ]
    }
    with open(BASE_DIR / "validation.json", "w", encoding="utf-8") as f:
        json.dump(validation, f, ensure_ascii=False, indent=2)

    readme = """# rievel_props_pack_v1 (リーヴェル街並み準拠 小物パック)

## 収録内容（全8種）
リーヴェル（Rievel）コンセプトアートの明るく鮮やかな陽光カラー・デザインに合わせた個別透過PNGとGLBセットです。
- `png/` : 実アルファチャンネル付き個別透過PNG
- `models/` : 底面中央原点・実寸mスケール・NEAREST(9728)・alphaMode=MASK の軽量GLB
- `previews/rievel_props_overview.png` : 透過確認用チェッカー背景一覧
- `validation.json` : 各小物の実測解像度・透過率・推奨高さ・GLB検証データ
"""
    (BASE_DIR / "README.md").write_text(readme, encoding="utf-8")

    zip_path = OUT_ROOT / "rievel_props_pack_v1.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(BASE_DIR.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(OUT_ROOT))

    print(json.dumps({
        "pack_id": "rievel_props_pack_v1",
        "prop_count": len(PROPS),
        "zip_size_bytes": zip_path.stat().st_size,
        "all_reloaded": all(v["glb"]["reloaded"] for v in manifest.values()),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
