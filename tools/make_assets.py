#!/usr/bin/env python3
"""Generate the SVG figures used by the profile README.

Run from the repository root:  python3 tools/make_assets.py
Writes assets/<name>-dark.svg and assets/<name>-light.svg.

The header plot uses the planned left-arm joint targets and phase durations
of the G1 grasp controller (safe-start pose + per-phase deltas). It is a
plot of commanded targets, not of logged joint data.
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


def box(x, y, w, h, title, sub, c, accent, *, dashed=False, title_size=12.5, sub_size=10):
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    cx = x + w / 2
    if sub:
        ty, sy = y + h / 2 - 3, y + h / 2 + 12
    else:
        ty, sy = y + h / 2 + 4.5, None
    out = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{c["box"]}" '
        f'stroke="{c[accent]}" stroke-width="1.3"{dash}/>',
        f'<rect x="{x + 8:.1f}" y="{y:.1f}" width="{w - 16:.1f}" height="2.5" rx="1.2" fill="{c[accent]}"/>' if not dashed else "",
        text(cx, ty, title, c, size=title_size, weight=600, anchor="middle"),
    ]
    if sub:
        out.append(text(cx, sy, sub, c, cls="m", size=sub_size, fill="muted", anchor="middle"))
    return "".join(out)


def arrow(points, c, color="muted", *, dashed=False, width=1.3):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    return (
        f'<path d="{d}" fill="none" stroke="{c[color]}" stroke-width="{width}"{dash} '
        f'stroke-linejoin="round" marker-end="url(#ah-{color})"/>'
    )


def chip(x, y, s, c, color, *, size=10.5, pad=9, h=22, filled=False):
    w = len(s) * size * 0.61 + 2 * pad
    fill = c[color] if filled else c["box"]
    tf = "box" if filled else color
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" '
        f'stroke="{c[color]}" stroke-width="1.1"/>'
        + text(x + w / 2, y + h / 2 + size * 0.36, s, c, cls="m", size=size, fill=tf, anchor="middle")
    ), w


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


# ---------------------------------------------------------------- grasp

def grasp(c):
    W, H = 960, 290
    b = []
    b.append(text(24, 30, "CONTROL FLOW · Python · unitree_sdk2py rt/arm_sdk · Revo2 over Modbus", c, cls="m", size=11, fill="muted", spacing=0.5))
    # legend
    lx = 556
    for col, lab in (("violet", "control hand-over"), ("teal", "left arm, 5 joints"), ("amber", "Revo2 hand")):
        b.append(f'<rect x="{lx}" y="21" width="10" height="10" rx="2" fill="{c[col]}"/>')
        b.append(text(lx + 15, 30, lab, c, cls="m", size=10.5, fill="muted"))
        lx += 15 + len(lab) * 6.4 + 16

    steps = [
        ("pose check", "≤ 2.4 rad", "violet"),
        ("take control", "w 0 → 1", "violet"),
        ("fold", "forearm in", "teal"),
        ("raise", "folded arm", "teal"),
        ("reach", "to pre-grasp", "teal"),
        ("thumb ready", "+ feedback", "amber"),
        ("grasp", "fingers close", "amber"),
        ("lift", "and hold", "teal"),
        ("retract", "w 1 → 0", "violet"),
    ]
    x0, y0, bw, bh, gap = 24, 52, 92, 50, 10.5
    xs = []
    for i, (t1, t2, col) in enumerate(steps):
        x = x0 + i * (bw + gap)
        xs.append(x)
        b.append(box(x, y0, bw, bh, t1, t2, c, col))
        if i:
            b.append(arrow([(x - gap + 1, y0 + bh / 2), (x - 1, y0 + bh / 2)], c))
    b.append(text(x0, y0 + bh + 18, "50 Hz linear joint interpolation per phase · hand moves only at phase boundaries · w = arm_sdk weight", c, cls="m", size=10, fill="faint"))

    # abort lane
    ay = 150
    b.append(text(x0, ay + 4, "ON ANY EXCEPTION", c, cls="m", size=11, fill="red", weight=700, spacing=0.8))
    bus_l, bus_r = xs[2] + bw / 2, xs[7] + bw / 2
    for i in range(2, 8):
        cx = xs[i] + bw / 2
        b.append(f'<line x1="{cx:.1f}" y1="{y0 + bh + 26}" x2="{cx:.1f}" y2="{ay - 6}" stroke="{c["red"]}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.8"/>')
    b.append(f'<line x1="{bus_l:.1f}" y1="{ay - 6}" x2="{bus_r:.1f}" y2="{ay - 6}" stroke="{c["red"]}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.8"/>')
    cx = xs[2] + bw / 2
    b.append(arrow([(cx, ay - 6), (cx, ay + 14)], c, "red", dashed=True))
    x = xs[2] - 6
    chain = ["open hand", "fold back", "retract outward", "home pose", "w 1 → 0, release"]
    for i, s in enumerate(chain):
        svg, w = chip(x, ay + 16, s, c, "red")
        b.append(svg)
        x += w
        if i < len(chain) - 1:
            b.append(arrow([(x + 2, ay + 27), (x + 16, ay + 27)], c, "red"))
            x += 18

    # vision lane
    vy = 228
    b.append(text(x0, vy + 4, "VISION (SEPARATE)", c, cls="m", size=11, fill="muted", weight=700, spacing=0.8))
    x = xs[2] - 6
    vchain = [("YOLOv8 + RGB-D", "blue"), ("placement hint", "blue"), ("person adjusts bottle", "muted")]
    for i, (s, col) in enumerate(vchain):
        svg, w = chip(x, vy + 16, s, c, col)
        b.append(svg)
        x += w
        if i < len(vchain) - 1:
            b.append(arrow([(x + 2, vy + 27), (x + 16, vy + 27)], c))
            x += 18
    b.append(text(x + 14, vy + 25, "not in the control loop:", c, cls="m", size=10.5, fill="faint"))
    b.append(text(x + 14, vy + 39, "the arm runs a fixed trajectory", c, cls="m", size=10.5, fill="faint"))

    return doc(
        W, H,
        "G1 grasp controller: control flow",
        "Pose check, arm_sdk weight ramp 0 to 1, fold, raise, reach, thumb ready with feedback, grasp, lift, "
        "retract and weight ramp 1 to 0. Any exception opens the hand, folds back, retracts outward, returns home "
        "and releases control. YOLOv8 and RGB-D only give a placement hint to the person; they are not in the control loop.",
        c, "\n".join(b),
    )


# ---------------------------------------------------------------- voice

def voice(c):
    W, H = 960, 300
    b = []
    b.append(text(24, 30, "ON-ROBOT AUDIO FRONT-END · NumPy · 16 kHz mono · 20 ms frames", c, cls="m", size=11, fill="muted", spacing=0.5))
    row = [
        ("G1 mic", "16 kHz PCM", "muted", 104),
        ("high-pass", "90 Hz", "muted", 96),
        ("STFT", "512 / 256 hop", "teal", 112),
        ("Wiener gain", "per frequency bin", "teal", 140),
        ("VAD gate", "300 ms pre-roll", "violet", 122),
        ("streaming ASR", "cloud, final text", "blue", 136),
    ]
    x, y0, bh, gap = 24, 46, 50, 30
    pos = {}
    for i, (t1, t2, col, w) in enumerate(row):
        b.append(box(x, y0, w, bh, t1, t2, c, col))
        pos[t1] = (x, w)
        if i:
            b.append(arrow([(x - gap + 2, y0 + bh / 2), (x - 2, y0 + bh / 2)], c))
        x += w + gap
    # noise PSD feedback
    wx, ww = pos["Wiener gain"]
    nx, nw, ny = wx + ww / 2 - 92, 184, 128
    b.append(box(nx, ny, nw, 46, "noise spectrum", "α 0.94 · 0.998 in speech", c, "teal", sub_size=10))
    b.append(arrow([(wx + ww / 2, ny - 2), (wx + ww / 2, y0 + bh + 2)], c, "teal"))
    vx, vw = pos["VAD gate"]
    b.append(arrow([(vx + vw / 2, y0 + bh + 2), (vx + vw / 2, ny + 23), (nx + nw + 2, ny + 23)], c, "violet"))
    b.append(text(vx + vw / 2 + 8, ny + 8, "speech → slow", c, cls="m", size=10, fill="violet"))
    b.append(text(vx + vw / 2 + 8, ny + 20, "the update", c, cls="m", size=10, fill="violet"))
    b.append(text(nx - 10, ny + 12, "robot-noise prior", c, cls="m", size=10, fill="faint", anchor="end"))
    b.append(text(nx - 10, ny + 25, "+ 2 s calibration", c, cls="m", size=10, fill="faint", anchor="end"))

    # carriage return from ASR to dialogue row
    ax, aw = pos["streaming ASR"]
    ry = 196
    b.append(text(24, ry - 26, "DIALOGUE · Python threads + queue", c, cls="m", size=11, fill="muted", spacing=0.5))
    b.append(arrow([(ax + aw / 2, y0 + bh + 2), (ax + aw / 2, ry - 12), (84, ry - 12), (84, ry + 4)], c))
    y1 = ry + 6
    b.append(box(24, y1, 120, bh, "final transcript", "event", c, "blue"))
    b.append(arrow([(146, y1 + bh / 2), (172, y1 + bh / 2)], c))
    b.append(box(174, y1, 84, bh, "queue", "thread-safe", c, "muted"))
    b.append(arrow([(260, y1 + bh / 2), (286, y1 + bh / 2)], c))
    b.append(box(288, y1, 150, bh, "worker thread", "local retrieval", c, "teal"))
    # outcomes
    ox = 486
    outs = [
        ("confident  → answer by TTS → G1 speaker", "teal"),
        ("ambiguous  → ask a follow-up question", "amber"),
        ("weak match → stay silent, log only", "muted"),
    ]
    for i, (s, col) in enumerate(outs):
        oy = y1 - 12 + i * 27
        b.append(arrow([(440, y1 + bh / 2), (462, y1 + bh / 2), (462, oy + 11), (ox - 2, oy + 11)], c))
        svg, _ = chip(ox, oy, s, c, col)
        b.append(svg)
    b.append(text(ox, y1 + 84, "barge-in: say “stop” while it speaks → playback stops, it keeps listening", c, cls="m", size=10.5, fill="violet"))
    return doc(
        W, H,
        "G1 voice Q&A pipeline",
        "16 kHz microphone audio passes a 90 Hz high-pass, a streaming STFT with 512-point frames and 256 hop, "
        "and a Wiener gain whose noise spectrum updates slowly while the VAD detects speech. A VAD gate with 300 ms "
        "pre-roll feeds streaming ASR. Final transcripts go through a queue to a worker thread for local retrieval: "
        "confident matches are spoken, ambiguous ones trigger a follow-up question, weak ones stay silent. Saying stop "
        "during playback stops it.",
        c, "\n".join(b),
    )


# ---------------------------------------------------------------- navigation

def nav(c):
    W, H = 960, 318
    b = []
    b.append(text(24, 30, "MISSION STATE MACHINE · ROS 1 Melodic · rospy", c, cls="m", size=11, fill="muted", spacing=0.5))
    steps = [
        ("start cue", "voice", "muted"),
        ("go to clue", "move_base", "teal"),
        ("recognize", "camera", "blue"),
        ("order tasks", "from clues", "violet"),
        ("navigate", "move_base + TEB", "teal"),
        ("arrived?", "position + yaw", "violet"),
        ("announce", "after arrival", "amber"),
        ("finish", "", "muted"),
    ]
    x0, y0, bw, bh, gap = 24, 66, 100, 50, 15.7
    xs = []
    for i, (t1, t2, col) in enumerate(steps):
        x = x0 + i * (bw + gap)
        xs.append(x)
        b.append(box(x, y0, bw, bh, t1, t2, c, col, sub_size=9.5))
        if i:
            b.append(arrow([(x - gap + 1, y0 + bh / 2), (x - 1, y0 + bh / 2)], c))
    # re-shoot loop under "recognize"
    rx = xs[2]
    b.append(arrow([(rx + 30, y0 + bh + 2), (rx + 30, y0 + bh + 22), (rx + 70, y0 + bh + 22), (rx + 70, y0 + bh + 3)], c, "amber"))
    b.append(text(rx + 50, y0 + bh + 38, "fail → shift pose, re-shoot", c, cls="m", size=10, fill="amber", anchor="middle"))
    # next-task loop over navigate..announce
    nx_, ax_ = xs[4] + bw / 2, xs[6] + bw / 2
    b.append(arrow([(ax_, y0 - 2), (ax_, y0 - 18), (nx_, y0 - 18), (nx_, y0 - 3)], c))
    b.append(text((nx_ + ax_) / 2, y0 - 23, "next task", c, cls="m", size=10, fill="muted", anchor="middle"))

    # velocity guard
    gy = 196
    b.append(text(24, gy - 14, "VELOCITY GUARD NODE · between the planner and the base", c, cls="m", size=11, fill="muted", spacing=0.5))
    b.append(box(24, gy, 136, 50, "move_base + TEB", "cmd_vel", c, "teal"))
    b.append(arrow([(162, gy + 25), (196, gy + 25)], c))
    b.append(box(198, gy, 176, 50, "TTC guard", "clearance ÷ closing speed", c, "red", sub_size=9.5))
    b.append(arrow([(376, gy + 25), (410, gy + 25)], c))
    b.append(box(412, gy, 104, 50, "base", "safe cmd_vel", c, "muted"))
    b.append(box(208, gy + 72, 156, 30, "LiDAR scan + footprint", "", c, "blue", dashed=True, title_size=11))
    b.append(arrow([(286, gy + 70), (286, gy + 52)], c))

    # vector illustration
    ox, oy = 560, gy
    b.append(f'<rect x="{ox + 330}" y="{oy}" width="14" height="104" rx="3" fill="{c["faint"]}" opacity="0.45"/>')
    b.append(text(ox + 324, oy + 100, "obstacle", c, cls="m", size=10, fill="faint", anchor="end"))
    rx_, ry_ = ox + 150, oy + 70
    b.append(f'<rect x="{rx_ - 26}" y="{ry_ - 20}" width="52" height="40" rx="6" fill="{c["box"]}" stroke="{c["muted"]}" stroke-width="1.3"/>')
    b.append(text(rx_, ry_ + 34, "car", c, cls="m", size=10, fill="muted", anchor="middle"))
    # commanded v (diagonal into the wall), kept tangential, removed inward
    b.append(arrow([(rx_ + 2, ry_ - 2), (rx_ + 118, ry_ - 62)], c, "muted", dashed=True))
    b.append(text(rx_ + 104, ry_ - 66, "v planned", c, cls="m", size=10, fill="muted", anchor="end"))
    b.append(arrow([(rx_, ry_), (rx_, ry_ - 60)], c, "teal", width=2))
    b.append(text(rx_ - 8, ry_ - 50, "kept", c, cls="m", size=10, fill="teal", anchor="end"))
    b.append(f'<line x1="{rx_ + 28}" y1="{ry_}" x2="{rx_ + 120}" y2="{ry_}" stroke="{c["red"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    b.append(f'<path d="M{rx_ + 114},{ry_ - 6} L{rx_ + 126},{ry_ + 6} M{rx_ + 114},{ry_ + 6} L{rx_ + 126},{ry_ - 6}" stroke="{c["red"]}" stroke-width="2"/>')
    b.append(text(rx_ + 36, ry_ + 16, "inward part scaled down", c, cls="m", size=10, fill="red"))
    b.append(text(ox, gy - 14, "near: shrink the inward part · TTC too low: stop", c, cls="m", size=10.5, fill="muted"))
    return doc(
        W, H,
        "ROS 1 patrol car: mission state machine and velocity guard",
        "Start cue, go to clue, recognize (on failure shift pose and re-shoot), order tasks from the clues, navigate "
        "with move_base and TEB, check arrival by position and yaw, announce, next task or finish. A guard node between "
        "the planner and the base uses LiDAR points and the footprint to scale down only the velocity component "
        "heading into a nearby obstacle, and stops translation when time to collision is too short.",
        c, "\n".join(b),
    )


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in (("header", header), ("grasp", grasp), ("voice", voice), ("nav", nav)):
        for theme, c in THEMES.items():
            p = OUT / f"{name}-{theme}.svg"
            p.write_text(fn(c), encoding="utf-8")
            print("wrote", p.relative_to(OUT.parent))


if __name__ == "__main__":
    main()
