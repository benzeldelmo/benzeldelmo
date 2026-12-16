"""Social-profile layout for the GitHub README: light + dark SVGs with embedded Inter and real project images.

Usage: python build_social.py <out_dir>
Needs: fonttools, brotli, pillow; fonts/, icons/, images/ next to this file.
"""
import base64, io, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
from build_cards import Doc, width, wrap, esc, icon

HERE = Path(__file__).parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "assets")
OUT.mkdir(parents=True, exist_ok=True)
W = 840

THEMES = {
    "light": dict(ink="#262626", sub="#737373", line="#DBDBDB", fill="#EFEFEF", bubble="#EFEFEF", field="#FFFFFF"),
    "dark": dict(ink="#F5F5F5", sub="#A8A8A8", line="#30363D", fill="#262A30", bubble="#262A30", field="#0D1117"),
}
BLUE, HEART = "#2563EB", "#FF3040"
RING = ["#F9CE34", "#EE2A7B", "#6228D7"]  # story-ring gradient
H_RING = ["#EE2A7B", "#6228D7"]

NAME, USER = "Benzel Delmo", "benzeldelmo"
BIO = ["Hi, I am Benzel!", "Building thoughtful software for real-world problems."]
META = [("graduation-cap", "BS Information Technology"),
        ("school", "Batangas State University – The National Engineering University, Alangilan Campus")]
STATS = [("3", "projects"), ("14", "tools"), ("8", "repositories")]  # 8 = public repos on GitHub today

PROJECTS = [
    dict(key="respondee", title="Respondee", img="landing.png", focus=(0.18, 0.5), badge="arrow-up-right",
         caption="A research participation platform connecting researchers with verified students within their university community.",
         tags="#react #fastapi #gemini", note="Live demo"),
    dict(key="floodcast", title="Floodcast", img="city-iso.webp", focus=(0.5, 0.5), badge="lock",
         caption="IoT flood monitoring. ESP32 sensors collect water-level readings and make the data accessible.",
         tags="#esp32 #arduino #supabase", note="Private repo"),
    dict(key="dormming", title="DormMing", img="01-cover.jpg", focus=(0.5, 0.35), badge="layers",
         caption="Helps roommates organize and track shared dorm expenses, bills and balances.",
         tags="#java #springboot #react", note="Repository"),
]
STACK = ["JavaScript", "TypeScript", "Python", "Java", "React", "Node.js", "Vite",
         "Tailwind CSS", "Supabase", "Git", "GitHub", "VS Code", "Arduino", "ESP32"]


# ---------- helpers ----------
def lucide(d, name, x, y, size, color, sw=1.8, fill="none"):
    src = (HERE / "icons" / f"{name}.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", src, flags=re.S)
    d.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" fill="{fill}" stroke="{color}" '
          f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def brand(d, name, x, y, size, color):
    inner, grid = icon(name)
    d.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({size / grid:.4f})" fill="{color}">{inner}</g>')


def jpeg_uri(img, quality=82):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def square_crop(path, px, focus):
    im = Image.open(path)
    w, h = im.size
    s = min(w, h)
    fx, fy = focus
    left = min(max(int(fx * w - s / 2), 0), w - s)
    top = min(max(int(fy * h - s / 2), 0), h - s)
    return im.crop((left, top, left + s, top + s)).resize((px, px), Image.LANCZOS)


def gradient(d, gid, colors, x1="0", y1="1", x2="1", y2="0"):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    d.add(f'<defs><linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient></defs>')


AVATAR = None


def avatar_uri():
    global AVATAR
    if AVATAR is None:
        im = Image.open(HERE / "images" / "benzel.webp")
        w, h = im.size  # portrait: face sits in the upper middle
        s = int(w * 0.72)
        left, top = (w - s) // 2, int(h * 0.02)
        AVATAR = jpeg_uri(im.crop((left, top, left + s, top + s)).resize((320, 320), Image.LANCZOS), 85)
    return AVATAR


