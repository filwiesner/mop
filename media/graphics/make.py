# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools==4.69.1", "uharfbuzz==0.57.0", "resvg-py==0.6.0", "pillow==13.0.0"]
# ///
"""Draws the pictures in docs/images, and the social preview into this folder: uv run make.py [NAME...]"""
import io, sys
from html import escape
import resvg_py
from PIL import Image
from film import *

OUT = HERE.parent.parent / "docs" / "images"
TAGLINE = "Checks what coding agents write against your rules."
# Units per film page (960) to pixels.
PX = 4 / 3
# The film places code by its top. The baseline is this many sizes below.
CODE_BASE = 1.0
MARKER = "#a1da83"


def page(w, h, body, alt="", corner=20):
    """Pale paper with round corners, so that it looks right on a light and on a dark page."""
    title = f"<title>{escape(alt)}</title>" if alt else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{round(w * PX)}" height="{round(h * PX)}" role="img">{title}'
            f'<rect width="{w}" height="{h}" rx="{corner}" fill="{PALE}"/>{body}</svg>\n')


def raster(svg, width):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=width))))


def place(x, y, k, body):
    return f'<g transform="translate({x} {y}) scale({k})">{body}</g>'


def ink(draw, seed=5, amp=1.5):
    p = Pen(seed, amp)
    draw(p)
    return p.svg()


def say(text, x, y, size, key="", anchor=0.0):
    """Words, with the film's marker behind the ones to remember."""
    if not key:
        return WORDS.text(text, x, y, size, anchor=anchor)
    x -= WORDS.width(text, size) * anchor
    at = text.index(key)
    end = at + len(key) + (text[at + len(key):] == ".")
    # Round ends, which stick out by a fifth of the size.
    w = size * 0.8
    a, b = x + WORDS.width(text[:at], size) + w / 2 - size * 0.2, x + WORDS.width(text[:end], size) - w / 2 + size * 0.2
    y1 = y - size * 0.27
    return ink(lambda p: p.trail(through([(a, y1 + 1), ((a + b) / 2, y1 - 1), (b, y1 + 1)], 8), w, MARKER), 9, 0.8) + WORDS.text(text, x, y, size)


# ── The header and the social preview ──────────────────────────────────────────────────────────

def name_and_mop(seed=77, **mop):
    """The film's last picture: the name in one line, and the mop that wrote it."""
    return ink(lambda p: p.trail(NAME, 25, INK), 77) + ink(lambda p: Body(751, 290, 0.62, **{"t": 62.0, **mop}).draw(p), seed)


HEADER = (960, 345)


def header(**mop):
    words = say(TAGLINE, 480, 303, 30, "your rules", 0.5)
    return page(*HEADER, place(480 - 496 * 0.86, -91, 0.86, name_and_mop(**mop)) + words, ALT["header"])


def social():
    w1, w2 = "Checks what coding agents", "write against your rules."
    words = WORDS.text(w1, 70, 360, 43) + say(w2, 70, 412, 43, "your rules")
    name = ink(lambda p: p.trail(NAME, 25, INK), 77)
    mop = ink(lambda p: Body(790, 414, 2.0, t=62.0, look=(-0.8, -0.1)).draw(p), 77)
    return page(960, 480, place(70 - 219 * 0.98, -92, 0.98, name) + words + mop, corner=0)


# ── How it works ───────────────────────────────────────────────────────────────────────────────

def bars(p, x, y, rows, k=1.0, pitch=25.0, skip=(), seed=0):
    """A page of code. `rows` are (indent, first, second) lengths."""
    for i, (indent, a, b) in enumerate(rows):
        if i in skip:
            continue
        yy = y + i * pitch * k
        p.close(); p.line((x + indent * k, yy), (x + (indent + a) * k, yy), 12 * k, LEAF)
        if b:
            p.close(); p.line((x + (indent + a + 20) * k, yy), (x + (indent + a + 20 + b) * k, yy), 12 * k, LEAF)
    p.close()


