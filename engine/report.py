"""Render outputs: hypotheses.json, evidence_graph.json, report.md, dashboard.html."""
import json
import os

from .graph import layout

POL_COLOR = {"raise": "#e0533d", "lower": "#3d9be0", "assoc": "#8a8f98",
             "contested": "#d9a521"}
TYPE_COLOR = {"causal": "#e0533d", "contested": "#d9a521",
              "association": "#8a8f98", "gap": "#51c28a"}


def _svg(graph):
    pos = layout(graph["nodes"], graph["edges"])
    W, H, PAD = 940, 560, 60
    xs = [p[0] for p in pos.values()] or [0]
    ys = [p[1] for p in pos.values()] or [0]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)

    def sx(x):
        return PAD + (x - minx) / (maxx - minx or 1) * (W - 2 * PAD)

    def sy(y):
        return PAD + (y - miny) / (maxy - miny or 1) * (H - 2 * PAD)

    parts = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">' % (W, H)]
    for e in graph["edges"]:
        a, b = e["source"], e["target"]
        if a not in pos or b not in pos:
            continue
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                     'stroke-width="%.1f" stroke-opacity="0.45"/>' %
                     (sx(pos[a][0]), sy(pos[a][1]), sx(pos[b][0]), sy(pos[b][1]),
                      POL_COLOR.get(e["polarity"], "#888"),
                      min(6, 1 + e["weight"] * 0.4)))
    deg = {n["id"]: n["sources"] for n in graph["nodes"]}
    mx = max(deg.values()) if deg else 1
    for n in graph["nodes"]:
        i = n["id"]
        if i not in pos:
            continue
        r = 6 + 16 * (n["sources"] / mx)
        parts.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1b2230" '
                     'stroke="#4a90d9" stroke-width="2"/>' %
                     (sx(pos[i][0]), sy(pos[i][1]), r))
        parts.append('<text x="%.1f" y="%.1f" fill="#c8d2e0" font-size="11" '
                     'text-anchor="middle">%s</text>' %
                     (sx(pos[i][0]), sy(pos[i][1]) + r + 12, i))
    parts.append('</svg>')
    return "\n".join(parts)


def render_md(corpus, docs, hypotheses):
    L = []
    L.append(f"# Hypothesis Engine — Report\n")
    L.append(f"**Corpus:** `{corpus}` · **Documents analyzed:** {len(docs)}\n")
    L.append("_Method: BM25 retrieval over the corpus, relational claim extraction "
             "(subject→verb→object with polarity), co-occurrence analysis, then "
             "hypothesis synthesis and evidence-weighted scoring._\n")
    types = {}
    for h in hypotheses:
        types[h["type"]] = types.get(h["type"], 0) + 1
    L.append("**Hypothesis mix:** " + ", ".join(f"{k}={v}" for k, v in sorted(types.items())) + "\n")
    L.append("## Ranked hypotheses\n")
    for h in hypotheses:
        L.append(f"### {h['id']} · [{h['type']}] {h['statement']}")
        L.append(f"- **Confidence:** {h['confidence']} · **Novelty:** {h['novelty']} · "
                 f"**Research value:** {h['research_value']}")
        L.append(f"- **Support:** {h['support_docs']} docs · {h['explicit_claims']} directional claims "
                 f"(raise={h['polarity']['raise']}, lower={h['polarity']['lower']}, assoc={h['polarity']['assoc']})")
        L.append(f"- **Rationale:** {h['rationale']}")
        if h["evidence"]:
            L.append("- **Evidence:**")
            for s in h["evidence"]:
                L.append(f"  - [{s['doc']}] ({s['polarity']}) \"{s['sentence']}\"")
        L.append(f"- **Falsification test:** {h['falsification_test']}\n")
    return "\n".join(L)


