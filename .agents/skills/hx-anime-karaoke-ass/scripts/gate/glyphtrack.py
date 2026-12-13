"""Split a line's drawing events into lyric glyph slots, ruby, and everything else (motifs)

Builds that tag events by Name (fx:g:<line>:<char>, fx:r:<line>:<char>, fx:m:<line>, cn:<line>) are read by tag.
Untagged builds are classified by geometry: the glyph row is the busiest band of glyph-sized outlines."""

import bisect
import re
from collections import Counter
from statistics import median

from assscan import visible

STEP = 0.1
TAGGED = re.compile(r"^(?:fx:)?(g|r|m|cn):(\d+)(?::(\d+))?")


class Index:
    """Events alive at a time, without scanning the whole file each sample"""

    def __init__(self, evs):
        self.evs = sorted((e for e in evs if visible(e)), key=lambda e: e.s)
        self.starts = [e.s for e in self.evs]
        self.long = [e for e in self.evs if e.e - e.s > 2.0]

    def at(self, t):
        lo = bisect.bisect_left(self.starts, t - 2.0)
        hi = bisect.bisect_right(self.starts, t)
        out = [e for e in self.evs[lo:hi] if e.e > t and e.e - e.s <= 2.0]
        out += [e for e in self.long if e.s <= t < e.e]
        return out

    def between(self, a, b):
        lo = bisect.bisect_left(self.starts, a - 2.0)
        hi = bisect.bisect_right(self.starts, b)
        out = [e for e in self.evs[lo:hi] if e.e > a and e.e - e.s <= 2.0]
        out += [e for e in self.long if e.s < b and e.e > a]
        return out


def samples(a, b):
    n = int((b - a) / STEP)
    return [round(a + k * STEP, 3) + 0.005 for k in range(n + 1)]


def glyphish(e, g):
    """Glyph outlines and glyph parts; a long-vowel bar is the one simple shape allowed"""
    if not e.draw or e.img or e.h > 1.5 * g or e.w > 1.7 * g:
        return False
    if e.npts >= 10 and e.h >= 0.3 * g and max(e.w, e.h) >= 0.4 * g:
        return True
    return e.npts >= 4 and e.w >= 0.5 * g and e.h <= 0.2 * g


def find_row(evs, cn_style):
    """Glyph size and row centre y for one line, from event durations"""
    hs = Counter()
    for e in evs:
        if (
            e.draw
            and not e.img
            and e.npts >= 20
            and e.style != cn_style
            and 36 <= e.h <= 140
        ):
            hs[round(e.h / 4) * 4] += e.e - e.s
    if not hs:
        return None
    big = [h for h, w in hs.items() if w >= 0.15 * max(hs.values())]
    g = max(big)
    ys = Counter()
    for e in evs:
        if glyphish(e, g) and e.style != cn_style:
            ys[round(e.cy / 8) * 8] += e.e - e.s
    if not ys:
        return None
    y = ys.most_common(1)[0][0]
    near = [e.h for e in evs if glyphish(e, g) and abs(e.cy - y) <= 0.5 * g]
    return (median(near) if near else g), y


def group(evs, tol):
    """Merge stacked layers of one drawn object into one pose"""
    objs = []
    for e in sorted(evs, key=lambda e: e.cx):
        for o in objs:
            if abs(o["cx"] - e.cx) <= tol and abs(o["cy"] - e.cy) <= tol:
                o["evs"].append(e)
                break
        else:
            objs.append({"cx": e.cx, "cy": e.cy, "evs": [e]})
    for o in objs:
        es = o["evs"]
        o["x0"] = min(e.x0 for e in es)
        o["x1"] = max(e.x1 for e in es)
        o["y0"] = min(e.y0 for e in es)
        o["y1"] = max(e.y1 for e in es)
        o["cx"] = (o["x0"] + o["x1"]) / 2
        o["cy"] = (o["y0"] + o["y1"]) / 2
        o["frz"] = max((e.frz for e in es), key=abs)
        o["sx"] = max((e.sx for e in es), key=lambda v: abs(v - 100))
        o["sy"] = max((e.sy for e in es), key=lambda v: abs(v - 100))
        o["anim"] = any(e.animated for e in es)
        o["keys"] = frozenset(e.key for e in es)
    return objs


