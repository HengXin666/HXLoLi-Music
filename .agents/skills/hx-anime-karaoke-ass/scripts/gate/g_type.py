"""Gate: lyric type sizes follow the typography spec, stay constant across the song, and every line fits the safe width

Sizes scale with PlayResY; at 1080: JP 68-76 px, ruby 0.45-0.5 JP and >= 30, CN 0.7-0.75 JP and >= 46, any text >= 28.
Drawn glyphs carry no font size, so the em is read from ink height: kanji ink ~0.91 em, kana ink ~0.83 em."""

import re
from statistics import median

KANJI_INK = 0.91
KANA_INK = 0.83
JP = (68, 76)
RUBY_R = (0.45, 0.5)
RUBY_MIN = 30
CN_R = (0.7, 0.75)
CN_MIN = 46
TEXT_MIN = 28
SAFE_W = 0.9
BASE_SPREAD = 0.06
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def script_info(path):
    res, styles = {"PlayResX": 1920, "PlayResY": 1080}, {}
    fmt = None
    for ln in open(path, encoding="utf-8-sig", errors="replace"):
        if ln.startswith("[Events]"):
            break
        k = ln.split(":", 1)
        if k[0] in res:
            res[k[0]] = int(float(k[1].strip()))
        if ln.startswith("Format:") and "Fontsize" in ln:
            fmt = [x.strip() for x in ln.split(":", 1)[1].split(",")]
        if ln.startswith("Style:") and fmt:
            v = [x.strip() for x in ln.split(":", 1)[1].split(",")]
            d = dict(zip(fmt, v))
            styles[d["Name"]] = {
                "fs": float(d["Fontsize"]),
                "sx": float(d.get("ScaleX", 100)),
                "sy": float(d.get("ScaleY", 100)),
            }
    return res, styles


def text_size(e, styles):
    st = styles.get(e.style, {"fs": 48, "sx": 100, "sy": 100})
    fs = float((NUM.findall(e.tags.get("fs", "")) or [st["fs"]])[0])
    sy = e.sy if "fscy" in e.tags else st["sy"]
    sx = e.sx if "fscx" in e.tags else st["sx"]
    return fs * sy / 100, fs * sx / 100


def check(path, evs, views, cn_style="CN"):
    res, styles = script_info(path)
    k = res["PlayResY"] / 1080
    W = res["PlayResX"]
    probs, rows = [], []
    bases = []
    for v in views:
        if not v.ok or not v.mapped:
            continue
        kan = [i for i, c in enumerate(v.glyphs) if c.kanji]
        hs, rh, widths = [], [], []
        for fr in v.frames.values():
            objs = [fr["slot"][i] for i in kan if fr["slot"][i]]
            hs += [o["y1"] - o["y0"] for o in objs]
            if all(fr["slot"]):
                widths.append(fr["slot"][-1]["x1"] - fr["slot"][0]["x0"])
            dedup = {(round(e.cx), round(e.cy)): e.h for e in fr["ruby"]}
            rh += list(dedup.values())
        if not hs:
            continue
        jp = median(hs) / KANJI_INK / k
        ruby = median(rh) / KANA_INK / k if rh else None
        wid = median(widths) if widths else 0
        bases.append(jp)
        bad = []
        if not JP[0] <= jp <= JP[1]:
            bad.append(f"JP {jp:.0f}px")
        if ruby is not None and (
            ruby < RUBY_MIN or not RUBY_R[0] - 0.02 <= ruby / jp <= RUBY_R[1] + 0.02
        ):
            bad.append(f"ruby {ruby:.0f}px ({ruby / jp:.2f} JP)")
        if wid > SAFE_W * W:
            bad.append(f"JP line {wid:.0f}px wider than {SAFE_W:.0%} of {W}")
        rows.append(
            {
                "line": v.line.idx,
                "jp_px": round(jp),
                "ruby_px": round(ruby) if ruby else None,
                "width_px": round(wid),
                "problems": "; ".join(bad),
                "pass": not bad,
            }
        )
    if len(bases) >= 5:
        bs = sorted(bases)
        lo, hi = bs[len(bs) // 10], bs[-1 - len(bs) // 10]
        if (hi - lo) / median(bs) > BASE_SPREAD:
            probs.append(
                f"JP base size varies {lo:.0f}-{hi:.0f}px across lines (p10-p90)"
            )
    jp0 = median(bases) if bases else 72
    for e in evs:
        if e.draw:
            continue
        txt = re.sub(r"\{[^}]*\}", "", e.text).replace("\\N", "").strip()
        if not txt:
            continue
        h, w = text_size(e, styles)
        h /= k
        if e.style == cn_style:
            if h < CN_MIN or not CN_R[0] - 0.02 <= h / jp0 <= CN_R[1] + 0.02:
                probs.append(
                    f"CN {h:.0f}px ({h / jp0:.2f} JP) at {e.s:.1f}s, spec {CN_MIN}+ and {CN_R[0]}-{CN_R[1]} JP"
                )
            if len(txt) * w > SAFE_W * W:
                probs.append(
                    f"CN line at {e.s:.1f}s is {len(txt) * w:.0f}px, wider than {SAFE_W:.0%} of {W}"
                )
        elif h < TEXT_MIN:
            probs.append(
                f"text event {e.i} at {e.s:.1f}s is {h:.0f}px, under {TEXT_MIN}"
            )
    uniq = list(dict.fromkeys(probs))
    nbad = sum(not r["pass"] for r in rows)
    status = "FAIL" if uniq or nbad or not rows else "PASS"
    cn_note = next((p for p in uniq if p.startswith("CN ")), "")
    summ = f"{len(rows) - nbad}/{len(rows)} lines in JP/ruby/width spec; JP base {jp0:.0f}px"
    if uniq:
        summ += f"; {len(uniq)} song-level problems, first: {uniq[0]}" + (
            f" | {cn_note}" if cn_note and cn_note != uniq[0] else ""
        )
    return {
        "gate": "typography",
        "status": status,
        "summary": summ,
        "rows": rows + [{"problem": p, "pass": False} for p in uniq[:20]],
    }
