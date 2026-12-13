"""Lyric lines with per-character ruby and sung times, from lyrics.txt and timing.json"""

import json
import re
from collections import defaultdict
from dataclasses import dataclass, field

RUBY = re.compile(r"\[([^|\]]+)\|([^\]]*)\]")
KANJI = re.compile(r"[\u3400-\u9fff\uf900-\ufaff々〆ヶ]")


@dataclass
class Char:
    ch: str
    reading: str
    kanji: bool
    s: float = 0.0
    e: float = 0.0
    merged: bool = False


@dataclass
class Line:
    idx: int
    jp: str
    cn: str
    chars: list = field(default_factory=list)

    @property
    def s(self):
        return min(c.s for c in self.chars) if self.chars else 0.0

    @property
    def e(self):
        return max(c.e for c in self.chars) if self.chars else 0.0

    def glyphs(self):
        return [c for c in self.chars if not c.ch.isspace()]


def units(jp):
    """Split one annotated lyric into ruby units: (text, reading parts, merged)"""
    out, i = [], 0
    for m in RUBY.finditer(jp):
        for ch in jp[i : m.start()]:
            out.append((ch, [""], False))
        base, rd = m.group(1), m.group(2)
        whole = rd.startswith("=")
        parts = rd.lstrip("=").split(".")
        merged = len(base) > 1 and (whole or len(parts) != len(base))
        out.append((base, parts, merged))
        i = m.end()
    for ch in jp[i:]:
        out.append((ch, [""], False))
    return out


def read_lyrics(path):
    lines = []
    for raw in open(path, encoding="utf-8"):
        raw = raw.strip()
        if not raw or raw.startswith("#") or "|" not in raw:
            continue
        cols = [c.strip() for c in raw.split(" | ")]
        if len(cols) < 2:
            continue
        jp = cols[1]
        cn = cols[2] if len(cols) > 2 else ""
        if jp.startswith("(") and jp.endswith(")"):
            continue
        lines.append(Line(len(lines), jp, cn))
    return lines


def load(lyrics_path, timing_path):
    lines = read_lyrics(lyrics_path)
    mor = defaultdict(lambda: defaultdict(list))
    for m in json.load(open(timing_path, encoding="utf-8")):
        mor[m["line"]][m["unit"]].append(m)
    for ln in lines:
        tu = mor.get(ln.idx, {})
        ui = 0
        for base, parts, merged in units(ln.jp):
            if base.isspace():
                ln.chars.append(Char(base, "", False))
                continue
            ms = sorted(tu.get(ui, []), key=lambda m: m["s"])
            ui += 1
            s = ms[0]["s"] if ms else 0.0
            e = ms[-1]["e"] if ms else 0.0
            if len(base) == 1:
                ln.chars.append(
                    Char(base, parts[0], bool(KANJI.match(base)), s, e, merged)
                )
                continue
            n = len(base)
            sizes = [len(p) for p in parts] if len(parts) == n else [1] * n
            tot = max(1, sum(sizes))
            acc = 0
            for k, ch in enumerate(base):
                if len(ms) == tot and ms:
                    seg = ms[acc : acc + sizes[k]] or ms[-1:]
                    a, b = seg[0]["s"], seg[-1]["e"]
                    acc += sizes[k]
                else:
                    a = s + (e - s) * acc / tot
                    acc += sizes[k]
                    b = s + (e - s) * acc / tot
                rd = parts[k] if len(parts) == n else ("".join(parts) if k == 0 else "")
                ln.chars.append(Char(ch, rd, bool(KANJI.match(ch)), a, b, merged))
    return lines
