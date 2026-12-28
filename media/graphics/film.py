"""The film's own drawing code (../film/ink.blood, creature.blood, code.blood and parts of main.blood), line by line
in Python, but writing SVG. Units are the film's: a page is 960 wide."""
import math
from math import sin, cos, pi, floor
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path

HERE = Path(__file__).parent
PALE, LEAF, MOSS, INK = "#d8f2c4", "#8ccf68", "#26683a", "#113420"
VERB, QUOTE, RED, WHITE = "#22682c", "#08647a", "#d6281e", "#f4fceb"
REDRAWS = 7.5

clamp01 = lambda v: min(max(v, 0.0), 1.0)
mix = lambda a, b, u: a + (b - a) * u
mixp = lambda a, b, u: (mix(a[0], b[0], u), mix(a[1], b[1], u))
dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
win = lambda t, a, d: clamp01((t - a) / d)
eio = lambda u: 4 * u**3 if u < 0.5 else 1 - 4 * (1 - u) ** 3
arc = lambda u: sin(u * pi)
square = lambda v, by: -((-v) ** by) if v < 0 else v**by


def rnd(i, k):
    v = sin(i * 12.9898 + k * 78.233) * 437.5853
    return v - floor(v)


def drawing(t):
    return floor((t + 0.0083) * REDRAWS)


def through(pts, steps):
    """A smooth line through every one of `pts`."""
    out, n = [pts[0]], len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for k in range(1, steps + 1):
            u = k / steps
            a = -0.5 * u**3 + u * u - 0.5 * u
            b = 1.5 * u**3 - 2.5 * u * u + 1
            c = -1.5 * u**3 + 2 * u * u + 0.5 * u
            d = 0.5 * u**3 - 0.5 * u * u
            out.append(tuple(a * p0[j] + b * p1[j] + c * p2[j] + d * p3[j] for j in (0, 1)))
    return out


def soften(pts, steps):
    """The same line as `soft`, as many short straight steps."""
    out, n, frm = [pts[0]], len(pts), pts[0]
    for i in range(1, n - 1):
        to = pts[-1] if i == n - 2 else mixp(pts[i], pts[i + 1], 0.5)
        for k in range(1, steps + 1):
            u = k / steps
            out.append(mixp(mixp(frm, pts[i], u), mixp(pts[i], to, u), u))
        frm = to
    return out


class Pen:
    """Strokes with round ends. The hand that holds it isn't steady: `drawing` picks which way it's off."""

    def __init__(self, drawing=5, amp=1.5):
        self.drawing, self.amp, self.out, self.open = drawing % 97, amp, [], None

    def wob(self, q):
        f, (x, y) = self.drawing, q
        a = sin(x * 0.031 + y * 0.017 + 6.28 * rnd(f, 21)) + 0.8 * sin(y * 0.083 - x * 0.052 + 6.28 * rnd(f, 22))
        b = sin(y * 0.029 - x * 0.021 + 6.28 * rnd(f, 23)) + 0.8 * sin(x * 0.079 + y * 0.047 + 6.28 * rnd(f, 24))
        return (x + a * 0.6 * self.amp, y + b * 0.6 * self.amp)

    def mark(self, a, b, w, ink, ctrl=None):
        f = lambda q: f"{q[0]:.2f} {q[1]:.2f}"
        seg = f"L{f(b)}" if ctrl is None else f"Q{f(ctrl)} {f(b)}"
        if self.open and self.open[:3] == [w, ink, f(a)]:
            self.open[3] += seg
        else:
            self.close()
            self.open = [w, ink, f(a), f"M{f(a)}{seg}"]
        self.open[2] = f(b)

    def close(self):
        if self.open:
            w, ink, _, d = self.open
            self.out.append(f'<path d="{d}" stroke="{ink}" stroke-width="{w:.2f}"/>')
        self.open = None

    def line(self, a, b, w, ink):
        n = max(int(dist(a, b) / 30), 1)
        frm = self.wob(a)
        for i in range(1, n + 1):
            to = self.wob(mixp(a, b, i / n))
            self.mark(frm, to, w, ink)
            frm = to

    def dot(self, at, r, ink):
        self.close()
        if r > 0.05:
            self.line((at[0] - 0.02, at[1]), (at[0] + 0.02, at[1]), r * 2, ink)
        self.close()

    def soft(self, pts, w, ink):
        self.close()
        frm, n = pts[0], len(pts)
        for i in range(1, n - 1):
            to = pts[-1] if i == n - 2 else mixp(pts[i], pts[i + 1], 0.5)
            self.mark(self.wob(frm), self.wob(to), w, ink, self.wob(pts[i]))
            frm = to
        self.close()

    def trail(self, pts, w, ink):
        self.close()
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, w, ink)
        self.close()

    def svg(self):
        self.close()
        return '<g fill="none" stroke-linecap="round" stroke-linejoin="round">' + "".join(self.out) + "</g>"


