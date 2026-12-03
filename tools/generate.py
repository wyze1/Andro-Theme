#!/usr/bin/env python3
"""Generates the Andro-theme icon packs (one per style) from code.

    python3 tools/generate.py                      # writes app/src/<style>/...
    python3 tools/generate.py --palette "#ff0000,#00ff00" --set mono.background=#000000
    python3 tools/generate.py --preview preview.html
    python3 tools/generate.py --vendor-glyphs DIR  # copy needed SVGs from @material-symbols/svg-400

Every icon is an adaptive icon (background + foreground + monochrome layer), so
Lawnchair applies its own icon shape, and "themed icons" work too.
"""

import argparse
import colorsys
import hashlib
import html
import json
import os
import re
import shutil
import sys
from collections import OrderedDict, Counter

sys.path.insert(0, os.path.dirname(__file__))
from mapping import glyph_for, EXACT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
GLYPHS = os.path.join(TOOLS, "glyphs")
APPFILTER = os.path.join(TOOLS, "lawnicons_appfilter.xml")
EXTRA = os.path.join(TOOLS, "extra_apps.json")

# ---------------------------------------------------------------- colors

def rgb(h):
    h = h.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        sys.exit(f"Bad color '{h}': use #RRGGBB")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexc(c, alpha=None):
    s = "".join(f"{max(0, min(255, round(v * 255))):02X}" for v in c)
    return f"#{alpha:02X}{s}" if alpha is not None else f"#{s}"


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def lighten(c, t):
    return mix(c, (1, 1, 1), t)


def darken(c, t):
    return mix(c, (0, 0, 0), t)


def saturate(c, t):
    h, l, s = colorsys.rgb_to_hls(*c)
    return colorsys.hls_to_rgb(h, l, min(1, s + t))

# ---------------------------------------------------------------- apps

ITEM = re.compile(r'<item component="([^"]+)" drawable="([^"]+)"(?: name="([^"]*)")?')


def load_apps():
    """drawable id -> {components: [...], names: Counter}"""
    apps = OrderedDict()
    with open(APPFILTER, encoding="utf-8") as f:
        for comp, drawable, name in ITEM.findall(f.read()):
            a = apps.setdefault(drawable, {"components": [], "names": Counter()})
            if comp not in a["components"]:
                a["components"].append(comp)
            if name:
                a["names"][html.unescape(name)] += 1
    if os.path.exists(EXTRA):
        for e in json.load(open(EXTRA, encoding="utf-8")):
            a = apps.setdefault(e["drawable"], {"components": [], "names": Counter()})
            a["components"] += [c for c in e["components"] if c not in a["components"]]
            a["names"][e["name"]] += 100
            if "glyph" in e:
                EXACT[e["drawable"]] = e["glyph"]
    return apps


def mapped_apps():
    out = []
    for drawable, a in load_apps().items():
        if not re.fullmatch(r"[a-z0-9_]+", drawable):
            continue
        glyph = glyph_for(drawable, list(a["names"]))
        if glyph:
            label = a["names"].most_common(1)[0][0] if a["names"] else drawable.replace("_", " ").title()
            out.append({"id": drawable, "res": "ic_" + drawable, "glyph": glyph,
                        "label": label, "components": a["components"]})
    out.sort(key=lambda x: x["label"].lower())
    return out

# ---------------------------------------------------------------- glyphs

_glyph_cache = {}


def glyph_path(name, filled):
    key = (name, filled)
    if key not in _glyph_cache:
        fn = os.path.join(GLYPHS, f"{name}{'-fill' if filled else ''}.svg")
        if not os.path.exists(fn):
            sys.exit(f"Missing glyph {fn}. Run --vendor-glyphs first.")
        _glyph_cache[key] = re.search(r' d="([^"]+)"', open(fn).read()).group(1)
    return _glyph_cache[key]


def vendor_glyphs(src, glyphs):
    os.makedirs(GLYPHS, exist_ok=True)
    missing = []
    for g in sorted(glyphs):
        for suffix in ("", "-fill"):
            s = os.path.join(src, "rounded", f"{g}{suffix}.svg")
            if os.path.exists(s):
                shutil.copy(s, os.path.join(GLYPHS, f"{g}{suffix}.svg"))
            elif suffix == "":
                missing.append(g)
            elif os.path.exists(os.path.join(src, "rounded", f"{g}.svg")):  # no filled variant: reuse the outline
                shutil.copy(os.path.join(src, "rounded", f"{g}.svg"), os.path.join(GLYPHS, f"{g}{suffix}.svg"))
    lic = os.path.join(src, "LICENSE")
    if os.path.exists(lic):
        shutil.copy(lic, os.path.join(GLYPHS, "LICENSE"))
    return missing

