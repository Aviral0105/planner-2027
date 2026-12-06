"""Build notes.json for the planner's Notes section (full notes + short notes + quiz)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import re, markdown
import notes_svg

MD_EXT = ["fenced_code", "tables", "codehilite", "sane_lists"]
MD_CFG = {"codehilite": {"noclasses": True, "pygments_style": "friendly", "guess_lang": False}}


def md(s):
    return markdown.markdown(s, extensions=MD_EXT, extension_configs=MD_CFG)


def md_inline(s):
    h = md(s).strip()
    return re.sub(r"^<p>(.*)</p>$", r"\1", h, flags=re.S)


def render(body, svgs):
    qas = []

    def grab(m):
        q, a = m.group(1).strip(), m.group(2).strip()
        qas.append(f"<details class='qa'><summary>{md_inline(q)}</summary><div class='qa-a'>{md(a)}</div></details>")
        return f"\n\nQAQA{len(qas) - 1}QAQA\n\n"

    body = re.sub(r"^\?\?\? (.+?)\n(.+?)\n\?\?\?$", grab, body, flags=re.S | re.M)
    h = md(body)
    for i, q in enumerate(qas):
        h = h.replace(f"<p>QAQA{i}QAQA</p>", q)
    h = re.sub(r"<p>\[\[svg:(\w+)\]\]</p>", lambda m: svgs[m.group(1)](), h)
    h = h.replace("<table>", "<div class='tblwrap'><table>").replace("</table>", "</table></div>")
    return h


def topic(mod, svgs):
    T = dict(mod.TOPIC)
    T["mapSvg"] = svgs[T["map"]]()
    T.setdefault("quizItem", None)
    T["sections"] = [{"id": sid, "title": title, "items": items, "html": render(body, svgs)}
                     for sid, title, items, body in mod.SECTIONS]
    T["short"] = [{"id": f"{T['id']}-{sid}-{i}", "sec": sid, "text": txt}
                  for sid, arr in mod.SHORT.items() for i, txt in enumerate(arr)]
    T["quiz"] = [{"q": md_inline(q), "o": [md_inline(x) if "`" in x else x for x in o], "a": a, "why": w} for q, o, a, w in mod.QUIZ]
    T["hands"] = [{"id": f"{T['id']}-h{i}", "t": t, "d": d, "time": tm} for i, (t, d, tm) in enumerate(mod.HANDS)]
    T["read"] = [{"t": t, "u": u, "sec": s, "part": p} for t, u, s, p in mod.READ]
    return T


import importlib
TOPICS = [("notes_c1", "C1")] + [(f"notes_{x.lower()}", x) for x in ["C2","C3","C4","C5","L1","L2","L3","H1","H2","H3","H4"]]
mods = []
for mod, key in TOPICS:
    try:
        m = importlib.import_module(mod)
    except ModuleNotFoundError:
        continue
    mods.append(topic(m, notes_svg.C1 if key == "C1" else m.SVG))
out = {"topics": mods}
json.dump(out, open(os.path.join(ROOT, "notes.json"), "w"), ensure_ascii=False)
print("notes.json", len(json.dumps(out)) // 1024, "KB")