class Body:
    """The mop. (x, y) is the middle of its floor and s its size."""

    TALL, CURLS = 104.0, 5

    def __init__(self, x, y, s, squash=0.0, look=(0, 0), lid=0.0, t=0.0, drag=0.0, sway=1.7):
        self.x, self.y, self.s, self.squash, self.look, self.lid, self.t, self.drag = x, y, s, squash, look, lid, t, drag
        self.sway = sway

    def at(self, x, y):
        r = clamp01(1 + y / 62) ** 1.4
        return (self.x + (x * (1 + self.squash * 0.35) - self.drag * r * 0.7) * self.s,
                self.y + (y * (1 - self.squash * 0.3) - abs(self.drag) * 0.10 * r) * self.s)

    def over(self):
        pts = [self.at(-46, -14), self.at(-47, -34)]
        for k in range(13):
            a = pi * (1 - k / 12)
            pts.append(self.at(cos(a) * 45, -58 - sin(a) * 46))
        return through(pts + [self.at(47, -34), self.at(46, -14)], 4)

    def hem(self):
        pts, each = [], 92 / self.CURLS
        for k in range(self.CURLS):
            x, lift = -46 + each * k, sin(self.t * 2.2 + k * 1.7)
            pts += [self.at(x, -14), self.at(x + each * 0.22, -2 - lift), self.at(x + each * 0.66, -1 - lift), self.at(x + each * 0.98, -15)]
            if k < self.CURLS - 1:
                pts += [self.at(x + each * 0.86, -31), self.at(x + each * 0.74, -24)]
        return through(pts, 5)

    def strands(self):
        for u in (-0.74, -0.27, 0.27, 0.74):
            sway = sin(self.t * self.sway + u * 5)
            yield through([self.at(u * 9, -99), self.at(u * 29, -90), self.at(u * 39, -70), self.at(u * 42 + sway * 0.6, -48), self.at(u * 43 + sway, -36 - 5 * abs(u))], 4)

    def draw(self, p):
        s = self.s
        # The stick
        c = self.at(0, -self.TALL)
        tilt = self.drag * 0.012 + 0.05 * sin(self.t * 1.1)
        foot, top = (c[0], c[1] - s), (c[0] + sin(tilt) * 46 * s, c[1] - cos(tilt) * 46 * s)
        p.close(); p.line(foot, top, 15 * s, INK)
        p.close(); p.line(foot, top, 6 * s, LEAF)
        # The colour, never quite in register with the lines
        for i in range(self.CURLS + 1):
            x = -37 + 74 * i / self.CURLS
            hi = -49 - 46 * (1 - (x / 45) ** 2) ** 0.5
            p.soft([self.at(x + 1, hi), self.at(x * 1.03 + 1, -42), self.at(x * 1.03 + 0.5, -11)], 19 * s, MOSS)
        for q in self.strands():
            p.trail(q, 3.4 * s, INK)
        p.trail(self.over(), 6 * s, INK)
        p.trail(self.hem(), 6 * s, INK)
        # The eyes
        cx, cy = self.at(self.look[0] * 6 - self.drag * 0.05, -64)
        r = 15 * s
        h = 2 * r * max(1 - self.lid, 0.10)
        for side in (-18, 18):
            x, half = cx + side * s, r - h * 0.5
            p.close(); p.line((x - half - 0.02, cy), (x + half + 0.02, cy), h, WHITE); p.close()
            pupil = min(7.4 * s, h * 0.5 - s)
            if pupil > 0.3:
                p.dot((x + self.look[0] * 5.6 * s, cy + self.look[1] * 5.6 * s * (1 - self.lid)), pupil, INK)