class LineView:
    """One lyric line: its glyph slots per sample and the other events around it"""

    def __init__(self, line, span, idx, cn_style="CN"):
        self.line = line
        self.a, self.b = span
        self.idx = idx
        self.cn_style = cn_style
        self.glyphs = line.glyphs()
        evs = [e for e in idx.between(self.a, self.b) if e.style != cn_style]
        row = find_row(evs, cn_style)
        self.ok = row is not None
        if not self.ok:
            return
        self.g, self.y = row
        self.frames = {}
        for t in samples(self.a, self.b):
            self.frames[t] = self._split(idx.at(t))
        self._slots()

    def _split(self, alive):
        g, y = self.g, self.y
        row, ruby, other = [], [], []
        for e in alive:
            if e.style == self.cn_style:
                continue
            m = TAGGED.match(e.name)
            if m:
                kind = m.group(1)
                mine = int(m.group(2)) == self.line.idx
                if kind == "g" and mine:
                    row.append(e)
                elif kind == "r" and mine:
                    ruby.append(e)
                elif kind != "cn":
                    other.append(e)
                continue
            if glyphish(e, g) and abs(e.cy - y) <= 0.55 * g:
                row.append(e)
            elif (
                e.draw
                and not e.img
                and e.npts >= 8
                and 0.2 * g <= e.h <= 0.62 * g
                and e.w <= 0.62 * g
                and y - 1.45 * g <= e.cy <= y - 0.45 * g
            ):
                ruby.append(e)
            else:
                other.append(e)
        return {"row": group(row, 0.32 * g), "ruby": ruby, "other": other}

    def _fuse(self, objs, n):
        """Join glyph parts drawn as separate outlines until the row has one object per character"""
        objs = sorted(objs, key=lambda o: o["cx"])
        while len(objs) > n:
            k = min(
                range(len(objs) - 1), key=lambda i: objs[i + 1]["x1"] - objs[i]["x0"]
            )
            a, b = objs[k], objs[k + 1]
            if max(a["x1"], b["x1"]) - min(a["x0"], b["x0"]) > 1.15 * self.g:
                break
            objs[k : k + 2] = group(a["evs"] + b["evs"], 1e9)
        return objs

    def _by_tag(self, fr, n):
        slot = [None] * n
        for k in range(n):
            es = [
                e
                for o in fr["row"]
                for e in o["evs"]
                if TAGGED.match(e.name).group(3) == str(k)
            ]
            slot[k] = group(es, 1e9)[0] if es else None
        fr["slot"], fr["spare"] = slot, []

    def _slots(self):
        n = len(self.glyphs)
        if any(
            TAGGED.match(e.name)
            for fr in self.frames.values()
            for o in fr["row"]
            for e in o["evs"]
        ):
            for fr in self.frames.values():
                self._by_tag(fr, n)
            self.mapped = True
            xs = [
                [fr["slot"][k]["cx"] for fr in self.frames.values() if fr["slot"][k]]
                for k in range(n)
            ]
            self.slot_x = [median(v) if v else None for v in xs]
            gaps = [
                b - a
                for a, b in zip(self.slot_x, self.slot_x[1:])
                if a is not None and b is not None
            ]
            self.pitch = median(gaps) if gaps else self.g
            return
        for fr in self.frames.values():
            fr["row"] = self._fuse(fr["row"], n)
        xs = [[] for _ in range(n)]
        for fr in self.frames.values():
            objs = fr["row"]
            if len(objs) == n:
                for k, o in enumerate(objs):
                    xs[k].append(o["cx"])
        self.mapped = all(xs)
        self.slot_x = [median(v) if v else None for v in xs]
        if not self.mapped:
            return
        pitch = median(
            [b - a for a, b in zip(self.slot_x, self.slot_x[1:])] or [self.g]
        )
        self.pitch = pitch
        for t, fr in self.frames.items():
            slot = [None] * n
            spare = []
            for o in fr["row"]:
                k = min(range(n), key=lambda i: abs(self.slot_x[i] - o["cx"]))
                if abs(self.slot_x[k] - o["cx"]) <= 0.6 * pitch and slot[k] is None:
                    slot[k] = o
                else:
                    spare.append(o)
            fr["slot"] = slot
            fr["spare"] = spare