ROWS = [(0, 60, 96), (24, 88, 0), (24, 50, 70), (48, 130, 0), (24, 72, 40), (24, 46, 0), (0, 34, 0)]
RULE = ['Fun is "suspend"', "Fun contains call Block", 'Block calls "runBlocking"']


def tick(p, x, y, k):
    p.trail(through([(x + a * k, y + b * k) for a, b in [(0, 76), (16, 98), (30, 116), (60, 62), (106, 0)]], 8), 9 * max(k, 0.8), INK)


def scrap(p, x, y, seed):
    """A bit of another project, with the same mistake circled."""
    for dy, a, b in ((-24, -30, 6), (24, -30, 20)):
        p.close(); p.line((x + a, y + dy), (x + b, y + dy), 7, LEAF)
    worm(p, x - 20, y, 43, 7)
    return loop(x, y, 32, 14, seed, 1.7)


K, PITCH = 0.76, 35
FIXED = 3 * PITCH * K


# One step each, from its left edge and the first line of code.
def found(p, x, y):
    """Someone circles it."""
    bars(p, x, y, ROWS, K, PITCH, skip=(3,))
    worm(p, x + 48 * K, y + FIXED, 104, 10)
    p.trail(circle(x + 48 * K + 50, y + FIXED, 72, 23, 11), 4, INK)


def approved(p, x, y):
    """A person says yes."""
    tick(p, x + 72, y + 102, 0.76)


def checked(p, x, y):
    """The mop finds the same thing in other projects."""
    mop = Body(x + 74, y + 184, 0.78, t=62.0, look=(0.3, -0.9))
    for i, (sx, sy, way) in enumerate([
        (x + 24, y + 42, [(-24, -52), (-54, -84)]),
        (x + 96, y + 4, [(16, -72), (30, -112)]),
        (x + 148, y + 70, [(28, -44), (62, -52)]),
    ]):
        end = scrap(p, sx, sy, 60 + i)
        p.trail(through([(mop.x + a, mop.y + b) for a, b in way] + end, 5), 4, INK)
    mop.draw(p)


def fixed(p, x, y):
    """Right again."""
    bars(p, x, y, ROWS, K, PITCH)


def cursor(x, y):
    """The agent's, like in the film."""
    return f'<rect x="{x + 178 * K + 9:.1f}" y="{y + FIXED - 13:.1f}" width="3.5" height="26" fill="{INK}"/>'


# What to remember of the steps.
KEYS = ["review", "a rule", "why", "fixes it"]


def key_in(line):
    return next((k for k in KEYS if k in line), "")


def how():
    x1, x2, x3, x4 = 48, 272, 567, 771
    y = 62

    def draw(p):
        found(p, x1, y)
        approved(p, x2, y)
        checked(p, x3, y)
        fixed(p, x4, y)

    words = cursor(x4, y) + "".join(colored(s, x2, 72 + i * 30, 16.5) for i, s in enumerate(RULE))
    for x, lines in [(x1, ["Someone finds it", "in review."]), (x2, ["An agent writes a rule.", "A person approves it."]),
                     (x3, ["mop checks", "every project", "and says why."]), (x4, ["The agent", "fixes it."])]:
        for i, s in enumerate(lines):
            words += say(s, x - 5, 290 + i * 29, 23, key_in(s))
    return page(960, 384, ink(draw) + words, ALT["how-it-works"])


def how_phone():
    """The same steps below each other, for a page that's about 360 pixels wide."""
    x, k, pt = 40, 1.3, 30
    body, y = "", 0
    for draw, high, lines in [(found, 288, ["Someone finds it", "in review."]), (approved, 164, ["An agent writes a rule.", "A person approves it."]),
                              (checked, 330, ["mop checks every project", "and says why."]), (fixed, 288, ["The agent fixes it."])]:
        top = y + (62 if draw is checked else 44)
        # The tick goes next to the end of the rule, not below it.
        at = (x + 286, top - 85) if draw is approved else (x, top)
        body += place(*at, 0.85 if draw is approved else k, ink(lambda p: draw(p, 0, 0)))
        if draw is approved:
            body += "".join(colored(s, x, top + 12 + i * 36, 22) for i, s in enumerate(RULE))
        if draw is fixed:
            body += place(*at, k, cursor(0, 0))
        for i, s in enumerate(lines):
            body += say(s, x - 4, y + high + 28 + i * 38, pt, key_in(s))
        y += high + 28 + len(lines) * 38 + 14
    return page(480, y - 6, body, ALT["how-it-works"], corner=16)