def avatar(d, cx, cy, r, ring=True, gid="ring"):
    if ring:
        gradient(d, gid, RING)
        d.add(f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" stroke="url(#{gid})" stroke-width="3.5"/>')
    d.add(f'<defs><clipPath id="av{gid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
          f'<image href="{avatar_uri()}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" clip-path="url(#av{gid})"/>')


# ---------- profile header ----------
def profile(t):
    cx, cy, r = 112, 112, 78
    x = 258
    col = W - x - 8
    d = Doc(0, "")
    avatar(d, cx, cy, r)
    d.text(x, 52, USER, 26, 500, t["ink"])
    sx = x
    for n, label in STATS:
        d.text(sx, 100, n, 18, 700, t["ink"])
        sx += width(n, 18, 700) + 6
        d.text(sx, 100, label, 18, 400, t["ink"])
        sx += width(label, 18, 400) + 34
    y = 146
    d.text(x, y, NAME, 17, 700, t["ink"])
    for line in BIO:
        y += 25
        d.text(x, y, line, 17, 400, t["ink"])
    y += 12
    for name, label in META:
        lines = wrap(label, 16, 400, col - 30)
        y += 26
        lucide(d, name, x, y - 15, 18, t["sub"])
        for k, ln in enumerate(lines):
            d.text(x + 28, y + k * 23, ln, 16, 400, t["sub"])
        y += 23 * (len(lines) - 1)
    d.h = round(max(y + 24, cy + r + 24))
    d.label = f"{NAME} (@{USER}). " + " ".join(BIO) + " " + ". ".join(m for _, m in META) + "."
    return d


# ---------- action buttons (each its own linked image) ----------
def button(t, kind):
    w, h = 416, 46
    d = Doc(h + 4, "", w=420)
    x0 = 0 if kind == "follow" else 4
    if kind == "follow":
        d.label = "Follow Benzel on GitHub"
        d.add(f'<rect x="{x0}" y="2" width="{w}" height="{h}" rx="12" fill="{BLUE}"/>')
        tw = width("Follow", 16, 600)
        lucide(d, "user-plus", x0 + w / 2 - (tw + 28) / 2, 2 + h / 2 - 9, 18, "#FFFFFF", 2)
        d.text(x0 + w / 2 - (tw + 28) / 2 + 28, 2 + h / 2 + 6, "Follow", 16, 600, "#FFFFFF")
    else:
        d.label = "Like: star this profile on GitHub"
        d.add(f'<rect x="{x0}" y="2" width="{w}" height="{h}" rx="12" fill="{t["fill"]}"/>')
        tw = width("Like", 16, 600)
        hx, hy = x0 + w / 2 - (tw + 30) / 2, 2 + h / 2 - 10
        # heart beats once and fills, like a double-tap
        src = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", (HERE / "icons/heart.svg").read_text(), flags=re.S)
        d.add(f'<g transform-origin="{hx + 10:.1f}px {hy + 10:.1f}px">'
              f'<animateTransform attributeName="transform" type="scale" begin="1.2s" dur="0.6s" '
              f'values="1;1.35;0.9;1" keyTimes="0;0.35;0.7;1" fill="freeze"/>'
              f'<g transform="translate({hx:.1f} {hy:.1f}) scale({20 / 24:.4f})" fill="none" stroke="{t["ink"]}" stroke-width="2" '
              f'stroke-linecap="round" stroke-linejoin="round">'
              f'<set attributeName="fill" to="{HEART}" begin="1.35s" fill="freeze"/>'
              f'<set attributeName="stroke" to="{HEART}" begin="1.35s" fill="freeze"/>{src}</g></g>')
        d.text(hx + 30, 2 + h / 2 + 6, "Like", 16, 600, t["ink"])
    return d


# ---------- highlights ----------
def highlights(t):
    per_row, r = 7, 36
    gap = (W - 16 - per_row * 2 * (r + 5)) / (per_row - 1)
    rows = [STACK[i:i + per_row] for i in range(0, len(STACK), per_row)]
    row_h = 2 * (r + 5) + 44
    d = Doc(round(len(rows) * row_h + 8), "Highlights: " + ", ".join(STACK) + ".")
    for ri, row in enumerate(rows):
        for ci, name in enumerate(row):
            cx = 8 + (r + 5) + ci * (2 * (r + 5) + gap)
            cy = 8 + (r + 5) + ri * row_h
            d.add(f'<circle cx="{cx:.1f}" cy="{cy}" r="{r + 4}" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="{t["fill"]}"/>')
            brand(d, name, cx - 15, cy - 15, 30, t["ink"])
            d.text(cx, cy + r + 30, name, 14, 500, t["ink"], anchor="middle")
            assert width(name, 14, 500) < 2 * (r + 5) + gap - 6, name
    return d


# ---------- tab bar ----------
def tabs(t):
    d = Doc(54, "Posts")
    d.add(f'<line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{t["line"]}"/>')
    tw = width("POSTS", 13, 600, 0.1) + 24
    x = W / 2 - tw / 2
    d.add(f'<line x1="{x - 8:.1f}" y1="1" x2="{x + tw + 8:.1f}" y2="1" stroke="{t["ink"]}" stroke-width="1.5"/>')
    lucide(d, "grid-3x3", x, 20, 14, t["ink"], 2.2)
    d.text(x + 24, 32, "POSTS", 13, 600, t["ink"], 0.1)
    return d


# ---------- grid tiles ----------
def tile(t, p, i):
    s, cw = 276, 280
    x0 = (0, 2, 4)[i]
    d = Doc(s, f"{p['title']} post. {p['note']}.", w=cw)
    img = jpeg_uri(square_crop(HERE / "images" / p["img"], 552, p["focus"]))
    d.add(f'<defs><clipPath id="c{i}"><rect x="{x0}" width="{s}" height="{s}" rx="4"/></clipPath>'
          f'<linearGradient id="g{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="#000" stop-opacity="0.62"/></linearGradient></defs>'
          f'<g clip-path="url(#c{i})"><image href="{img}" x="{x0}" width="{s}" height="{s}" preserveAspectRatio="xMidYMid slice"/>'
          f'<rect x="{x0}" width="{s}" height="{s}" fill="url(#g{i})"/></g>')
    d.text(x0 + 16, s - 18, p["title"], 20, 700, "#FFFFFF")
    lucide(d, p["badge"], x0 + s - 32, 12, 20, "#FFFFFF", 2.2)
    return d


# ---------- caption list ----------
def caption_row(t, p, i):
    th, pad = 64, 4
    note_w = width(p["note"], 15, 500)
    lines = wrap(p["caption"], 16, 400, W - (th + 20) - 40 - note_w - 24)
    h = max(th, 24 + len(lines) * 22 + 26) + 2 * pad + 14
    d = Doc(round(h), f"{p['title']}: {p['caption']} {p['tags']}. {p['note']}.")
    img = jpeg_uri(square_crop(HERE / "images" / p["img"], 128, p["focus"]))
    d.add(f'<defs><clipPath id="t{i}"><rect x="0" y="{pad + 7}" width="{th}" height="{th}" rx="10"/></clipPath></defs>'
          f'<image href="{img}" x="0" y="{pad + 7}" width="{th}" height="{th}" clip-path="url(#t{i})" preserveAspectRatio="xMidYMid slice"/>')
    x = th + 20
    y = pad + 7 + 17
    d.text(x, y, p["title"], 17, 700, t["ink"])
    for k, ln in enumerate(lines):
        d.text(x, y + 24 + k * 22, ln, 16, 400, t["ink"])
    d.text(x, y + 24 + len(lines) * 22 + 2, p["tags"], 15, 500, BLUE if t["ink"] == "#262626" else "#58A6FF")
    d.text(W - 26, pad + 7 + th / 2 + 5, p["note"], 15, 500, t["sub"], anchor="end")
    lucide(d, "chevron-right", W - 22, pad + 7 + th / 2 - 9, 18, t["sub"], 2)
    assert x + max(width(l, 16, 400) for l in lines) < W - 40 - note_w - 12, p["title"]
    d.add(f'<line x1="{x}" y1="{h - 0.5}" x2="{W}" y2="{h - 0.5}" stroke="{t["line"]}"/>')
    return d


# ---------- DM chat ----------
QUERY = "What does Benzel work on?"
REPLIES = [
    "Hi! Benzel is a BS Information Technology student at Batangas State University.",
    "Benzel builds software end to end, from the interface people use to the sensors that feed it data.",
    "Focus areas: full-stack, IoT, AI, software engineering and UI/UX design.",
]


def dm(t):
    pad, fs, lh = 16, 17, 23
    maxw = 520
    d = Doc(0, f"Animated chat with Benzel's assistant. Question: {QUERY} Replies: {' '.join(REPLIES)}")
    S = lambda v: f"{v:.2f}s"
    t0, cps = 0.8, 0.05
    t1 = t0 + len(QUERY) * cps
    t2 = t1 + 0.35            # send
    typing = (t2 + 0.5, 1.1)  # typing dots
    gaps = 0.9

    # header
    gradient(d, "dmr", H_RING)
    d.add(f'<circle cx="{pad + 22}" cy="34" r="22" fill="url(#dmr)"/>')
    lucide(d, "bot", pad + 10, 22, 24, "#FFFFFF", 2)
    d.text(pad + 56, 30, "Benzel's assistant", 17, 700, t["ink"])
    d.add(f'<circle cx="{pad + 61}" cy="45" r="4" fill="#2BB673"/>')
    d.text(pad + 70, 50, "Active now", 14, 400, t["sub"])
    d.add(f'<line x1="0" y1="72.5" x2="{W}" y2="72.5" stroke="{t["line"]}"/>')

    y = 96
    # visitor bubble (right, blue) appears on send
    qw = width(QUERY, fs, 400) + 32
    d.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{S(t2)}" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 12;0 0" begin="{S(t2)}" dur="0.3s" '
          f'calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>'
          f'<rect x="{W - pad - qw:.1f}" y="{y}" width="{qw:.1f}" height="44" rx="22" fill="{BLUE}"/>')
    d.text(W - pad - qw + 16, y + 28.5, QUERY, fs, 400, "#FFFFFF")
    d.add("</g>")
    y += 60

    # typing dots, then replies one by one
    ts, tdur = typing
    dots_y = y
    d.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{S(ts)}"/><set attributeName="opacity" to="0" begin="{S(ts + tdur)}"/>'
          f'<rect x="{pad + 44}" y="{dots_y}" width="70" height="40" rx="20" fill="{t["bubble"]}"/>')
    for k in range(3):
        cx = pad + 44 + 21 + k * 14
        d.add(f'<circle cx="{cx}" cy="{dots_y + 20}" r="4" fill="{t["sub"]}">'
              f'<animate attributeName="cy" values="{dots_y + 20};{dots_y + 14};{dots_y + 20}" dur="0.6s" begin="{S(ts + k * 0.15)}" repeatCount="3"/></circle>')
    d.add("</g>")

    begin = ts + tdur
    last_box = None
    for k, msg in enumerate(REPLIES):
        lines = wrap(msg, fs, 400, maxw)
        bw = max(width(l, fs, 400) for l in lines) + 32
        bh = len(lines) * lh + 21
        bx = pad + 44
        d.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{S(begin)}" fill="freeze"/>'
              f'<animateTransform attributeName="transform" type="translate" values="0 10;0 0" begin="{S(begin)}" dur="0.3s" '
              f'calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>'
              f'<rect x="{bx}" y="{y}" width="{bw:.1f}" height="{bh}" rx="20" fill="{t["bubble"]}"/>')
        for j, ln in enumerate(lines):
            d.text(bx + 16, y + 28 + j * lh, ln, fs, 400, t["ink"])
        if k == len(REPLIES) - 1:  # small avatar under the last bubble, like a chat app
            d.add(f'<circle cx="{pad + 16}" cy="{y + bh - 14}" r="14" fill="url(#dmr)"/>')
            lucide(d, "bot", pad + 7, y + bh - 23, 18, "#FFFFFF", 2)
        d.add("</g>")
        last_box = (bx, y, bw, bh, begin)
        y += bh + 8
        begin += gaps
    # visitor double-taps the last reply: heart reaction
    bx, by, bw, bh, b = last_box
    hb = b + 0.9
    hx, hy = bx + bw - 14, by + bh - 6
    src = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", (HERE / "icons/heart.svg").read_text(), flags=re.S)
    d.add(f'<g opacity="0" transform-origin="{hx + 12}px {hy + 11}px"><set attributeName="opacity" to="1" begin="{S(hb)}" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="scale" values="0;1.3;1" keyTimes="0;0.6;1" begin="{S(hb)}" dur="0.4s" fill="freeze"/>'
          f'<circle cx="{hx + 12}" cy="{hy + 11}" r="14" fill="{t["field"]}" stroke="{t["line"]}"/>'
          f'<g transform="translate({hx + 4} {hy + 3}) scale({16 / 24:.4f})" fill="{HEART}" stroke="{HEART}" stroke-width="2">{src}</g></g>')
    y += 22

    # composer
    fy, fh = y, 48
    d.add(f'<rect x="{pad + .5}" y="{fy + .5}" width="{W - 2 * pad - 1}" height="{fh - 1}" rx="24" fill="{t["field"]}" stroke="{t["line"]}"/>')
    ty = fy + 30
    tx = pad + 22
    d.text(tx, ty, "Message…", fs, 400, t["sub"],
           anim=f'<set attributeName="opacity" to="0" begin="{S(t0)}"/><set attributeName="opacity" to="1" begin="{S(t2)}"/>')
    cum = [width(QUERY[:k], fs, 400) for k in range(len(QUERY) + 1)]
    keys = ";".join(f"{k / len(QUERY):.4f}" for k in range(len(QUERY) + 1))
    d.add(f'<clipPath id="typed"><rect x="{tx}" y="{fy}" width="0" height="{fh}">'
          f'<animate attributeName="width" calcMode="discrete" values="{";".join(f"{c:.1f}" for c in cum)}" keyTimes="{keys}" '
          f'begin="{S(t0)}" dur="{S(t1 - t0)}" fill="freeze"/></rect></clipPath><g clip-path="url(#typed)">')
    d.text(tx, ty, QUERY, fs, 400, t["ink"], anim=f'<set attributeName="opacity" to="0" begin="{S(t2)}"/>')
    d.add("</g>")
    d.add(f'<rect x="{tx}" y="{fy + 13}" width="2" height="22" rx="1" fill="{BLUE}" opacity="0">'
          f'<set attributeName="opacity" to="1" begin="{S(t0)}"/>'
          f'<animate attributeName="x" calcMode="discrete" values="{";".join(f"{tx + c:.1f}" for c in cum)}" keyTimes="{keys}" begin="{S(t0)}" dur="{S(t1 - t0)}" fill="freeze"/>'
          f'<set attributeName="visibility" to="hidden" begin="{S(t2)}"/></rect>')
    # right side: heart icon, swapped for "Send" while typing
    hxx = W - pad - 40
    d.add(f'<g><set attributeName="opacity" to="0" begin="{S(t0)}"/><set attributeName="opacity" to="1" begin="{S(t2)}"/>')
    lucide(d, "heart", hxx, fy + 12, 24, t["ink"], 1.8)
    d.add("</g>")
    d.text(W - pad - 20, ty, "Send", fs, 600, BLUE, anchor="end", attrs=' opacity="0"',
           anim=f'<set attributeName="opacity" to="1" begin="{S(t0)}"/><set attributeName="opacity" to="0" begin="{S(t2)}"/>')
    d.h = round(fy + fh + 8)
    return d


# ---------- footer ----------
def footer(t):
    d = Doc(76, "GitHub: @benzeldelmo")
    d.add(f'<line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{t["line"]}"/>')
    label = "@benzeldelmo"
    tw = 22 + 10 + width(label, 15, 500)
    x = W / 2 - tw / 2
    brand(d, "GitHub", x, 30, 22, t["ink"])
    d.text(x + 32, 46, label, 15, 500, t["ink"])
    return d


if __name__ == "__main__":
    for mode, t in THEMES.items():
        docs = {"profile": profile(t), "follow": button(t, "follow"), "like": button(t, "like"),
                "highlights": highlights(t), "tabs": tabs(t), "dm": dm(t), "footer": footer(t)}
        for i, p in enumerate(PROJECTS):
            docs[f"tile-{p['key']}"] = tile(t, p, i)
            docs[f"post-{p['key']}"] = caption_row(t, p, i)
        for name, d in docs.items():
            (OUT / f"{name}-{mode}.svg").write_text(d.render())
    print("ok")
