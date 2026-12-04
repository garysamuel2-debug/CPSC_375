"""Post-process and QA the deck without LibreOffice.

1. Removes directory entries from the .pptx zip (they break cloud viewers like Google Slides).
2. Draws every slide to a PNG from the .pptx itself (shapes, pictures, text with real Windows font
   metrics) and reports any text that doesn't fit its box. Charts are drawn as a labeled placeholder.

Usage: python qa_slides.py <deck.pptx> <out_dir>
"""
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu

DPI = 96
FONTS = Path("C:/Windows/Fonts")
FONT_FILES = {
    ("calibri", False): "calibri.ttf", ("calibri", True): "calibrib.ttf",
    ("cambria", False): "cambria.ttc", ("cambria", True): "cambriab.ttf",
    ("courier new", False): "cour.ttf", ("courier new", True): "courbd.ttf",
    ("arial", False): "arial.ttf", ("arial", True): "arialbd.ttf",
}
_font_cache = {}


def font(name, bold, size_pt):
    key = ((name or "calibri").lower(), bool(bold))
    fname = FONT_FILES.get(key, FONT_FILES[("calibri", bool(bold))])
    px = max(1, round(size_pt * DPI / 72))
    ck = (fname, px)
    if ck not in _font_cache:
        _font_cache[ck] = ImageFont.truetype(str(FONTS / fname), px)
    return _font_cache[ck]


def px(emu):
    return Emu(emu).inches * DPI


def strip_dir_entries(deck):
    with zipfile.ZipFile(deck) as zin:
        items = [(i, zin.read(i.filename)) for i in zin.infolist() if not i.filename.endswith("/")]
        removed = len(zin.infolist()) - len(items)
    fd, tmp = tempfile.mkstemp(suffix=".pptx")
    os.close(fd)
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in items:
            zout.writestr(info, data)
    shutil.move(tmp, deck)
    return removed


def hexcolor(fmt_color, default):
    try:
        if fmt_color is not None and fmt_color.type is not None and fmt_color.rgb is not None:
            return "#" + str(fmt_color.rgb)
    except AttributeError:
        pass
    return default


def layout_text(shape, defaults):
    """Return (lines, total_height_px); each line is a list of (x_offset, text, font, color)."""
    tf = shape.text_frame
    box_w = px(shape.width) - px(tf.margin_left or 0) - px(tf.margin_right or 0)
    lines, y = [], 0.0
    for para in tf.paragraphs:
        tokens = []
        for run in para.runs:
            f = run.font
            size = f.size.pt if f.size else defaults["size"]
            bold = f.bold if f.bold is not None else defaults["bold"]
            name = f.name or defaults["font"]
            color = hexcolor(f.color, defaults["color"])
            fnt = font(name, bold, size)
            words = run.text.replace("\n", " ").split(" ")
            for k, w in enumerate(words):
                tokens.append((w + (" " if k < len(words) - 1 else ""), fnt, color, size))
        if not tokens:
            y += defaults["size"] * DPI / 72 * 1.2
            continue
        line, line_w, line_h = [], 0.0, 0.0
        for text, fnt, color, size in tokens:
            tw = fnt.getlength(text)
            if line and line_w + fnt.getlength(text.rstrip()) > box_w + 0.5:
                lines.append((y, line, line_w))
                y += line_h
                line, line_w, line_h = [], 0.0, 0.0
            line.append((line_w, text, fnt, color))
            line_w += tw
            line_h = max(line_h, size * DPI / 72 * 1.2)
        if line:
            lines.append((y, line, line_w))
            y += line_h
        sa = para.space_after.pt if para.space_after is not None else 0
        y += sa * DPI / 72
    return lines, y, box_w