# ── A rule and the code it finds: the film at 24 seconds ───────────────────────────────────────

def matching():
    x0, pt, cw, code_y = 330, 27, CODE.width("m", 27), (44, 100, 156)
    rule_y = [256 + i * 45 for i in range(3)]
    b = Body(158, 386, 1.0, t=24.0, look=(0.8, -0.9))
    mid = pt * 0.66

    def draw(p):
        targets = [(x0 + 3.5 * cw, code_y[0] + mid, 3.5 * cw + 11, 21), (x0 + 17.5 * cw, code_y[1] + mid, 13.5 * cw + 32, 30), (x0 + 9.5 * cw, code_y[1] + mid, 5.5 * cw + 12, 20.5)]
        for i, (x, y, rx, ry) in enumerate(targets):
            knot = (288 + i * 11, rule_y[i] + 26 * 0.66)
            lane = knot[0]
            pts = [(b.x + 20, b.y - 70), (b.x + 80, knot[1] + 5), knot, (lane - 2, knot[1] - 34)]
            pts += [(lane, 186), (lane + 4, 122)] if i == 0 else [(lane, 200), (lane + 1, y + 62), (lane + 9, y + 34), (lane + 32, y + 15)]
            color = MOSS if i == 1 else INK
            p.trail(through(pts + loop(x, y, rx, ry, 40 + i), 5), 5, color)
            p.dot(knot, 6.5, color)
        b.draw(p)

    base = pt * CODE_BASE
    words = colored("suspend fun refresh() {", x0, code_y[0] + base, pt)
    words += colored("    runBlocking { api.stops() }", x0, code_y[1] + base, pt, [(4, 17), (30, 31)]) + colored("}", x0, code_y[2] + base, pt)
    words += "".join(colored(s, x0, rule_y[i] + 26 * CODE_BASE, 26) for i, s in enumerate(RULE))
    words += say("mop looks for code where every line is true.", 72, 452, 36, "every line")
    return page(960, 490, ink(draw, int(drawing(24.0))) + words, ALT["matching"])



def names():
    x0, pt, cw, code_y = 330, 27, CODE.width("m", 27), (36, 92, 148)
    rule_y = [250 + i * 45 for i in range(3)]
    lines = ["Button has argument Click", "Click has lambda Block", "Block contains call Save"]
    b = Body(158, 386, 1.0, t=24.0, look=(0.8, -0.9))
    y = code_y[1] + pt * 0.66

    def draw(p):
        # From each new name to its piece of code: from below, from the right and from above, so that none cross.
        for i, (a, z, pad, ry) in enumerate([(4, 24, 34, 41), (14, 24, 12, 30), (16, 22, 7, 19)]):
            cx, rx = x0 + (a + z) / 2 * cw, (z - a) / 2 * cw + pad
            end = (x0 + len(lines[i]) * CODE.width("m", 26) + 14, rule_y[i] + 26 * 0.66)
            lane = 782 + i * 24
            pts = [end, (lane - 30, end[1] + 2), (lane, end[1] - 28)]
            if i == 0:
                pts += [(lane - 4, y + 82), (lane - 40, y + 50)] + loop(cx, y, rx, ry, 50, 0.95)
            elif i == 1:
                pts += [(lane, y + 60), (lane - 22, y + 8), (cx + rx + 30, y - 2)] + loop(cx, y, rx, ry, 51, 0.15)
            else:
                pts += [(lane, y + 40), (lane - 6, y - 30), (lane - 60, y - 60), (cx + 60, y - 50)] + [(2 * cx - q[0], q[1]) for q in loop(cx, y, rx, ry, 52, 4.3)]
            color = MOSS if i == 0 else INK
            p.trail(through(pts, 5), 5, color)
            p.dot(end, 6.5, color)
        b.draw(p)

    base = pt * CODE_BASE
    words = colored("Button(", x0, code_y[0] + base, pt) + colored("    onClick = { save() }", x0, code_y[1] + base, pt) + colored(")", x0, code_y[2] + base, pt)
    words += "".join(colored(s, x0, rule_y[i] + 26 * CODE_BASE, 26) for i, s in enumerate(lines))
    words += say("Each line can name another piece of code.", 72, 452, 36, "name")
    return page(960, 490, ink(draw, 40) + words, ALT["names"])