# ---------------------------------------------------------------- icon layers
# Each layer is a list of shapes in a 108x108 canvas (adaptive icon size):
#   ("rect", paint)  ("circle", cx, cy, r, paint)  ("ring", cx, cy, r, width, color)
#   ("glyph", name, filled, size, color)
# paint = ("solid", color) | ("linear", c1, c2) | ("radial", cx, cy, r, c1, c2)
# Colors are "#RRGGBB" or "#AARRGGBB".

def style_layers(style, c, pal_index):
    k = style["kind"]
    if style.get("useFixedColors"):
        bg = rgb(style.get("background", "#1C1C1E"))
        fg = rgb(style.get("glyph", "#FFFFFF"))
        return [("rect", ("solid", hexc(bg)))], [("glyph", None, True, 48, hexc(fg))]
    if k == "solid":
        return ([("rect", ("linear", hexc(lighten(c, 0.08)), hexc(darken(c, 0.28))))],
                [("glyph", None, True, 48, style.get("glyph", "#FFFFFF"))])
    if k == "neon":
        bright = saturate(lighten(c, 0.35), 0.2)
        return ([("rect", ("solid", style.get("background", "#07070D"))),
                 ("circle", 54, 54, 38, ("radial", 54, 54, 38, hexc(c, 0x70), hexc(c, 0x00))),
                 ("ring", 54, 54, 31, 1.6, hexc(bright, 0xCC))],
                [("glyph", None, False, 44, hexc(bright))])
    if k == "pastel":
        return ([("rect", ("solid", hexc(lighten(c, style.get("mix", 0.75)))))],
                [("glyph", None, True, 48, hexc(darken(c, 0.35)))])
    if k == "line":
        return [], [("glyph", None, False, 56, hexc(lighten(saturate(c, 0.1), 0.18)))]
    if k == "gradient":
        return ([("rect", ("linear", style.get("from", "#FF5F6D"), style.get("to", "#6A3093")))],
                [("glyph", None, True, 48, style.get("glyph", "#FFFFFF"))])
    sys.exit(f"Unknown style kind '{k}'")


def glyph_transform(size):
    s = size / 960
    off = (108 - size) / 2
    return s, off, off + size  # SVG glyphs live in y = -960..0


# --- Android VectorDrawable

def _vd_paint(attr, paint):
    if paint[0] == "solid":
        return f' android:{attr}="{paint[1]}"', ""
    if paint[0] == "linear":
        g = (f'<gradient android:type="linear" android:startX="0" android:startY="0" android:endX="108" '
             f'android:endY="108" android:startColor="{paint[1]}" android:endColor="{paint[2]}"/>')
    else:
        _, cx, cy, r, c1, c2 = paint
        g = (f'<gradient android:type="radial" android:centerX="{cx}" android:centerY="{cy}" '
             f'android:gradientRadius="{r}" android:startColor="{c1}" android:endColor="{c2}"/>')
    return "", f'<aapt:attr name="android:{attr}">{g}</aapt:attr>'


def circle_d(cx, cy, r):
    return f"M{cx - r},{cy}a{r},{r} 0,1 1,{2 * r},0a{r},{r} 0,1 1,{-2 * r},0z"


def vector_xml(shapes, glyph):
    body = []
    for sh in shapes:
        if sh[0] in ("rect", "circle"):
            d = "M0,0h108v108h-108z" if sh[0] == "rect" else circle_d(*sh[1:4])
            a, inner = _vd_paint("fillColor", sh[1] if sh[0] == "rect" else sh[4])
            body.append(f'<path android:pathData="{d}"{a}>{inner}</path>' if inner else
                        f'<path android:pathData="{d}"{a}/>')
        elif sh[0] == "ring":
            _, cx, cy, r, w, col = sh
            body.append(f'<path android:pathData="{circle_d(cx, cy, r)}" android:strokeColor="{col}" '
                        f'android:strokeWidth="{w}"/>')
        elif sh[0] == "glyph":
            _, _, filled, size, col = sh
            s, tx, ty = glyph_transform(size)
            body.append(f'<group android:scaleX="{s:.6f}" android:scaleY="{s:.6f}" android:translateX="{tx:.3f}" '
                        f'android:translateY="{ty:.3f}"><path android:pathData="{glyph_path(glyph, filled)}" '
                        f'android:fillColor="{col}"/></group>')
    if not body:
        body.append('<path android:pathData="M0,0h108v108h-108z" android:fillColor="#00000000"/>')
    return ('<vector xmlns:android="http://schemas.android.com/apk/res/android" '
            'xmlns:aapt="http://schemas.android.com/aapt" android:width="108dp" android:height="108dp" '
            'android:viewportWidth="108" android:viewportHeight="108">' + "".join(body) + "</vector>\n")


