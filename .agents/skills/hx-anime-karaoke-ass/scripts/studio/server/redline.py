# -*- coding: utf-8 -*-
"""红线 panel: the K5 colour blacklist, this song's hits on it, and the user's decision per hit (kfx/kfx_redline.json)"""
import json, os, re, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "kfx"))
import kfx_check as K  # noqa: E402  BANNED / k5_hits / the decisions file are the gate's own

TAG = re.compile(r"\{[^}]*\}")
WHO = re.compile(r'用户 (\d{4}-\d{2}-\d{2})(?: (\d{1,2}:\d{2}))?\s*"([^"]*)"')
LOCK = threading.Lock()


def banned():
    out = []
    for rgb, why in K.BANNED:
        name, _, said = why.partition(": 用户")
        m = WHO.search(why)
        out.append(dict(hex=K.rgb_hex(rgb), rgb=list(rgb), name=name.strip(), why=why,
                        date=m.group(1) if m else None, time=m.group(2) if m else None, quote=m.group(3) if m else None))
    return out


def _ts(x):
    h, m, s = x.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def scan(path):
    """K5 hits of one ASS with the event's start and lyric text; heavy, cache by the file's mtime"""
    evs, rows, title = [], [], ""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for raw in f:
            if raw.startswith("Title:") and not title:
                title = raw[6:].strip()
            if raw.startswith("Dialogue:"):
                p = raw.rstrip("\n").split(",", 9)
                evs.append((p[4], p[9]))
                rows.append(p)
    hits = []
    for h in K.k5_hits(evs):
        p = rows[h["event"]]
        hits.append(dict(h, t0=_ts(p[1]), t1=_ts(p[2]), text=TAG.sub("", p[9]).replace("\\N", " ")))
    return dict(title=title, hits=hits)


def lyric_text(P):
    try:
        return {str(x.get("name", "")).removeprefix("ly:"): x.get("text") or "" for x in P.lyrics_cached()}
    except Exception:  # noqa: BLE001  a project whose lyrics panel cannot be built still gets its hits, with the event text
        return {}


# Agent Notes: 红线面板 (黑名单, 命中, 逐条决定)
# .agents/notes/implemented/feature/2026-12-09-studio-redline-panel.md
def state(P):
    out = P.out()
    if not out or not os.path.exists(out):
        return dict(title="", banned=banned(), hits=[], file=None)
    s = P.cached("redline:" + out, out, scan)
    dec = K.load_redline().get(s["title"], {})
    texts = lyric_text(P)
    hits = [dict(h, lyric=texts.get(h["line"]) or h["text"],
                 decision=dec.get(K.redline_key(h["line"], h["used"]))) for h in s["hits"]]
    return dict(title=s["title"], banned=banned(), hits=hits, file=P.rel(K.REDLINE))


def check(s, b):
    """validate one decision against a scan() of the song's ASS; returns (title, key, record) ready for save()"""
    if not isinstance(b, dict):
        raise ValueError("需要 {hex_used, line, banned_hex, decision, note}")
    if b.get("decision") not in K.DECISIONS:
        raise ValueError("decision 只能是 %s" % "/".join(K.DECISIONS))
    used, line, ban = str(b.get("hex_used", "")).upper(), str(b.get("line", "")), str(b.get("banned_hex", "")).upper()
    if not any(h["used"] == used and h["line"] == line and h["banned"] == ban for h in s["hits"]):
        raise ValueError("这首没有这条红线命中: %s %s ~ %s" % (line, used, ban))
    if not s["title"]:
        raise ValueError("ASS 没有 [Script Info] Title, 门禁认不出是哪首")
    rec = dict(banned=ban, decision=b["decision"], note=str(b.get("note") or ""), at=time.strftime("%Y-%m-%d %H:%M"))
    return s["title"], K.redline_key(line, used), rec


def save(items):
    """upsert [(title, key, record)] in one locked, atomic rewrite of the decisions file (首页批量也走这里)"""
    with LOCK:
        d = K.load_redline()
        for title, key, rec in items:
            d.setdefault(title, {})[key] = rec
        tmp = K.REDLINE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
        os.replace(tmp, K.REDLINE)


def decide(P, b):
    """upsert one decision; the hit must be one the song's ASS really has"""
    item = check(P.cached("redline:" + P.out(), P.out(), scan), b)
    save([item])
    return item[2]