ALT = {
    "header": "mop: " + TAGLINE,
    "how-it-works": "How mop works: someone finds a mistake in review. An agent writes a rule, and a person approves it. "
    "mop checks every project and says why. The agent fixes it.",
    "matching": "Three conditions, each connected to the code that makes it true: Fun is \"suspend\" to the word suspend, "
    "Fun contains call Block to the whole call, and Block calls \"runBlocking\" to its name.",
    "names": "Three conditions and the code each new name stands for. Click is the argument onClick = { save() }, "
    "Block is the lambda { save() }, and Save is the call save().",
}


def moving():
    """The header, with a mop that looks around. The name stays still: next to text, that's easier on the eyes."""
    fps, seconds = 15, 4 * pi / 1.1  # Two sways of the stick, so the end fits the beginning.
    n, w = round(fps * seconds), 1600
    frames, times, colors = [], [], None
    for f in range(n):
        t = f / fps
        look = (0.0, 0.0)
        for at, to in [(1.6, (-1.0, -0.2)), (4.0, (-0.8, 0.9)), (6.2, (0.0, 0.0)), (8.6, (0.9, -0.3)), (10.0, (0.0, 0.0))]:
            look = mixp(look, to, win(t, at, 0.2))
        lid = max(arc(win(t, at, 0.27)) for at in (1.5, 3.9, 6.9, 7.3, 9.9))
        squash = 0.35 * arc(win(t, 6.2, 0.5))
        k = floor(t * REDRAWS + 0.01)
        svg = header(**dict(seed=20 + k % 60, t=k / REDRAWS, look=look, lid=lid, squash=squash, sway=1.65))
        image = raster(svg, w).convert("RGBA")
        if not colors:
            colors = image.convert("RGB").quantize(64, dither=Image.Dither.NONE)
            # The palette is made of averages, and Pillow only finds roughly the closest one. So everything that's nearly
            # one of the film's own colours becomes exactly that.
            flat = colors.getpalette()
            for own in (PALE, INK, MARKER):
                rgb = [int(own[i:i + 2], 16) for i in (1, 3, 5)]
                for i in range(0, len(flat), 3):
                    if max(abs(a - b) for a, b in zip(flat[i:i + 3], rgb)) <= 6:
                        flat[i:i + 3] = rgb
            colors.putpalette(flat)
        frame = image.convert("RGB").quantize(palette=colors, dither=Image.Dither.NONE)
        frame.paste(255, mask=image.getchannel("A").point(lambda a: 255 * (a < 128)))
        frames.append(frame)
        times.append(10 * (round((f + 1) * 100 / fps) - round(f * 100 / fps)))
    frames[0].save(OUT / "header.gif", save_all=True, append_images=frames[1:], duration=times, loop=0, transparency=255, disposal=1)


MAKE = {"header": header, "social-preview": social, "how-it-works": how, "how-it-works-phone": how_phone, "matching": matching, "names": names, "moving": moving}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or MAKE:
        svg = MAKE[name]()
        if name == "social-preview":
            raster(svg, 1280).convert("RGB").save(HERE / f"{name}.png", optimize=True)
        elif svg:
            (OUT / f"{name}.svg").write_text(svg)