NAME = through([
    (232, 166), (236, 210), (236, 272), (238, 226), (254, 180), (282, 164), (304, 184), (308, 226), (308, 272),
    (311, 226), (326, 180), (354, 164), (377, 184), (381, 226), (386, 262), (408, 274), (434, 252),
    (448, 206), (484, 168), (526, 176), (546, 218), (530, 260), (490, 274), (454, 252), (450, 208), (482, 170),
    (530, 170), (572, 178), (590, 200), (592, 270), (592, 352), (593, 270), (600, 194),
    (640, 164), (682, 188), (690, 232), (656, 270), (604, 262)], 24)


def circle(x, y, rx, ry, seed):
    """A circle drawn by hand, a bit more than once around."""
    out = []
    for k in range(13):
        q = k / 12
        a = 3.6 + q * 7.1
        grow = 1 + 0.10 * q + 0.07 * (rnd(k, seed) - 0.5)
        out.append((x + cos(a) * rx * grow, y + sin(a) * ry * grow))
    return soften(out, 5)


def loop(x, y, rx, ry, seed, start=2.95):
    """The end of a strand: around some letters, squarer than an ellipse so that it keeps to their outside."""
    out = []
    for k in range(25):
        a = start + k / 24 * 6.55
        grow = 1 + 0.045 * (rnd(k // 3, seed) - 0.5)
        out.append((x + square(cos(a), 0.55) * rx * grow, y + square(sin(a), 0.8) * ry * grow))
    return out


def worm(p, x, y, length, w=12.0, t=0.0):
    """Wrong code."""
    pull = 1 - 0.07 * (0.5 + 0.5 * sin(t * 6))
    p.soft([(x + length * k / 12 * pull, y + w * 0.62 * (0.35 + 0.65 * sin(k / 12 * 3.14)) * sin(k / 12 * 11 - t * 7.5)) for k in range(13)], w, RED)


class Face:
    """A font, as outlines."""

    def __init__(self, file):
        self.tt = TTFont(HERE.parent / "fonts" / file)
        self.glyphs, self.order, self.em = self.tt.getGlyphSet(), self.tt.getGlyphOrder(), self.tt["head"].unitsPerEm
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE.parent / "fonts" / file))))

    def shape(self, text):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.font, buf, {"liga": False})
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text, size):
        return sum(q.x_advance for _, q in self.shape(text)) * size / self.em if text else 0.0

    def text(self, text, x, y, size, ink=INK, anchor=0.0):
        """`y` is the baseline. `anchor` 0.5 centers it on `x`."""
        k, x = size / self.em, x - self.width(text, size) * anchor
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for info, q in self.shape(text):
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + q.x_offset * k, y - q.y_offset * k)))
            x += q.x_advance * k
        return f'<path fill="{ink}" d="{pen.getCommands()}"/>'


WORDS, CODE = Face("young-serif-400.ttf"), Face("ibm-plex-mono-500.ttf")
VERBS = {"is", "contains", "call", "calls", "has", "argument", "lambda", "encloses", "suspend", "fun"}


def colored(text, x, y, size, wrong=()):
    """Code in the film's colours. `wrong` are the (from, to) letters that are red."""
    cw, out, at = CODE.width("m", size), [], 0
    while at < len(text):
        if text[at] == " ":
            at += 1
            continue
        end, ink = at + 1, INK
        if text[at] == '"':
            end, ink = text.index('"', at + 1) + 1, QUOTE
        else:
            while end < len(text) and text[end] not in ' ()",':
                end += 1
            if text[at:end] in VERBS:
                ink = VERB
        if any(a <= at < b for a, b in wrong):
            ink = RED
        out.append(CODE.text(text[at:end], x + at * cw, y, size, ink))
        at = end
    return "".join(out)