# --- SVG (for the preview page)

def _svg_color(c):
    if len(c) == 9:
        return f'#{c[3:]}" stop-opacity="{int(c[1:3], 16) / 255:.2f}'
    return c


def svg_shapes(shapes, glyph, uid):
    defs, body = [], []
    for i, sh in enumerate(shapes):
        paint = sh[1] if sh[0] == "rect" else sh[4] if sh[0] == "circle" else None
        fill = None
        if paint:
            if paint[0] == "solid":
                c = paint[1]
                fill = f'#{c[3:]}" fill-opacity="{int(c[1:3], 16) / 255:.2f}' if len(c) == 9 else c
            else:
                gid = f"g{uid}_{i}"
                if paint[0] == "linear":
                    defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="108" y2="108">'
                                f'<stop offset="0" stop-color="{_svg_color(paint[1])}"/>'
                                f'<stop offset="1" stop-color="{_svg_color(paint[2])}"/></linearGradient>')
                else:
                    _, cx, cy, r, c1, c2 = paint
                    defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
                                f'<stop offset="0" stop-color="{_svg_color(c1)}"/>'
                                f'<stop offset="1" stop-color="{_svg_color(c2)}"/></radialGradient>')
                fill = f"url(#{gid})"
        if sh[0] == "rect":
            body.append(f'<rect width="108" height="108" fill="{fill}"/>')
        elif sh[0] == "circle":
            body.append(f'<circle cx="{sh[1]}" cy="{sh[2]}" r="{sh[3]}" fill="{fill}"/>')
        elif sh[0] == "ring":
            c = sh[5]
            col = f'#{c[3:]}" stroke-opacity="{int(c[1:3], 16) / 255:.2f}' if len(c) == 9 else c
            body.append(f'<circle cx="{sh[1]}" cy="{sh[2]}" r="{sh[3]}" fill="none" stroke-width="{sh[4]}" stroke="{col}"/>')
        elif sh[0] == "glyph":
            _, _, filled, size, col = sh
            s, tx, ty = glyph_transform(size)
            body.append(f'<path transform="translate({tx} {ty}) scale({s})" d="{glyph_path(glyph, filled)}" fill="{col}"/>')
    return "".join(defs), "".join(body)

# ---------------------------------------------------------------- build

def color_index(app_id, n):
    return int(hashlib.md5(app_id.encode()).hexdigest(), 16) % n


def write(path, text):
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def esc(s):
    return html.escape(s, quote=True)


def generate_style(key, style, palette, apps, out_root):
    out = os.path.join(out_root, key)
    if os.path.isdir(out):
        shutil.rmtree(out)
    res = os.path.join(out, "res")
    dr = os.path.join(res, "drawable")
    written = set()

    def layer_file(prefix, shapes, glyph):
        xml = vector_xml(shapes, glyph)
        name = f"{prefix}_{hashlib.md5(xml.encode()).hexdigest()[:10]}"
        if name not in written:
            write(os.path.join(dr, name + ".xml"), xml)
            written.add(name)
        return name

    def adaptive(res_name, glyph, ci):
        bg, fg = style_layers(style, rgb(palette[ci]), ci)
        fg = [(s[0], glyph) + s[2:] if s[0] == "glyph" else s for s in fg]
        b = layer_file("bg", bg, glyph)
        f = layer_file("fg", fg, glyph)
        m = layer_file("mono", [("glyph", glyph, True, 48, "#FFFFFF")], glyph)
        write(os.path.join(dr, res_name + ".xml"),
              '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">'
              f'<background android:drawable="@drawable/{b}"/><foreground android:drawable="@drawable/{f}"/>'
              f'<monochrome android:drawable="@drawable/{m}"/></adaptive-icon>\n')

    n = len(palette)
    for a in apps:
        adaptive(a["res"], a["glyph"], color_index(a["id"], n))
    adaptive("app_icon", "palette", 0)

    items = []
    for a in apps:
        for comp in a["components"]:
            items.append(f'  <item component="{esc(comp)}" drawable="{a["res"]}" name="{esc(a["label"])}"/>')
    appfilter = '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + "\n".join(items) + "\n</resources>\n"
    write(os.path.join(res, "xml", "appfilter.xml"), appfilter)
    write(os.path.join(out, "assets", "appfilter.xml"), appfilter)
    write(os.path.join(res, "xml", "drawable.xml"),
          '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <version>1</version>\n  <category title="All"/>\n'
          + "\n".join(f'  <item drawable="{a["res"]}"/>' for a in apps) + "\n</resources>\n")
    write(os.path.join(out, "assets", "icons.tsv"), "".join(f'{a["res"]}\t{a["label"]}\n' for a in apps))
    write(os.path.join(res, "values", "style.xml"),
          '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
          f'  <string name="app_name">Andro-theme {esc(style["label"])}</string>\n'
          f'  <string name="style_name">{esc(style["label"])}</string>\n</resources>\n')
    return len(written)