def draw_slide(slide, prs, out_png, problems, idx):
    W, H = px(prs.slide_width), px(prs.slide_height)
    img = Image.new("RGB", (round(W), round(H)), "white")
    # background from slide or layout (pptxgenjs writes it on the layout)
    for src in (slide, slide.slide_layout):
        try:
            fill = src.background.fill
            if fill.type is not None:
                img.paste("#" + str(fill.fore_color.rgb), (0, 0, img.width, img.height))
                break
        except Exception:
            continue
    d = ImageDraw.Draw(img)
    shapes = list(slide.slide_layout.shapes) + list(slide.shapes)
    for shp in shapes:
        is_layout = shp in slide.slide_layout.shapes
        if is_layout and shp.is_placeholder:
            continue  # empty layout placeholders draw nothing
        x, y = px(shp.left or 0), px(shp.top or 0)
        w, h = px(shp.width or 0), px(shp.height or 0)
        if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
            from io import BytesIO
            pic = Image.open(BytesIO(shp.image.blob)).convert("RGB").resize((round(w), round(h)))
            img.paste(pic, (round(x), round(y)))
            continue
        if shp.has_chart if hasattr(shp, "has_chart") else False:
            d.rectangle([x, y, x + w, y + h], outline="#999999", width=2)
            d.text((x + 10, y + 10), "NATIVE CHART (not rendered here)", fill="#999999", font=font("calibri", True, 14))
            continue
        try:
            fill = shp.fill
            if fill.type is not None and fill.type == 1:  # solid
                col = "#" + str(fill.fore_color.rgb)
                geom = shp.auto_shape_type if shp.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE else None
                name = str(geom) if geom is not None else ""
                if "OVAL" in name:
                    d.ellipse([x, y, x + w, y + h], fill=col)
                elif "ROUNDED" in name:
                    d.rounded_rectangle([x, y, x + w, y + h], radius=min(w, h) * 0.15, fill=col)
                else:
                    d.rectangle([x, y, x + w, y + h], fill=col)
        except Exception:
            pass
        if not shp.has_text_frame or not shp.text_frame.text.strip():
            continue
        is_title = shp.is_placeholder and shp.placeholder_format.type is not None and "TITLE" in str(shp.placeholder_format.type)
        defaults = {"size": 34 if is_title else 18, "bold": is_title, "font": "Cambria" if is_title else "Calibri",
                    "color": "#1E2430"}
        if is_layout and "Slide" not in shp.name:
            defaults["size"] = 10
        lines, text_h, box_w = layout_text(shp, defaults)
        tf = shp.text_frame
        top = y + px(tf.margin_top or 0)
        inner_h = h - px(tf.margin_top or 0) - px(tf.margin_bottom or 0)
        anchor = tf.vertical_anchor
        if anchor == MSO_ANCHOR.MIDDLE or (is_title and anchor is None):
            top += (inner_h - text_h) / 2
        elif anchor == MSO_ANCHOR.BOTTOM:
            top += inner_h - text_h
        left = x + px(tf.margin_left or 0)
        align = tf.paragraphs[0].alignment  # approximation: first paragraph's alignment for all lines
        for ly, line, lw in lines:
            off = (box_w - lw) / 2 if align == PP_ALIGN.CENTER else (box_w - lw) if align == PP_ALIGN.RIGHT else 0
            for lx, text, fnt, color in line:
                d.text((left + off + lx, top + ly), text, fill=color, font=fnt)
        overflow_h = text_h - inner_h
        widest = max((lw for _, _, lw in lines), default=0)
        if overflow_h > 2 or widest > box_w + 2:
            d.rectangle([x, y, x + w, y + h], outline="red", width=3)
            problems.append(f"slide {idx}: '{tf.text.strip()[:50]}' needs {text_h:.0f}px tall / {widest:.0f}px wide, "
                            f"box is {inner_h:.0f} x {box_w:.0f}")
    img.save(out_png)


def main(deck, out_dir):
    deck, out_dir = Path(deck), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    print("removed", strip_dir_entries(deck), "directory entries from the zip")
    prs = Presentation(deck)
    problems = []
    for old in out_dir.glob("slide_*.png"):
        old.unlink()
    for i, slide in enumerate(prs.slides, 1):
        draw_slide(slide, prs, out_dir / f"slide_{i:02d}.png", problems, i)
    print(f"rendered {len(prs.slides)} slides to {out_dir}")
    print("\n".join(problems) if problems else "no text overflow detected")


if __name__ == "__main__":
    main(*sys.argv[1:3])
