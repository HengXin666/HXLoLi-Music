"""Read a kfx ASS into flat events with screen bounding boxes; shared by the motion and density gates"""

import re
from dataclasses import dataclass, field

TAG = re.compile(
    r"\\(pos|move|frz|fr|fscx|fscy|fs|clip|iclip|1a|3a|alpha|blur|be|bord|p|1img|t|fad|fade)(?=[\(\d&\-])\(?([^\\)}]*)\)?"
)
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def ts(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def _alpha(v):
    m = re.search(r"&?H?([0-9A-Fa-f]{1,2})&?", v)
    return int(m.group(1), 16) if m else 0


@dataclass
class Ev:
    i: int
    layer: int
    s: float
    e: float
    style: str
    name: str
    text: str
    draw: bool = False
    x0: float = 0
    y0: float = 0
    x1: float = 0
    y1: float = 0
    pos: tuple = (0.0, 0.0)
    frz: float = 0.0
    sx: float = 100.0
    sy: float = 100.0
    fa: int = 0
    animated: bool = False
    img: bool = False
    npts: int = 0
    key: str = ""
    clip: str = ""
    tags: dict = field(default_factory=dict)

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2

    @property
    def cy(self):
        return (self.y0 + self.y1) / 2

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def h(self):
        return self.y1 - self.y0

    def pose(self):
        return (self.cx, self.cy, self.w, self.h, self.frz, self.sx, self.sy)


def parse(path):
    out = []
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for ln in f:
            if not ln.startswith("Dialogue:"):
                continue
            parts = ln.rstrip("\n").split(",", 9)
            if len(parts) < 10:
                continue
            ev = Ev(
                len(out),
                int(parts[0].split(":")[1]),
                ts(parts[1]),
                ts(parts[2]),
                parts[3],
                parts[4],
                parts[9],
            )
            _fill(ev)
            out.append(ev)
    return out


def _fill(ev):
    txt = ev.text
    head, body = "", txt
    m = re.match(r"((?:\{[^}]*\})*)(.*)", txt, re.S)
    if m:
        head, body = m.group(1), m.group(2)
    tags = {}
    for k, v in TAG.findall(head):
        if k != "t":
            tags.setdefault(k, v)
    ev.tags = tags
    if "move" in tags:
        ev.animated = True
    for blk in re.findall(r"\\t\(([^)]*)\)", head):
        if re.search(r"\\(fsc|frz|frx|fry|fr|fax|fay|org)", blk):
            ev.animated = True
    pos = tags.get("pos") or tags.get("move")
    px = py = 0.0
    if pos:
        n = [float(x) for x in NUM.findall(pos)]
        if len(n) >= 2:
            px, py = n[0], n[1]
    ev.pos = (px, py)
    ev.frz = float((NUM.findall(tags.get("frz", tags.get("fr", "0"))) or ["0"])[0])
    ev.sx = float((NUM.findall(tags.get("fscx", "100")) or ["100"])[0])
    ev.sy = float((NUM.findall(tags.get("fscy", "100")) or ["100"])[0])
    ev.fa = max(
        _alpha(tags["1a"]) if "1a" in tags else 0,
        _alpha(tags["alpha"]) if "alpha" in tags else 0,
    )
    ev.img = "1img" in tags
    ev.clip = tags.get("clip", "") or tags.get("iclip", "")
    p = int((NUM.findall(tags.get("p", "0")) or ["0"])[0])
    if p > 0 and body.strip():
        ev.draw = True
        nums = [float(x) for x in NUM.findall(body)]
        sc = 1.0 / (2 ** (p - 1))
        xs, ys = nums[0::2], nums[1::2]
        if xs and ys:
            ev.npts = len(ys)
            ev.x0 = px + min(xs) * sc * ev.sx / 100
            ev.x1 = px + max(xs) * sc * ev.sx / 100
            ev.y0 = py + min(ys) * sc * ev.sy / 100
            ev.y1 = py + max(ys) * sc * ev.sy / 100
        ev.key = body[:48]
    else:
        plain = re.sub(r"\{[^}]*\}", "", txt).replace("\\N", "")
        fs = (
            float((NUM.findall(tags.get("fs", "48")) or ["48"])[0])
            if "fs" in tags
            else 48.0
        )
        wd = len(plain) * fs * ev.sx / 100
        ev.x0, ev.x1 = px - wd / 2, px + wd / 2
        ev.y0, ev.y1 = py - fs / 2, py + fs / 2
        ev.key = plain


def visible(ev):
    if ev.fa >= 0xF8:
        bord = float((NUM.findall(ev.tags.get("bord", "0")) or ["0"])[0])
        a3 = _alpha(ev.tags["3a"]) if "3a" in ev.tags else 0
        if bord <= 0 or a3 >= 0xF8:
            return False
    return True
