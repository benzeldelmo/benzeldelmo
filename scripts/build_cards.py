"""Generate the profile README's SVG cards (light + dark) with an embedded, subset Inter font.

Usage: python build_cards.py <out_dir>
Needs: fonttools + brotli; ./fonts/inter-latin-{400,500,600,700}-normal.woff2; ./icons/*.svg
"""
import base64, io, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = Path(__file__).parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "assets")
FONTS = {w: HERE / f"fonts/inter-latin-{w}-normal.woff2" for w in (400, 500, 600, 700)}
FONTS["serif"] = HERE / "fonts/source-serif-4-latin-400-normal.woff2"  # chat answer voice
_tt = {w: TTFont(p) for w, p in FONTS.items()}

THEMES = {
    "light": dict(card="#F5F5F7", stroke="#E6E6EB", ink="#1D1D1F", body="#424245", sub="#6E6E73",
                  quiet="#86868B", link="#0066CC", rule="#DCDCE1"),
    "dark": dict(card="#1C1C1E", stroke="#2C2C2E", ink="#F5F5F7", body="#D2D2D7", sub="#A1A1A6",
                 quiet="#86868B", link="#2997FF", rule="#38383A"),
}
W = 840


def width(s, size, weight, track=0.0):
    f = _tt[weight]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / upm + track * size * max(len(s) - 1, 0)


def wrap(s, size, weight, maxw, track=0.0):
    out, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, size, weight, track) > maxw:
            out.append(line)
            line = word
        else:
            line = trial
    return out + [line]


esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Doc:
    """Collects text runs so each SVG embeds only the glyphs it uses."""

    def __init__(self, h, label, w=None):
        self.h, self.label, self.parts, self.used = h, label, [], {}
        self.w = w or W

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size, weight, fill, track=0.0, anchor="start", attrs="", anim=""):
        self.used.setdefault(weight, set()).update(s)
        ls = f' letter-spacing="{track * size:.2f}"' if track else ""
        an = f' text-anchor="{anchor}"' if anchor != "start" else ""
        fw = ' style="font-family:\'S\',Georgia,serif" font-weight="400"' if weight == "serif" else f' font-weight="{weight}"'
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{fw} fill="{fill}"{ls}{an}{attrs}>{esc(s)}{anim}</text>')

    def render(self):
        faces = []
        for w, chars in sorted(self.used.items(), key=lambda kv: str(kv[0])):
            opts = subset.Options()
            opts.flavor, opts.layout_features = "woff2", ["kern", "liga", "calt"]
            font = TTFont(FONTS[w])
            sub = subset.Subsetter(opts)
            sub.populate(text="".join(chars))
            sub.subset(font)
            buf = io.BytesIO()
            font.flavor = "woff2"
            font.save(buf)
            data = base64.b64encode(buf.getvalue()).decode()
            fam, fw = ("S", 400) if w == "serif" else ("P", w)
            faces.append(f"@font-face{{font-family:'{fam}';font-weight:{fw};src:url(data:font/woff2;base64,{data}) format('woff2')}}")
        style = "<style>" + "".join(faces) + "text{font-family:'P',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}</style>"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-label="{esc(self.label)}">{style}{"".join(self.parts)}</svg>\n')


def card(d, x, y, w, h, t, r=28):
    d.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" fill="{t["card"]}" stroke="{t["stroke"]}"/>')