def preview(path, cfg, apps, per_style):
    sample = [a for a in apps if a["id"] in EXACT][:per_style] or apps[:per_style]
    parts = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Andro-theme preview</title><style>'
             'body{margin:0;padding:24px;background:linear-gradient(160deg,#2b5876,#4e4376);font-family:sans-serif;color:#fff}'
             'h2{margin:18px 0 8px;font-weight:600}.row{display:flex;flex-wrap:wrap;gap:14px}'
             '.i{width:76px;text-align:center;font-size:11px;opacity:.95}'
             '.i svg{width:64px;height:64px;display:block;margin:0 auto 4px}</style></head><body>']
    uid = 0
    pal = cfg["palette"]
    for key, style in cfg["styles"].items():
        parts.append(f'<h2>{esc(style["label"])}</h2><div class="row">')
        for a in sample:
            uid += 1
            bg, fg = style_layers(style, rgb(pal[color_index(a["id"], len(pal))]), 0)
            d1, b1 = svg_shapes(bg, a["glyph"], f"{uid}b")
            d2, b2 = svg_shapes(fg, a["glyph"], f"{uid}f")
            parts.append(f'<div class="i"><svg viewBox="9 9 90 90"><defs>{d1}{d2}<clipPath id="c{uid}">'
                         f'<circle cx="54" cy="54" r="45"/></clipPath></defs><g clip-path="url(#c{uid})">{b1}{b2}</g></svg>'
                         f'{esc(a["label"][:14])}</div>')
        parts.append("</div>")
    parts.append("</body></html>")
    write(path, "".join(parts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(ROOT, "config", "styles.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "app", "src"))
    ap.add_argument("--palette", help="comma-separated #RRGGBB list, replaces the config palette")
    ap.add_argument("--set", action="append", default=[], help="style.key=value, e.g. mono.background=#000000")
    ap.add_argument("--only", help="comma-separated styles to build (default all)")
    ap.add_argument("--preview", help="write an HTML preview here instead of Android resources")
    ap.add_argument("--preview-count", type=int, default=24)
    ap.add_argument("--vendor-glyphs", help="path to the extracted @material-symbols/svg-400 package")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    if args.palette and args.palette.strip():
        cfg["palette"] = [p.strip() if p.strip().startswith("#") else "#" + p.strip()
                          for p in args.palette.split(",") if p.strip()]
    for s in args.set:
        if not s.strip():
            continue
        k, v = s.split("=", 1)
        st, field = k.strip().split(".", 1)
        if st not in cfg["styles"]:
            sys.exit(f"Unknown style '{st}'")
        v = v.strip()
        cfg["styles"][st][field] = v if not re.fullmatch(r"[0-9a-fA-F]{6}", v) else "#" + v
    for c in cfg["palette"]:
        rgb(c)

    apps = mapped_apps()
    if args.vendor_glyphs:
        glyphs = {a["glyph"] for a in apps} | {"palette"}
        missing = vendor_glyphs(args.vendor_glyphs, glyphs)
        print(f"Vendored {len(glyphs)} glyphs; missing: {missing}")
        return
    if args.stats:
        print(f"{len(apps)} apps themed, {sum(len(a['components']) for a in apps)} components")
        print(Counter(a["glyph"] for a in apps).most_common(40))
        return
    if args.preview:
        preview(args.preview, cfg, apps, args.preview_count)
        print("Preview written to", args.preview)
        return
    only = set(args.only.split(",")) if args.only else None
    for key, style in cfg["styles"].items():
        if only and key not in only:
            continue
        n = generate_style(key, style, cfg["palette"], apps, args.out)
        print(f"{style['label']}: {len(apps)} icons ({n} layer files)")


if __name__ == "__main__":
    main()