def render_html(corpus, docs, hypotheses, graph):
    svg = _svg(graph)
    cards = []
    for h in hypotheses:
        ev = "".join(
            f'<div class="ev"><span class="tag {s["polarity"]}">{s["polarity"]}</span>'
            f'<span class="src">{s["doc"]}</span> {s["sentence"]}</div>'
            for s in h["evidence"]) or '<div class="ev muted">no direct snippets</div>'
        cards.append(f"""<div class="card">
<div class="chead"><span class="id">{h['id']}</span>
<span class="badge" style="background:{TYPE_COLOR.get(h['type'],'#666')}">{h['type']}</span>
<span class="conf">conf {h['confidence']} · nov {h['novelty']} · rv {h['research_value']}</span></div>
<div class="stmt">{h['statement']}</div>
<div class="rat">{h['rationale']}</div>
<div class="evs">{ev}</div>
<div class="test">Test: {h['falsification_test']}</div></div>""")
    tpl = """<!doctype html><html><head><meta charset="utf-8">
<title>Hypothesis Engine — __CORPUS__</title><style>
body{background:#0d1117;color:#c9d1d9;font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;margin:0;padding:24px}
h1{font-size:20px;margin:0 0 4px}h1 span{color:#58a6ff}
.sub{color:#8b949e;margin-bottom:18px}
.panel{background:#010409;border:1px solid #21262d;border-radius:10px;padding:10px;margin-bottom:20px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.card{background:#0d1117;border:1px solid #21262d;border-radius:10px;padding:14px;margin-bottom:12px}
.chead{display:flex;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap}
.id{color:#58a6ff;font-weight:700}
.badge{color:#0d1117;font-weight:700;padding:1px 8px;border-radius:10px;font-size:11px;text-transform:uppercase}
.conf{color:#8b949e;font-size:12px;margin-left:auto}
.stmt{font-size:16px;font-weight:600;color:#e6edf3;margin:4px 0}
.rat{color:#8b949e;margin-bottom:8px}
.ev{background:#010409;border-left:3px solid #30363d;padding:6px 8px;margin:4px 0;border-radius:4px;color:#adbac7;font-size:13px}
.tag{font-size:10px;font-weight:700;padding:0 5px;border-radius:4px;margin-right:6px;color:#0d1117}
.tag.+{background:#e0533d}.tag.-{background:#3d9be0}.tag.0{background:#8a8f98}
.src{color:#58a6ff;margin-right:6px;font-size:12px}
.test{margin-top:8px;color:#7ee787;font-size:12px}
.muted{color:#484f58;font-style:italic}
.legend{display:flex;gap:14px;flex-wrap:wrap;color:#8b949e;font-size:12px;margin-top:6px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px}
</style></head><body>
<h1>Hypothesis Engine <span>/__CORPUS__</span></h1>
<div class="sub">__NDOC__ documents → __NH__ ranked, falsifiable hypotheses (ROSA2018-style pipeline: retrieve → extract → hypothesize → score).</div>
<div class="panel"><div class="legend">
<span><span class="dot" style="background:#e0533d"></span>raises</span>
<span><span class="dot" style="background:#3d9be0"></span>lowers</span>
<span><span class="dot" style="background:#d9a521"></span>contested</span>
<span><span class="dot" style="background:#8a8f98"></span>association</span>
<span>node size = source coverage; edge thickness = support</span></div>
__SVG__</div>
<div class="grid">__CARDS__</div></body></html>"""
    return (tpl.replace("__CORPUS__", corpus).replace("__SVG__", svg)
            .replace("__CARDS__", "".join(cards)).replace("__NDOC__", str(len(docs)))
            .replace("__NH__", str(len(hypotheses))))


def write_outputs(out_dir, corpus, docs, entities, hypotheses, graph):
    os.makedirs(out_dir, exist_ok=True)
    # hypotheses.json is a plain ranked LIST — the shape any consumer/reviewer expects.
    with open(os.path.join(out_dir, "hypotheses.json"), "w", encoding="utf-8") as f:
        json.dump(hypotheses, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"corpus": corpus, "docs": len(docs),
                   "doc_ids": [d["id"] for d in docs],
                   "entities": entities, "hypothesis_count": len(hypotheses)}, f,
                  indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "evidence_graph.json"), "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(render_md(corpus, docs, hypotheses))
    with open(os.path.join(out_dir, "dashboard.html"), "w", encoding="utf-8") as f:
        f.write(render_html(corpus, docs, hypotheses, graph))
    return out_dir
