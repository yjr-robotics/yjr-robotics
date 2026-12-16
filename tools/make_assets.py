#!/usr/bin/env python3
"""Generate the desktop and mobile headers used by the profile README.

Run from the repository root:  python3 tools/make_assets.py
Writes assets/<name>-dark.svg and assets/<name>-light.svg.

The header plot uses the planned left-arm joint targets and phase durations
of the G1 grasp controller (safe-start pose + per-phase deltas). It is a
plot of planned targets. No measured trajectories are used.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": dict(
        panel="#161b22", box="#0d1117", border="#30363d", grid="#21262d",
        text="#e6edf3", muted="#9198a1", faint="#656c76",
        teal="#2dd4bf", blue="#58a6ff", violet="#bc8cff", amber="#e3b341",
        red="#ff7b72", green="#3fb950",
    ),
    "light": dict(
        panel="#f6f8fa", box="#ffffff", border="#d1d9e0", grid="#e6eaef",
        text="#1f2328", muted="#59636e", faint="#8c959f",
        teal="#0e8a7d", blue="#0969da", violet="#8250df", amber="#9a6700",
        red="#cf222e", green="#1a7f37",
    ),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def doc(w, h, title, desc, c, body, css=""):
    markers = "".join(
        f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c[k]}"/></marker>'
        for k in ("muted", "red", "amber", "violet", "teal")
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d">\n'
        f"<title id=\"t\">{esc(title)}</title><desc id=\"d\">{esc(desc)}</desc>\n"
        f"<defs>{markers}</defs>\n"
        "<style>\n"
        f".s{{font-family:{SANS}}} .m{{font-family:{MONO}}}\n"
        f"{css}\n"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}\n"
        "</style>\n"
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{c["panel"]}" stroke="{c["border"]}"/>\n'
        f"{body}\n</svg>\n"
    )


def text(x, y, s, c, *, cls="s", size=12, fill="text", weight=None, anchor="start", spacing=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}" fill="{c[fill]}"'
        f' text-anchor="{anchor}"{w}{ls}{extra}>{esc(s)}</text>'
    )


# ---------------------------------------------------------------- header

# Left-arm joints (G1 29-DoF indexing): 15 shoulder pitch, 16 shoulder roll, 18 elbow.
SAFE_START = {15: 0.290546, 16: 0.130748, 18: 0.980525}
DELTAS = {
    "fold": {15: 1.00, 16: 0.32, 18: -1.80},
    "raise": {15: -1.00, 16: 0.32, 18: -1.80},
    "reach": {15: -1.00, 16: 0.08, 18: -0.19},
    "lift": {15: -1.00, 16: 0.08, 18: -1.00},
}
# (phase label, arm target after phase or None to hold, duration s)
SEQUENCE = [
    ("enable", None, 1.0),       # arm_sdk weight 0 -> 1, hold q0
    ("fold", "fold", 2.2),
    ("raise", "raise", 4.2),
    ("reach", "reach", 3.0),
    ("grasp", None, 0.5 + 1.4 + 2.5 + 2.0 + 1.0),  # hold, thumb open, thumb ready, close, hold
    ("lift", "lift", 2.0),
    ("hover", None, 3.0),
]


def header(c):
    W, H = 960, 300
    px0, pw = 508, 420
    total = sum(d for _, _, d in SEQUENCE)
    X = lambda t: px0 + t / total * pw

    # joint traces
    q = dict(SAFE_START)
    t = 0.0
    pts = {j: [(0.0, q[j])] for j in q}
    bounds = []
    for name, target, dur in SEQUENCE:
        t += dur
        if target:
            q = {j: SAFE_START[j] + DELTAS[target][j] for j in q}
        for j in q:
            pts[j].append((t, q[j]))
        bounds.append((name, t))

    lo, hi, top, bot = -1.05, 1.45, 80, 168
    Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)

    def path(series):
        return "M" + " L".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in series)

    joints = [(15, "teal", "shoulder pitch"), (16, "violet", "shoulder roll"), (18, "blue", "elbow")]

    # weight lane (arm_sdk control weight)
    wt, wb = 182, 200
    weight = f"M{X(0):.1f},{wb} L{X(1.0):.1f},{wt} L{X(total):.1f},{wt}"

    # hand lane (mean normalised finger command of the Revo2 poses)
    ht, hb = 212, 230
    t_grasp0 = sum(d for _, _, d in SEQUENCE[:4]) + 0.5
    t_ready = t_grasp0 + 1.4
    t_close = t_ready + 2.5
    hs = lambda v: hb - v / 0.55 * (hb - ht)
    hand = (
        f"M{X(0):.1f},{hb} L{X(t_ready):.1f},{hb} L{X(t_ready + 0.7):.1f},{hs(1000 / 6000):.1f} "
        f"L{X(t_close):.1f},{hs(1000 / 6000):.1f} L{X(t_close + 1.0):.1f},{hs(3030 / 6000):.1f} "
        f"L{X(total):.1f},{hs(3030 / 6000):.1f}"
    )

    b = []
    # ---- left block
    b.append(text(40, 66, "HUMANOID ROBOTICS · EMBODIED AI", c, cls="m", size=12, fill="teal", spacing=1.6, weight=600))
    b.append(text(40, 114, "Humanoid software,", c, size=31, weight=700))
    b.append(text(40, 152, "tested on real hardware.", c, size=31, weight=700))
    b.append(text(40, 190, "Automation undergrad · Unitree G1 arm–hand control,", c, size=15, fill="muted"))
    b.append(text(40, 211, "real-time voice interaction, ROS navigation", c, size=15, fill="muted"))
    pill_w = 366
    b.append(
        f'<rect x="40" y="234" width="{pill_w}" height="30" rx="15" fill="{c["box"]}" stroke="{c["green"]}" stroke-opacity="0.55"/>'
        f'<circle cx="58" cy="249" r="8" fill="{c["green"]}" opacity="0.25" class="pulse"/>'
        f'<circle cx="58" cy="249" r="4" fill="{c["green"]}"/>'
    )
    b.append(text(72, 253.5, "open to humanoid / embodied-AI internships", c, cls="m", size=12, fill="text"))

    # ---- right plot
    b.append(text(px0, 50, "G1 LEFT ARM · PLANNED TARGETS · 50 Hz", c, cls="m", size=11, fill="muted", spacing=0.6))
    lx = px0
    for _, col, label in joints:
        b.append(f'<line x1="{lx}" y1="64" x2="{lx + 14}" y2="64" stroke="{c[col]}" stroke-width="2.4" stroke-linecap="round"/>')
        b.append(text(lx + 20, 67.5, label, c, cls="m", size=10.5, fill="muted"))
        lx += 20 + len(label) * 6.4 + 18
    # grasp band
    b.append(f'<rect x="{X(t_grasp0 - 0.5):.1f}" y="76" width="{X(bounds[4][1]) - X(t_grasp0 - 0.5):.1f}" height="158" fill="{c["amber"]}" opacity="0.07"/>')
    # zero line and phase separators
    b.append(f'<line x1="{px0}" y1="{Y(0):.1f}" x2="{px0 + pw}" y2="{Y(0):.1f}" stroke="{c["grid"]}" stroke-width="1"/>')
    b.append(text(px0 + pw + 4, Y(0) + 3.5, "0", c, cls="m", size=9.5, fill="faint"))
    prev = 0.0
    for name, tb in bounds:
        if name != "hover":
            b.append(f'<line x1="{X(tb):.1f}" y1="76" x2="{X(tb):.1f}" y2="234" stroke="{c["border"]}" stroke-dasharray="2 4"/>')
        if name not in ("enable",):
            label = "hold" if name == "hover" else name
            b.append(text((X(prev) + X(tb)) / 2, 252, label, c, cls="m", size=10.5, fill="muted", anchor="middle"))
        prev = tb
    # traces
    for i, (j, col, _) in enumerate(joints):
        b.append(
            f'<path d="{path(pts[j])}" fill="none" stroke="{c[col]}" stroke-width="2.2" stroke-linejoin="round" '
            f'stroke-linecap="round" pathLength="1" class="draw" style="animation-delay:{0.15 * i:.2f}s"/>'
        )
    b.append(text(X(1.0) + 6, wb - 3, "arm_sdk weight", c, cls="m", size=9.5, fill="faint"))
    b.append(f'<path d="{weight}" fill="none" stroke="{c["violet"]}" stroke-width="1.8" pathLength="1" class="draw"/>')
    b.append(text(px0 + 4, hb - 6, "Revo2 finger cmd", c, cls="m", size=9.5, fill="faint"))
    b.append(f'<path d="{hand}" fill="none" stroke="{c["amber"]}" stroke-width="1.8" pathLength="1" class="draw" style="animation-delay:.3s"/>')
    # playhead
    b.append(
        f'<g class="ph"><line x1="{px0}" y1="74" x2="{px0}" y2="236" stroke="{c["text"]}" stroke-width="1.2" opacity="0.55"/>'
        f'<path d="M{px0 - 4},72 L{px0 + 4},72 L{px0},78 z" fill="{c["text"]}" opacity="0.7"/></g>'
    )
    b.append(text(px0, 276, "commanded targets from my grasp controller · not logged data", c, cls="m", size=10, fill="faint"))

    css = (
        f".draw{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 2.6s cubic-bezier(.3,.7,.2,1) both}}\n"
        f"@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}\n"
        f".ph{{animation:sweep 11s linear 1.2s infinite both}}\n"
        f"@keyframes sweep{{0%{{transform:translateX(0);opacity:0}}4%{{opacity:1}}94%{{opacity:1}}100%{{transform:translateX({pw}px);opacity:0}}}}\n"
        f".pulse{{transform-origin:58px 249px;animation:pulse 2.4s ease-out infinite}}\n"
        f"@keyframes pulse{{0%{{transform:scale(.6);opacity:.55}}100%{{transform:scale(1.9);opacity:0}}}}"
    )
    return doc(
        W, H,
        "Humanoid software, tested on real hardware",
        "Automation undergraduate working on Unitree G1 arm and dexterous-hand control, real-time voice "
        "interaction and ROS navigation; open to humanoid and embodied-AI internships. The plot shows the "
        "planned left-arm joint targets, arm_sdk control weight and Revo2 finger command of the G1 grasp sequence.",
        c, "\n".join(b), css,
    )


def compact_header(c):
    """A readable mobile title and the same three planned trajectories."""
    duration = sum(t for _, _, t in SEQUENCE)
    body = [
        text(20, 29, "UNITREE G1   /   ROBOT SOFTWARE", c,
             cls="m", weight=600, size=15, fill="teal", spacing=0.7),
        text(20, 64, "Humanoid software,", c, weight=700, size=25),
        text(20, 93, "tested on real hardware.", c, weight=700, size=25),
        text(20, 130, "Left arm  ·  planned targets", c, size=15, fill="muted"),
    ]
    for axis, color in ((15, "teal"), (16, "violet"), (18, "blue")):
        value = SAFE_START[axis]
        points = [(0, value)]
        seconds = 0.0
        for _, target, dt in SEQUENCE:
            seconds += dt
            if target:
                value = SAFE_START[axis] + DELTAS[target][axis]
            points.append((seconds, value))
        coords = " ".join(f"{20 + t*320/duration:.1f},{168 - v*19:.1f}" for t, v in points)
        body.append(
            f'<polyline points="{coords}" stroke="{c[color]}" fill="none" '
            'stroke-linejoin="round" stroke-linecap="round" stroke-width="2.4" '
            'pathLength="1" class="trace"/>')
    return doc(360, 207, "Humanoid software, tested on real hardware",
               "Planned left-arm joint targets for a G1 grasp.", c, "\n".join(body),
               ".trace{stroke-dasharray:1;animation:reveal 2.6s ease-out both}"
               "@keyframes reveal{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme, palette in THEMES.items():
        for name, render in (("header", header), ("compact", compact_header)):
            (OUT / f"{name}-{theme}.svg").write_text(render(palette), encoding="utf-8")
