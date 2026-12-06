"""Hand-drawn SVG diagrams for the study notes. Colours use the planner's CSS variables."""

EDGE = "#a39cbf"
INK = "var(--ink)"
QUIET = "var(--muted)"
ACC = "var(--accent)"
GOOD = "var(--done)"
BAD = "var(--bad)"
TINT = "var(--sunk)"


def _defs(pid):
    return (f"<defs><marker id='{pid}-a' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' "
            f"orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill='{EDGE}'/></marker>"
            f"<marker id='{pid}-g' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' "
            f"orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill='{GOOD}'/></marker></defs>")


def svg(pid, h, title, body):
    return (f"<figure class='dia'><svg viewBox='0 0 760 {h}' role='img' aria-label='{title}' font-size='13' "
            f"font-family='Nunito, system-ui, sans-serif'>{_defs(pid)}"
            f"<text x='24' y='32' font-size='15' font-weight='800' fill='{INK}'>{title}</text>{body}</svg></figure>")


def box(x, y, w, h, kind="plain"):
    if kind == "acc":
        return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{ACC}' fill-opacity='0.12' stroke='{ACC}' stroke-width='2'/>"
    if kind == "bad":
        return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{BAD}' fill-opacity='0.12' stroke='{BAD}' stroke-width='1.5'/>"
    if kind == "good":
        return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{GOOD}' fill-opacity='0.12' stroke='{GOOD}' stroke-width='1.5'/>"
    if kind == "tint":
        return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='12' fill='{TINT}' stroke='{EDGE}' stroke-width='1'/>"
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='var(--surface)' stroke='{EDGE}' stroke-width='1.25'/>"


