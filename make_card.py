"""Render shareable results cards (PNG) straight from the engine's real output.

Reads out/<corpus>/hypotheses.json + manifest.json and draws a fixed, readable card so
the demo has a clean artifact that doesn't depend on a browser or the force-graph layout.
Pure stdlib + Pillow.

Usage:  python make_card.py            # writes out/<corpus>/card.png for biomed + kfs
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
W = 1500
PAD = 48
BG = (11, 15, 20)
FG = (232, 238, 246)
MUTED = (138, 148, 166)
DIM = (74, 84, 100)

TYPE_COLOR = {
    "causal": (78, 161, 255),
    "contested": (255, 182, 72),
    "gap": (126, 224, 138),
    "association": (138, 148, 166),
}

FONT_DIR = "C:/Windows/Fonts"


def font(name, size):
    for cand in (name, "segoeui.ttf", "arial.ttf"):
        p = os.path.join(FONT_DIR, cand)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(corpus):
    hs = json.load(open(os.path.join(OUT, corpus, "hypotheses.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(OUT, corpus, "manifest.json"), encoding="utf-8"))
    graph = json.load(open(os.path.join(OUT, corpus, "evidence_graph.json"), encoding="utf-8"))
    docs = man.get("docs")
    nes = len(man.get("entities") or [])
    nedges = len(graph.get("edges") or [])

    f_title = font("segoeuib.ttf", 40)
    f_sub = font("segoeui.ttf", 22)
    f_id = font("segoeuib.ttf", 20)
    f_body = font("segoeui.ttf", 24)
    f_pill = font("segoeuib.ttf", 15)
    f_num = font("segoeuib.ttf", 22)

    # measure height
    tmp = Image.new("RGB", (W, 100))
    d = ImageDraw.Draw(tmp)
    rows = []
    for h in hs:
        st = (h.get("statement") or "").strip()
        lines = wrap(d, st, f_body, W - PAD * 2 - 320)
        rows.append((h, lines))
    height = PAD + 120 + sum(34 + len(l) * 30 + 22 for _, l in rows) + PAD + 40

    img = Image.new("RGB", (W, height), BG)
    dr = ImageDraw.Draw(img)

    dr.text((PAD, PAD), f"Hypothesis Engine", font=f_title, fill=FG)
    tw = dr.textlength("Hypothesis Engine", font=f_title)
    dr.text((PAD + tw + 14, PAD + 10), f"/{corpus}", font=f_title,
            fill=TYPE_COLOR["causal"])
    dr.text((PAD, PAD + 62),
            f"{docs} documents  ·  {nes} entities  ·  {len(hs)} ranked hypotheses  ·  "
            f"{nedges} evidence edges  ·  stdlib only, no LLM in the loop",
            font=f_sub, fill=MUTED)

    y = PAD + 120
    for h, lines in rows:
        t = h.get("type", "association")
        col = TYPE_COLOR.get(t, MUTED)
        dr.text((PAD, y + 4), h.get("id", ""), font=f_id, fill=DIM)
        # type pill
        pl = dr.textlength(t.upper(), font=f_pill)
        px = PAD + 74
        dr.rounded_rectangle([px, y + 2, px + pl + 20, y + 28], radius=13,
                             fill=(col[0] // 4, col[1] // 4, col[2] // 4),
                             outline=col, width=1)
        dr.text((px + 10, y + 7), t.upper(), font=f_pill, fill=col)
        # research value
        rv = h.get("research_value", 0.0)
        dr.text((W - PAD - 78, y + 2), f"{rv:.2f}", font=f_num, fill=col)
        dr.text((W - PAD - 78, y + 30), "rv", font=f_pill, fill=DIM)
        # bar
        bw = 60
        dr.rectangle([W - PAD - 78, y + 54, W - PAD - 78 + bw, y + 60], fill=(30, 36, 46))
        dr.rectangle([W - PAD - 78, y + 54, W - PAD - 78 + int(bw * min(1.0, rv)), y + 60],
                     fill=col)
        ty = y + 4
        for ln in lines:
            dr.text((PAD + 220, ty), ln, font=f_body, fill=FG)
            ty += 30
        y += 34 + len(lines) * 30 + 22

    dr.text((PAD, height - PAD - 12), f"hypothesis-engine/out/{corpus}",
            font=f_pill, fill=DIM)
    p = os.path.join(OUT, corpus, "card.png")
    img.save(p)
    print(f"wrote {p}  ({img.size[0]}x{img.size[1]})  docs={docs} hyps={len(hs)} edges={nedges}")


if __name__ == "__main__":
    for c in ("biomed", "kfs"):
        render(c)
