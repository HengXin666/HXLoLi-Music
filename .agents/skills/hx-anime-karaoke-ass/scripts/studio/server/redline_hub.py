# -*- coding: utf-8 -*-
"""首页红线总表: 全部歌 (dev/<番>/<歌>) 的 K5 颜色黑名单命中一表审, 批量豁免 / 改色.

用户 2026-12-09 23:25: "你专门在主页就列一个 table 项 ... 让我去审, 难道我还要一个一个点吗? 我有 1 亿条歌".
每首歌看台子显示的那份成品 (hub.pick_ass); 扫描结果按文件 (mtime, size) 缓存, 没改过的歌只 stat 一次.
命中与校验, 决定文件的原子写入全部复用 redline.py (门禁 kfx_check K5 读同一份 kfx_redline.json).
"""
import os, threading

import hub as HUB
import redline as RL
import redline_shot as RLS

K = RL.K
_CACHE = {}          # 成品绝对路径 -> ((mtime_ns, size), scan 结果)
_LOCK = threading.Lock()


def _scan(path):
    st = os.stat(path)
    sig = (st.st_mtime_ns, st.st_size)
    with _LOCK:
        hit = _CACHE.get(path)
    if hit and hit[0] == sig:
        return hit[1]
    v = RL.scan(path)
    with _LOCK:
        _CACHE[path] = (sig, v)
    return v


def _songs(reg):
    """[(番, 歌, 成品路径, 成品文件名)]: 首页列的全部工程里有成品的"""
    out = []
    for a, s, d in reg.scan():
        ass = HUB.pick_ass(d)
        f = os.path.join(d, ass)
        if os.path.isfile(f):
            out.append((a, s, f, ass))
    return out


def _lyrics(reg, a, s):
    try:
        P = reg.get(a, s)
    except Exception:  # noqa: BLE001  拿不到工程时退回 ASS 事件里的字
        return {}
    return RL.lyric_text(P) if P else {}


# Agent Notes: 首页红线总表 (全部歌一表审, 批量豁免 / 改色)
# .agents/notes/implemented/feature/2026-12-09-studio-hub-redline.md
def state(reg):
    banned = RL.banned()
    by_hex = {b["hex"]: b for b in banned}
    dec_all = K.load_redline()
    songs, hits, titles = [], [], {}
    for a, s, f, ass in _songs(reg):
        sc = _scan(f)
        url = HUB.url_of(a, s) + "/"
        songs.append(dict(anime=a, song=s, url=url, ass=ass, title=sc["title"], hits=len(sc["hits"])))
        titles.setdefault(sc["title"], []).append("%s/%s" % (a, s))
        if not sc["hits"]:
            continue
        texts = _lyrics(reg, a, s)
        dec = dec_all.get(sc["title"], {})
        ver = os.stat(f).st_mtime_ns   # 截帧 URL 带上成品的 mtime: 成品一改浏览器就换新图
        for h in sc["hits"]:
            b = by_hex.get(h["banned"], {})
            hits.append(dict(
                anime=a, song=s, url=url, title=sc["title"], line=h["line"], name=h["name"], t0=h["t0"], t1=h["t1"],
                used=h["used"], banned=h["banned"], dist=h["dist"], lyric=texts.get(h["line"]) or h["text"],
                banned_name=b.get("name"), quote=b.get("quote"), date=b.get("date"), time=b.get("time"),
                decision=dec.get(K.redline_key(h["line"], h["used"])),
                shot_t=RLS.shot_t(reg, a, s, f, h), shot_v=ver))
    # 两首歌同一个 Title 时决定会串 (键是 Title), 首页标出来
    dup = sorted(t for t, v in titles.items() if t and len(v) > 1)
    for h in hits:
        h["shared_title"] = h["title"] in dup
    return dict(banned=banned, songs=songs, hits=hits, undecided=sum(1 for h in hits if not h["decision"]),
                dup_titles={t: titles[t] for t in dup}, file=os.path.relpath(K.REDLINE, reg.root))


def decide_many(reg, b):
    """{items: [{a, s, line, hex_used, banned_hex}], decision, note}: 全部校验通过才一次写入, 有一条不对就一条都不写"""
    if not isinstance(b, dict) or not isinstance(b.get("items"), list) or not b["items"]:
        raise ValueError("需要 {items: [{a, s, line, hex_used, banned_hex}], decision, note}")
    paths = {(a, s): f for a, s, f, _ in _songs(reg)}
    todo = []
    for it in b["items"]:
        if not isinstance(it, dict):
            raise ValueError("items 每项要是对象")
        f = paths.get((str(it.get("a", "")), str(it.get("s", ""))))
        if not f:
            raise ValueError("没有这个工程: %s/%s" % (it.get("a"), it.get("s")))
        todo.append(RL.check(_scan(f), dict(it, decision=b.get("decision"), note=b.get("note"))))
    RL.save(todo)
    return len(todo)