def t(x, y, s, size=13, w=600, fill=INK, anchor="start"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{w}' fill='{fill}' text-anchor='{anchor}'>{s}</text>"


def line(d, pid, green=False, dash=False):
    m = "g" if green else "a"
    c = GOOD if green else EDGE
    da = " stroke-dasharray='5 4'" if dash else ""
    return f"<path d='{d}' fill='none' stroke='{c}' stroke-width='1.4'{da} marker-end='url(#{pid}-{m})'/>"


def named(cx, cy, w, h, name, body=None, kind="plain", nsize=13):
    out = box(cx - w / 2, cy - h / 2, w, h, kind)
    if body:
        out += t(cx, cy - 4, name, nsize, 800, anchor="middle") + t(cx, cy + 14, body, 11.5, 600, QUIET, "middle")
    else:
        out += t(cx, cy + 4, name, nsize, 800, anchor="middle")
    return out


# ---------------- C1 diagrams ----------------

def c1_map():
    b = ""
    cols = [(24, "Object model", [("1 Four pillars", "state + behaviour"), ("2 MRO + ABCs", "who runs: C3 order"), ("3 Dunder methods", "hook into syntax")]),
            (200, "Design", [("4 SOLID", "low coupling")]),
            (376, "Behaviour", [("5 Gotchas", "names → objects"), ("6 Generators etc", "lazy, wrap, cleanup")]),
            (552, "Runtime", [("7 GIL + async", "I/O vs CPU work")])]
    for x, name, items in cols:
        b += box(x, 52, 168, 232, "tint") + t(x + 12, 74, name, 13, 800)
        for i, (n, body) in enumerate(items):
            y = 84 + i * 64
            b += box(x + 8, y, 152, 56, "acc") + t(x + 20, y + 23, n, 13, 800) + t(x + 20, y + 42, body, 11.5, 600, QUIET)
    return svg("c1map", 300, "C1 in one picture: 7 sections in 4 groups", b)


def c1_lookup():
    pid = "look"
    ys = [84, 156, 228, 300, 372]
    steps = ["1. Data descriptor on the class (e.g. @property)",
             "2. Instance __dict__ (self.x set in __init__)",
             "3. Class and parents in MRO order (methods, class attrs)",
             "4. __getattr__(self, name), if the class defines it",
             "5. Nothing left: raise AttributeError"]
    b = ""
    for i, y in enumerate(ys):
        b += box(40, y - 24, 460, 48, "bad" if i == 4 else "plain") + t(56, y + 4, steps[i], 13, 800 if i == 4 else 600)
        if i < 4:
            b += line(f"M270 {y + 24}V{ys[i + 1] - 24}", pid) + t(280, y + 40, "not found", 11.5, 600, QUIET)
            b += line(f"M500 {y}H540", pid, green=True) + t(548, y + 4, "found: return it", 11.5, 700, GOOD)
    return svg(pid, 420, "obj.attr checks up to five places, in this order", b)


def c1_mro():
    pid = "mro"
    b = ""
    b += line("M340 244L240 200", pid) + line("M420 244L520 200", pid) + line("M240 152L340 108", pid) + line("M520 152L420 108", pid)
    b += named(380, 84, 180, 48, "A", "hi() returns 'A'")
    b += named(200, 176, 180, 48, "B(A)", "'B' + super().hi()")
    b += named(560, 176, 180, 48, "C(A)", "'C' + super().hi()")
    b += named(380, 268, 180, 48, "D(B, C)", "'D' + super().hi()", "acc")
    b += t(486, 272, "D().hi() → 'DBCA'", 13, 800)
    b += t(24, 272, "arrows: child → parent", 11.5, 600, QUIET)
    b += t(24, 334, "D.__mro__ = the order every super() call follows", 11.5, 700, QUIET)
    xs = [76, 214, 352, 490, 628]
    labels = ["1  D", "2  B", "3  C", "4  A", "5  object"]
    for i, x in enumerate(xs):
        b += box(x - 52, 348, 104, 40, "acc") + t(x, 373, labels[i], 13, 800, anchor="middle")
        if i < 4:
            b += line(f"M{x + 52} 368H{xs[i + 1] - 52}", pid)
    return svg(pid, 410, "D(B, C): super() walks D → B → C → A, each once", b)


def c1_create():
    pid = "new"
    cs = [104, 288, 472, 656]
    data = [("Cls(5, 2)", ["you call the class"], "plain"),
            ("__new__(cls,...)", ["creates the object", "and returns it"], "plain"),
            ("__init__(self,...)", ["sets attributes", "returns None"], "plain"),
            ("obj", ["ready to use"], "acc")]
    b = ""
    for i, c in enumerate(cs):
        n, lines, k = data[i]
        b += box(c - 80, 60, 160, 76, k) + t(c, 84, n, 13, 800, anchor="middle")
        for j, ln in enumerate(lines):
            b += t(c, 104 + j * 16, ln, 11.5, 600, QUIET, "middle")
        if i < 3:
            b += line(f"M{c + 80} 98H{cs[i + 1] - 80}", pid)
    b += t(24, 172, "If __new__ returns something that is not a Cls instance, __init__ is skipped.", 12, 600, QUIET)
    b += t(24, 192, "Override __new__ only for immutables (subclassing int / str / tuple) and singletons.", 12, 600, QUIET)
    return svg(pid, 212, "Cls(...) = __new__ makes the object, then __init__ fills it", b)


def c1_compose():
    pid = "comp"
    b = ""
    b += named(134, 156, 220, 56, "OrderService", "place(user, item)")
    b += named(390, 156, 180, 56, "Notifier (Protocol)", "send(to, msg)", "acc")
    b += line("M244 156H300", pid) + t(272, 146, "has-a", 11.5, 700, QUIET, "middle")
    for y, n in [(88, "EmailNotifier"), (156, "SmsNotifier"), (224, "FakeNotifier (tests)")]:
        b += named(638, y, 196, 44, n)
        b += line(f"M540 {y}L480 {156 + (y - 156) / 4}", pid, dash=True)
    b += t(24, 284, "solid = has-a (passed into __init__)  ·  dashed = implements the Protocol  ·  swap any notifier without editing OrderService", 11.5, 600, QUIET)
    return svg(pid, 300, "OrderService needs only the Notifier interface; any notifier plugs in", b)


def c1_alias():
    pid = "alias"
    b = ""
    b += t(40, 64, "Aliasing: b = a", 13, 800) + t(400, 64, "Repeated reference: [[0]*3]*3", 13, 800)
    b += named(70, 100, 60, 32, "a") + named(70, 152, 60, 32, "b")
    b += box(180, 104, 160, 44, "acc") + t(260, 131, "[1, 2, 3]", 13, 800, anchor="middle")
    b += t(260, 96, "one list object", 11.5, 600, QUIET, "middle")
    b += line("M100 100L180 118", pid) + line("M100 152L180 134", pid)
    b += t(40, 206, "a.append(4) is visible through b too", 12, 600, QUIET)
    b += named(430, 124, 60, 32, "grid")
    b += line("M460 124H500", pid)
    for i, lab in enumerate(["[0]", "[1]", "[2]"]):
        y = 76 + i * 32
        b += box(500, y, 56, 32) + t(528, y + 21, lab, 12, 700, QUIET, "middle")
        b += line(f"M556 {y + 16}L616 {112 + i * 12}", pid)
    b += box(616, 102, 120, 44, "acc") + t(676, 129, "[0, 0, 0]", 13, 800, anchor="middle")
    b += t(400, 206, "grid[0][0] = 1 changes every row", 12, 600, QUIET)
    b += t(400, 224, "fix: [[0]*3 for _ in range(3)]", 12, 700, GOOD)
    return svg(pid, 244, "Names point at objects; assigning a name never copies the object", b)


def c1_gen():
    pid = "gen"
    b = ""
    b += named(114, 120, 180, 56, "Created", "gen = count_up(3)")
    b += named(340, 120, 180, 56, "Running", "runs to the next yield")
    b += named(586, 120, 180, 56, "Suspended", "locals kept, x handed out", "acc")
    b += named(340, 240, 180, 56, "Done", "raises StopIteration")
    b += line("M204 120H250", pid) + t(227, 110, "next()", 11.5, 700, QUIET, "middle")
    b += line("M430 108H496", pid) + t(463, 100, "yield x", 11.5, 700, QUIET, "middle")
    b += line("M496 132H430", pid) + t(463, 150, "next()", 11.5, 700, QUIET, "middle")
    b += line("M340 148V212", pid) + t(350, 186, "body ends / return", 11.5, 700, QUIET)
    return svg(pid, 290, "A generator pauses at every yield and keeps its local variables", b)


def c1_conc():
    pid = "conc"
    b = ""
    b += named(150, 100, 220, 48, "Mostly waiting on I/O?")
    b += box(320, 72, 240, 56) + t(440, 96, "Many connections and", 13, 800, anchor="middle") + t(440, 113, "async libraries exist?", 13, 800, anchor="middle")
    b += named(668, 100, 136, 56, "asyncio", "await + gather", "acc")
    b += named(440, 220, 200, 56, "ThreadPoolExecutor", "blocking libs, simple", "acc")
    b += named(150, 220, 220, 48, "Can NumPy / C do the loop?")
    b += named(150, 330, 220, 56, "Vectorise with NumPy", "C code releases the GIL", "acc")
    b += named(440, 330, 200, 56, "ProcessPoolExecutor", "one process per core", "acc")
    b += line("M260 100H320", pid) + t(290, 92, "yes", 11.5, 700, QUIET, "middle")
    b += line("M560 100H600", pid) + t(580, 90, "yes", 11.5, 700, QUIET, "middle")
    b += line("M440 128V192", pid) + t(450, 164, "no", 11.5, 700, QUIET)
    b += line("M150 124V196", pid) + t(160, 164, "no: CPU-bound", 11.5, 700, QUIET)
    b += line("M150 244V302", pid) + t(160, 278, "yes", 11.5, 700, QUIET)
    b += line("M260 220H300V330H340", pid) + t(308, 290, "no", 11.5, 700, QUIET)
    return svg(pid, 380, "Pick the tool by what the task waits on", b)


def c1_deco():
    pid = "deco"
    b = ""
    b += box(24, 56, 712, 150, "tint") + t(40, 78, "after @retry(times=3): report = retry(3)(report)", 12, 700, QUIET)
    b += box(60, 92, 640, 100, "acc") + t(76, 114, "wrapper(*args, **kwargs)  — loops up to 3 times, catches exceptions", 13, 800)
    b += named(380, 160, 300, 44, "original report()  (kept inside)")
    b += t(24, 232, "functools.wraps copies __name__, __doc__ and the signature from report onto wrapper.", 12, 600, QUIET)
    return svg(pid, 250, "A decorator returns a wrapper that holds the original function", b)


C1 = {"map": c1_map, "lookup": c1_lookup, "mro": c1_mro, "create": c1_create, "compose": c1_compose,
      "alias": c1_alias, "gen": c1_gen, "conc": c1_conc, "deco": c1_deco}


# ================= generic builders (used by every topic) =================
import math

def _lines(s):
    return [] if not s else s.split("\n")


def _nbox(cx, cy, w, h, name, body, kind, nsize=13):
    out = box(cx - w / 2, cy - h / 2, w, h, kind)
    bl = _lines(body)
    if name:
        nsize = round(max(9.5, min(nsize, (w - 14) / (len(name) * 0.6))), 1)
    bs = round(max(9, min(11.5, (w - 14) / (max([len(l) for l in bl] + [1]) * 0.55))), 1)
    if not name:
        y0 = cy - (len(bl) - 1) * 8 + 4
        for i, l in enumerate(bl):
            out += t(cx, y0 + i * 16, l, 12, 600, INK, "middle")
        return out
    if not bl:
        return out + t(cx, cy + 4, name, nsize, 800, anchor="middle")
    y0 = cy - (len(bl) * 16) / 2 + 4
    out += t(cx, y0, name, nsize, 800, anchor="middle")
    for i, l in enumerate(bl):
        out += t(cx, y0 + 18 + i * 16, l, bs, 600, QUIET, "middle")
    return out


def _bh(body):
    return 40 + 16 * len(_lines(body)) if body else 44


def _wn(notes, width=112):
    import textwrap
    out = []
    for n in notes:
        out += textwrap.wrap(n, width) or [""]
    return out


def notes_block(y, notes):
    out = ""
    for i, n in enumerate(notes):
        out += t(24, y + i * 20, n, 12, 600, QUIET)
    return out


def flow(pid, title, steps, cols=3, notes=()):
    """steps: (name, body, kind). Snakes left-to-right across rows."""
    notes = _wn(notes)
    gap = 32
    w = (712 - (cols - 1) * gap) / cols
    rows = [steps[i:i + cols] for i in range(0, len(steps), cols)]
    y = 56
    b = ""
    prev = None
    for r, row in enumerate(rows):
        h = max(_bh(s[1]) for s in row)
        cy = y + h / 2
        for c, (n, body, k) in enumerate(row):
            cx = 24 + w / 2 + c * (w + gap)
            b += _nbox(cx, cy, w, h, n, body, k or "plain")
            if c > 0:
                b += line(f"M{cx - w / 2 - gap} {cy}H{cx - w / 2}", pid)
            elif prev:
                px, pb = prev
                mid = y - 14
                b += line(f"M{px} {pb}V{mid}H{cx}V{y}", pid)
        last_cx = 24 + w / 2 + (len(row) - 1) * (w + gap)
        prev = (last_cx, y + (h + h) / 2 - h / 2 + h / 2)
        prev = (last_cx, cy + h / 2)
        y += h + 28
    b += notes_block(y + 6, notes)
    return svg(pid, int(y + 10 + 20 * len(notes)), title, b)


def layers(pid, title, rows, notes=(), lw=200):
    """rows: (name, body, kind) stacked full-width bands."""
    notes = _wn(notes)
    y = 52
    b = ""
    for n, body, k in rows:
        b += box(24, y, 712, 40, k or "plain") + t(40, y + 25, n, 13, 800) + t(24 + lw, y + 25, body, 12, 600, QUIET)
        y += 46
    b += notes_block(y + 16, notes)
    return svg(pid, int(y + 20 + 20 * len(notes)), title, b)


def _clip(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2) / abs(dx) if dx else 1e9
    sy = (h / 2) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s


def arch(pid, title, nodes, edges, h, notes=()):
    """nodes: id -> (cx, cy, w, h, name, body, kind). edges: (a, b, label[, opts]) or ('path', d, label, lx, ly[, opts])."""
    notes = _wn(notes)
    b = ""
    for e in edges:
        opts = e[5] if e[0] == "path" and len(e) > 5 else (e[3] if e[0] != "path" and len(e) > 3 else "")
        dash = "dash" in opts
        green = "green" in opts
        if e[0] == "path":
            _, d, lab, lx, ly = e[:5]
            b += line(d, pid, green, dash)
        else:
            a, c, lab = e[0], e[1], e[2]
            A, C = nodes[a], nodes[c]
            x1, y1 = _clip(A[0], A[1], A[2] + 4, A[3] + 4, C[0], C[1])
            x2, y2 = _clip(C[0], C[1], C[2] + 6, C[3] + 6, A[0], A[1])
            d = f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"
            if "both" in opts:
                b += f"<path d='{d}' fill='none' stroke='{EDGE}' stroke-width='1.4' marker-start='url(#{pid}-a)' marker-end='url(#{pid}-a)'/>"
            else:
                b += line(d, pid, green, dash)
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 5
            if len(e) > 4:
                lx += e[4][0]; ly += e[4][1]
        if lab:
            lab_s = lab.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            b += (f"<text x='{lx:.1f}' y='{ly:.1f}' font-size='11' font-weight='700' fill='{QUIET}' text-anchor='middle' "
                  f"paint-order='stroke' stroke='#ffffff' stroke-width='4' stroke-linejoin='round'>{lab_s}</text>")
    for k, (cx, cy, w, hh, n, body, kind) in nodes.items():
        if kind == "zone":
            b = box(cx - w / 2, cy - hh / 2, w, hh, "tint") + t(cx - w / 2 + 12, cy - hh / 2 + 20, n, 12, 800, QUIET) + b
        else:
            b += _nbox(cx, cy, w, hh, n, body, kind or "plain")
    b += notes_block(h + 4, notes)
    return svg(pid, int(h + 14 + 20 * len(notes)), title, b)


def seq(pid, title, actors, msgs, notes=()):
    """actors: names. msgs: (i, j, label[, opts]); i == j draws a note on that lifeline."""
    notes = _wn(notes)
    n = len(actors)
    xs = [24 + 712 * (k + 0.5) / n for k in range(n)]
    y0 = 56
    b = ""
    for k, a in enumerate(actors):
        b += box(xs[k] - 70, y0, 140, 34, "acc") + t(xs[k], y0 + 22, a, 13, 800, anchor="middle")
    y = y0 + 64
    body = ""
    for m in msgs:
        i, j, lab = m[0], m[1], m[2]
        opts = m[3] if len(m) > 3 else ""
        if i == j:
            nw = max(180, len(lab) * 6.4 + 24)
            nx = min(max(xs[i] - nw / 2, 24), 736 - nw)
            body += box(nx, y - 14, nw, 26, "tint") + t(nx + nw / 2, y + 3, lab, 11.5, 700, QUIET, "middle")
        else:
            x1 = xs[i] + (4 if j > i else -4)
            x2 = xs[j] + (-4 if j > i else 4)
            body += line(f"M{x1:.1f} {y}H{x2:.1f}", pid, "green" in opts, "dash" in opts)
            body += (f"<text x='{(xs[i] + xs[j]) / 2:.1f}' y='{y - 6}' font-size='11.5' font-weight='700' fill='{INK}' text-anchor='middle' "
                     f"paint-order='stroke' stroke='#ffffff' stroke-width='4'>{lab.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')}</text>")
        y += 34
    for k in range(n):
        b += f"<line x1='{xs[k]}' y1='{y0 + 34}' x2='{xs[k]}' y2='{y - 10}' stroke='{EDGE}' stroke-dasharray='3 4'/>"
    b += body + notes_block(y + 10, notes)
    return svg(pid, int(y + 14 + 20 * len(notes)), title, b)


def gantt(pid, title, rows, tmax, step=1, notes=(), unit=""):
    """rows: (label, [(start, end, text, kind)]). Time axis 0..tmax."""
    notes = _wn(notes)
    x0, x1 = 170, 736
    X = lambda v: x0 + (x1 - x0) * v / tmax
    y = 64
    b = ""
    v = 0
    while v <= tmax + 1e-9:
        b += f"<line x1='{X(v):.1f}' y1='{y - 8}' x2='{X(v):.1f}' y2='{y + len(rows) * 40}' stroke='#ece6fb'/>" + t(X(v), y - 12, f"{v:g}{unit}", 10.5, 600, QUIET, "middle")
        v += step
    for lab, segs in rows:
        b += t(24, y + 22, lab, 12.5, 800)
        for s, e, txt, k in segs:
            b += box(X(s), y + 6, X(e) - X(s), 28, k or "acc") + t((X(s) + X(e)) / 2, y + 25, txt, 11.5, 800, anchor="middle")
        y += 40
    b += notes_block(y + 18, notes)
    return svg(pid, int(y + 24 + 20 * len(notes)), title, b)


def cards(pid, title, cols, notes=()):
    """cols: (head, [lines], kind) side by side."""
    notes = _wn(notes)
    n = len(cols)
    gap = 14
    w = (712 - (n - 1) * gap) / n
    h = 44 + 18 * max(len(c[1]) for c in cols)
    b = ""
    longest = max([len(l) for c in cols for l in c[1]] + [1])
    fs = max(9.5, min(11.5, (w - 22) / (longest * 0.56)))
    hl = max(len(c[0]) for c in cols)
    hs = max(10.5, min(13, (w - 22) / (hl * 0.62)))
    for i, (head, ls, k) in enumerate(cols):
        x = 24 + i * (w + gap)
        b += box(x, 52, w, h, k or "plain") + t(x + 12, 74, head, round(hs, 1), 800)
        for j, l in enumerate(ls):
            b += t(x + 12, 98 + j * 18, l, round(fs, 1), 600, QUIET)
    b += notes_block(52 + h + 24, notes)
    return svg(pid, int(52 + h + 30 + 20 * len(notes)), title, b)
