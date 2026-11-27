"""Build the evidence graph (entities + weighted relations) and a layout."""
import math
import random


def build_graph(pairs, entities, doc_entities):
    nodes = []
    for e in entities:
        deg = sum(1 for es in doc_entities.values() if e in es)
        nodes.append({"id": e, "sources": deg})
    edges = []
    for (a, b), p in pairs.items():
        support = len(p["docs"])
        if support < 2 and p["explicit"] == 0:
            continue
        pol = "raise" if p["pos"] > p["neg"] else "lower" if p["neg"] > p["pos"] else "assoc"
        if p["pos"] > 0 and p["neg"] > 0:
            pol = "contested"
        edges.append({"source": a, "target": b, "weight": support,
                      "polarity": pol, "explicit": p["explicit"]})
    return {"nodes": nodes, "edges": edges}


def layout(nodes, edges, iters=220, seed=7):
    rnd = random.Random(seed)
    ids = [n["id"] for n in nodes]
    pos = {i: [rnd.uniform(-1, 1), rnd.uniform(-1, 1)] for i in ids}
    n = max(1, len(ids))
    k = 1.0 / math.sqrt(n)
    eset = [(e["source"], e["target"]) for e in edges]
    for it in range(iters):
        disp = {i: [0.0, 0.0] for i in ids}
        for idx, a in enumerate(ids):
            for b in ids[idx + 1:]:
                dx = pos[a][0] - pos[b][0]
                dy = pos[a][1] - pos[b][1]
                d = math.hypot(dx, dy) or 0.01
                f = k * k / d
                disp[a][0] += dx / d * f; disp[a][1] += dy / d * f
                disp[b][0] -= dx / d * f; disp[b][1] -= dy / d * f
        for a, b in eset:
            dx = pos[a][0] - pos[b][0]
            dy = pos[a][1] - pos[b][1]
            d = math.hypot(dx, dy) or 0.01
            f = d * d / k
            disp[a][0] -= dx / d * f; disp[a][1] -= dy / d * f
            disp[b][0] += dx / d * f; disp[b][1] += dy / d * f
        t = 0.12 * (1 - it / iters)
        for i in ids:
            dl = math.hypot(*disp[i]) or 0.01
            step = min(dl, t)
            pos[i][0] += disp[i][0] / dl * step
            pos[i][1] += disp[i][1] / dl * step
    return pos