def arrow(d, x, y, size, color):
    # Drawn so it renders the same in every font; (x, y) is the text baseline at the arrow's left edge.
    s = size * 0.5
    top = y - size * 0.68
    d.add(f'<path d="M{x:.1f} {top + s:.1f} L{x + s:.1f} {top:.1f} M{x + s * .3:.1f} {top:.1f} H{x + s:.1f} V{top + s * .7:.1f}" '
          f'fill="none" stroke="{color}" stroke-width="{size * .1:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- hero ----------
NAME, HEADLINE = "Hi, I am Benzel!", "Building thoughtful software for real-world problems."
META = [("graduation-cap", "BS Information Technology"),
        ("school", "Batangas State University – The National Engineering University\nAlangilan Campus")]


def line_icon(d, name, x, y, size, color):
    """Lucide outline icon (ISC license), 24px grid, top-left at (x, y)."""
    src = (HERE / "icons" / f"{name}.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", src, flags=re.S)
    d.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" fill="none" stroke="{color}" '
          f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def hero(t):
    pad, inner = 60, W - 120
    name_s, head_s, meta_s, ic = 64, 26, 18, 22
    assert width(HEADLINE, head_s, 500) <= inner, "headline overflows"
    y_name = pad + name_s * 0.76
    y_head = y_name + 20 + head_s
    y_rule = y_head + 36
    y_meta = y_rule + 30 + meta_s * 0.72
    row, lh = 36, 26
    tx = pad + ic + 12
    rows = [(n, [ln for part in label.split("\n") for ln in wrap(part, meta_s, 500, W - pad - tx)]) for n, label in META]
    h = y_meta + row * (len(rows) - 1) + lh * sum(len(r) - 1 for _, r in rows) + pad - 8
    d = Doc(round(h), f"{NAME} {HEADLINE} " + ". ".join(m.replace("\n", ", ") for _, m in META) + ".")
    card(d, 0, 0, W, d.h, t, 32)
    d.text(pad, y_name, NAME, name_s, 700, t["ink"], -0.03)
    d.text(pad, y_head, HEADLINE, head_s, 500, t["sub"], -0.01)
    d.add(f'<line x1="{pad}" y1="{y_rule:.1f}" x2="{W - pad}" y2="{y_rule:.1f}" stroke="{t["rule"]}"/>')
    y = y_meta
    for icon_name, lines in rows:
        line_icon(d, icon_name, pad, y - meta_s * 0.36 - ic / 2 + 1, ic, t["ink"])
        for k, line in enumerate(lines):
            d.text(tx, y + k * lh, line, meta_s, 500, t["sub"])
        y += row + lh * (len(lines) - 1)
    return d


# ---------- projects ----------
SECTION, STRACK = 34, -0.02


def section_title(d, text_, t):
    d.text(2, SECTION * 0.9, text_, SECTION, 700, t["ink"], STRACK)
    return SECTION + 34  # space under the section title


def project_block(d, x, y, w, p, t, sizes, h=None):
    title, desc, foot = sizes
    pad = 44 if w == W else 36
    inner = w - 2 * pad
    lines = wrap(p["desc"], desc, 400, inner if w < W else inner * 0.8)
    body_h = pad + title + 18 + len(lines) * desc * 1.45 + 36 + 1 + 26 + foot + pad - 10
    h = h or body_h
    card(d, x, y, w, h, t)
    cy = y + pad + title * 0.8
    d.text(x + pad, cy, p["title"], title, 700, t["ink"], -0.02)
    cy += 18
    for i, line in enumerate(lines):
        d.text(x + pad, cy + desc * 1.2 + i * desc * 1.45, line, desc, 400, t["body"])
    fy = y + h - pad + 10 - foot * 0.25
    ry = fy - foot - 22
    d.add(f'<line x1="{x + pad}" y1="{ry:.1f}" x2="{x + w - pad}" y2="{ry:.1f}" stroke="{t["rule"]}"/>')
    d.text(x + pad, fy, p["tags"], foot, 500, t["sub"])
    if p.get("link"):
        aw = foot * 0.5 + 4
        d.text(x + w - pad - aw - 6, fy, p["link"], foot, 600, t["link"], anchor="end")
        arrow(d, x + w - pad - aw + 2, fy, foot, t["link"])
    else:
        d.text(x + w - pad, fy, p["note"], foot, 500, t["sub"], anchor="end")
    assert width(p["tags"], foot, 500) + width(p.get("link") or p["note"], foot, 600) + 24 < inner, p["title"]
    return body_h


PROJECTS = {
    "respondee": dict(title="Respondee", link="Live demo", tags="React · FastAPI · Gemini",
                      desc="A research participation platform connecting researchers with verified students within their university community."),
    "floodcast": dict(title="Floodcast", note="Private", tags="ESP32 · Arduino · Supabase",
                      desc="IoT flood monitoring. ESP32 sensors collect water-level readings and make the data accessible."),
    "dormming": dict(title="DormMing", link="Repository", tags="Java · Spring Boot · React",
                     desc="Helps roommates organize and track shared dorm expenses, bills and balances."),
}


def respondee(t):
    probe = Doc(0, "")
    h = project_block(probe, 0, 0, W, PROJECTS["respondee"], t, (42, 23, 18))
    top = SECTION + 34
    p = PROJECTS["respondee"]
    d = Doc(round(top + h), f"Selected work. {p['title']}. {p['desc']} Live demo.")
    section_title(d, "Selected work", t)
    project_block(d, 0, top, W, p, t, (42, 23, 18), h)
    return d


def halves(t):
    """Floodcast and DormMing share one height; each is its own 420px image (card + 8px half-gutter)."""
    sizes = (34, 21, 16)
    probe = Doc(0, "")
    h = max(project_block(probe, 0, 0, 412, PROJECTS[k], t, sizes) for k in ("floodcast", "dormming"))
    out = {}
    for k, x0 in (("floodcast", 0), ("dormming", 8)):
        p = PROJECTS[k]
        d = Doc(round(h), f"{p['title']}. {p['desc']} {'Repository.' if p.get('link') else 'Private repository.'}")
        project_block(d, x0, 0, 412, p, t, sizes, round(h))
        d.width_override = 420
        out[k] = d
    return out


# ---------- toolkit ----------
GROUPS = [
    ("Languages", ["JavaScript", "TypeScript", "Python", "Java"]),
    ("Frontend and backend", ["React", "Node.js", "Vite", "Tailwind CSS"]),
    ("Tools and platforms", ["Supabase", "Git", "GitHub", "VS Code"]),
    ("Hardware", ["Arduino", "ESP32"]),
]
ICON_FILES = {"JavaScript": "javascript", "TypeScript": "typescript", "Python": "python", "Java": "openjdk",
              "React": "react", "Node.js": "nodedotjs", "Vite": "vite", "Tailwind CSS": "tailwindcss",
              "Supabase": "supabase", "Git": "git", "GitHub": "github", "VS Code": "vscode",
              "Arduino": "arduino", "ESP32": "espressif", "Claude": "claude"}


def icon(name):
    src = (HERE / "icons" / f"{ICON_FILES[name]}.svg").read_text()
    grid = float(re.search(r'viewBox="0 0 (\d+)', src).group(1))
    inner = re.sub(r"<title>.*?</title>", "", re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", src, flags=re.S))
    return inner, grid


def toolkit(t):
    top = SECTION + 34
    row_h, pad, label_w = 92, 44, 220
    lab, item, ic, gap = 17, 18, 26, 28
    h = top + len(GROUPS) * row_h + 16
    d = Doc(round(h), "Toolkit. " + ". ".join(f"{g}: {', '.join(i)}" for g, i in GROUPS) + ".")
    section_title(d, "Toolkit", t)
    card(d, 0, top, W, h - top, t)
    for r, (group, items) in enumerate(GROUPS):
        ry = top + 8 + r * row_h
        base = ry + row_h / 2 + lab * 0.36
        if r:
            d.add(f'<line x1="{pad}" y1="{ry:.1f}" x2="{W - pad}" y2="{ry:.1f}" stroke="{t["rule"]}"/>')
        d.text(pad, base, group, lab, 600, t["ink"])
        x = pad + label_w
        for name in items:
            inner, grid = icon(name)
            s = ic / grid
            d.add(f'<g transform="translate({x:.1f} {ry + row_h / 2 - ic / 2:.1f}) scale({s:.4f})" fill="{t["ink"]}">{inner}</g>')
            d.text(x + ic + 10, base, name, item, 500, t["sub"])
            x += ic + 10 + width(name, item, 500) + gap
        assert x - gap <= W - pad, f"{group} overflows by {x - gap - (W - pad):.0f}px"
    return d


# ---------- chat (animated intro) ----------
CLAUDE = "#D97757"  # Claude's brand terracotta (Simple Icons), the page's only accent
QUERY = "What does Benzel work on?"
ANSWER = [
    "Benzel is a second-year IT student at Batangas State University who builds software end to end, "
    "from the interface people use to the sensors that feed it data.",
    "Focus areas: full-stack development, IoT, AI, software engineering and UI/UX design.",
]
CHAT_EXTRA = {"light": dict(bubble="#E8E8ED", field="#FFFFFF"), "dark": dict(bubble="#2C2C2E", field="#141415")}


def chat(t, mode):
    x = CHAT_EXTRA[mode]
    pad, q, a, alh = 40, 19, 21, 32
    tx, tw = 84, W - 84 - 56
    paras = [wrap(p_, a, "serif", tw) for p_ in ANSWER]
    resp_top = 170
    resp_h = sum(len(p_) for p_ in paras) * alh + (len(paras) - 1) * 14
    comp_y = resp_top + resp_h + 34
    h = comp_y + 56 + 24
    d = Doc(round(h), f"Animated chat. Question: {QUERY} Claude answers: {' '.join(ANSWER)}")
    card(d, 0, 0, W, h, t)

    # timeline (seconds)
    t0, cps = 0.6, 0.055
    t1 = t0 + len(QUERY) * cps
    t2 = t1 + 0.4
    t3 = t2 + 1.3
    words = [w_ for p_ in paras for line in p_ for w_ in line.split()]
    per = 0.045
    te = t3 + len(words) * per + 0.3
    S = lambda v: f"{v:.2f}s"

    def mark(cx, cy, size, spin):
        inner, grid = icon("Claude")
        sc = size / grid
        rot = ""
        if spin:
            turns = max(1, round((te - t2) / 1.1))
            rot = (f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" '
                   f'dur="1.1s" begin="{S(t2)}" repeatCount="{turns}"/>')
        d.add(f'<g>{rot}<g transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({sc:.4f})" fill="{CLAUDE}">{inner}</g></g>')

    # header
    mark(pad + 11, 50, 22, False)
    d.text(pad + 32, 56.5, "Claude", 17, 600, t["ink"])

    # user bubble: appears on send
    bw = width(QUERY, q, 400) + 40
    bx, by = W - pad - bw, 86
    d.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{S(t2)}" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 14;0 0" begin="{S(t2)}" dur="0.35s" '
          f'calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>'
          f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="48" rx="24" fill="{x["bubble"]}"/>')
    d.text(bx + 20, by + 30.5, QUERY, q, 400, t["ink"])
    d.add("</g>")

    # response: spinning mark, then words stream in
    mark(pad + 14, resp_top + 4, 26, True)
    i, y = 0, resp_top + a * 0.95 - 4
    for p_ in paras:
        for line in p_:
            cx = tx
            for w_ in line.split():
                begin = S(t3 + i * per)
                d.text(cx, y, w_, a, "serif", t["ink"], attrs=' opacity="0"',
                       anim=f'<animate attributeName="opacity" from="0" to="1" begin="{begin}" dur="0.3s" fill="freeze"/>')
                cx += width(w_ + " ", a, "serif")
                i += 1
            y += alh
        y += 14

    # composer: types the query, then sends it
    fx, fw_ = 24, W - 48
    d.add(f'<rect x="{fx + .5}" y="{comp_y + .5}" width="{fw_ - 1}" height="55" rx="20" fill="{x["field"]}" stroke="{t["stroke"]}"/>')
    ty = comp_y + 34.5
    d.text(fx + 22, ty, "Reply to Claude…", q, 400, t["quiet"], attrs=' opacity="1"',
           anim=f'<set attributeName="opacity" to="0" begin="{S(t0)}"/><set attributeName="opacity" to="1" begin="{S(t2)}"/>')
    cum = [width(QUERY[:k], q, 400) for k in range(len(QUERY) + 1)]
    vals = ";".join(f"{c:.1f}" for c in cum)
    keys = ";".join(f"{k / len(QUERY):.4f}" for k in range(len(QUERY) + 1))
    d.add(f'<clipPath id="typed"><rect x="{fx + 22}" y="{comp_y}" width="0" height="56">'
          f'<animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{keys}" begin="{S(t0)}" dur="{S(t1 - t0)}" fill="freeze"/></rect></clipPath>')
    d.add('<g clip-path="url(#typed)">')
    d.text(fx + 22, ty, QUERY, q, 400, t["ink"], anim=f'<set attributeName="opacity" to="0" begin="{S(t2)}"/>')
    d.add("</g>")
    # caret follows the typing and blinks until send
    d.add(f'<rect x="{fx + 22}" y="{comp_y + 17}" width="2" height="23" rx="1" fill="{t["ink"]}">'
          f'<animate attributeName="x" calcMode="discrete" values="{";".join(f"{fx + 22 + c:.1f}" for c in cum)}" keyTimes="{keys}" begin="{S(t0)}" dur="{S(t1 - t0)}" fill="freeze"/>'
          f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite" end="{S(t2)}"/>'
          f'<set attributeName="visibility" to="hidden" begin="{S(t2)}"/></rect>')
    # send button lights up while there is text
    sx, sy = fx + fw_ - 34, comp_y + 28
    d.add(f'<circle cx="{sx}" cy="{sy}" r="16" fill="{t["rule"]}">'
          f'<set attributeName="fill" to="{CLAUDE}" begin="{S(t0)}"/><set attributeName="fill" to="{t["rule"]}" begin="{S(t2)}"/></circle>'
          f'<path d="M{sx} {sy + 7} V{sy - 7} M{sx - 6} {sy - 1} L{sx} {sy - 7} L{sx + 6} {sy - 1}" fill="none" stroke="#FFFFFF" '
          f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return d


if __name__ == "__main__":
  for mode, t in THEMES.items():
    docs = {"hero": hero(t), "chat": chat(t, mode), "respondee": respondee(t), "stack": toolkit(t), **halves(t)}
    for name, d in docs.items():
        svg = d.render()
        ow = getattr(d, "width_override", None)
        if ow:
            svg = svg.replace(f'width="{W}" height', f'width="{ow}" height').replace(f'viewBox="0 0 {W} ', f'viewBox="0 0 {ow} ')
        (OUT / f"{name}-{mode}.svg").write_text(svg)
    print("ok")
