# -*- coding: utf-8 -*-
"""首页红线总表的真实截帧: 每条 K5 命中在那一刻的 ASS 真渲染 (定制版 libass, 同播放器) 叠在 MV 帧上, 裁歌词带.

用户 2026-12-09 23:50: "你这不行啊, 你要配上当时的那个样式, 就是你要真实地做 ASS 渲染才行。"
所以表里不再用 CSS 给歌词上色, 而是两张真渲染的图:
  mode=used    成品 ASS 原样;
  mode=banned  这一句 (ly:<行>) 的事件里把命中色 (\\c \\1c..\\4c 与样式色) 换成黑名单色, 其余不动.
渲染走 render/render_octopus.py (HXOCTO_ALPHA=1 出透明字幕层), 底图是台子时间轴的片源 (EDL / base.mp4) 那一帧,
没有片源退回封面, 再没有就深色底. 截图缓存在 ~/.cache/hx-studio/redline/, 键含 ASS 的路径 + mtime + 时刻 + 模式,
成品一改就自动换新图. 渲染在 2 个工人的线程池里跑, 只占发请求的那一个线程, 不挡别的接口.
服务起来时后台线程把待定命中的两种图都预先渲好 (同一首同一模式合成一次渲染, 每次只开一次浏览器).
"""
import hashlib, json, os, re, shutil, statistics, subprocess, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

import redline_hub as RLH

CACHE = os.environ.get("HX_STUDIO_REDLINE_CACHE") or os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "hx-studio", "redline")
VERSION = 1                  # 截图做法变了就加一, 旧缓存自然作废
W, H = 1920, 1080
BAND = 0.45                  # 歌词带: 画面高的 45%
SMALL_W = 960
HXK = shutil.which("hx-karaoke") or os.path.expanduser("~/.local/bin/hx-karaoke")
POOL = ThreadPoolExecutor(max_workers=2, thread_name_prefix="redline-shot")
_LOCK = threading.Lock()
_INFLIGHT = {}               # 缓存键 -> 正在渲染它的那批的 Future
_FAILED = {}                 # 缓存键 -> (时刻, 错误): 60 s 内不重试, 免得坏 ASS 反复开浏览器
_PARSED = {}                 # ASS 路径 -> ((mtime_ns, size), 解析结果)
CTAG = re.compile(r"\\([1-4]?c)&H([0-9A-Fa-f]{1,8})&?")
ATAG = re.compile(r"\\([13]a|alpha)&H([0-9A-Fa-f]{1,2})&?")
POS = re.compile(r"\\(?:pos|move)\(\s*[-\d.]+\s*,\s*([-\d.]+)")
IMG = re.compile(r"\\[1-4]img\(([^)]+)\)")


def _ts(x):
    h, m, s = x.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ass_hex(rgb_hex):
    """#RRGGBB -> BBGGRR (ASS 颜色的字节序)"""
    v = rgb_hex.lstrip("#").upper()
    return v[4:6] + v[2:4] + v[0:2]


def _sig(path):
    st = os.stat(path)
    return st.st_mtime_ns, st.st_size


def parse(path):
    """一次读 ASS: 分辨率, 样式色, 每句 ly: 事件 (起止, 样式, 文本). 按 (mtime, size) 缓存."""
    sig = _sig(path)
    with _LOCK:
        hit = _PARSED.get(path)
    if hit and hit[0] == sig:
        return hit[1]
    res, styles, lines, fmt = [W, H], {}, {}, None
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for raw in f:
            if raw.startswith("PlayResX:"):
                res[0] = int(float(raw.split(":", 1)[1]))
            elif raw.startswith("PlayResY:"):
                res[1] = int(float(raw.split(":", 1)[1]))
            elif raw.startswith("Format:") and fmt is None and "PrimaryColour" in raw:
                fmt = [x.strip() for x in raw[7:].split(",")]
            elif raw.startswith("Style:") and fmt:
                p = [x.strip() for x in raw[6:].split(",")]
                styles[p[0]] = {k: p[fmt.index(k)] for k in ("PrimaryColour", "SecondaryColour", "OutlineColour", "BackColour")
                                if k in fmt and fmt.index(k) < len(p)}
            elif raw.startswith("Dialogue:") and ",ly:" in raw:
                p = raw.rstrip("\n").split(",", 9)
                if len(p) == 10 and p[4].startswith("ly:"):
                    lines.setdefault(p[4], []).append((_ts(p[1]), _ts(p[2]), p[3], p[9]))
    v = dict(res=res, styles=styles, lines=lines)
    with _LOCK:
        _PARSED[path] = (sig, v)
    return v


def _has(text, style_cols, bgr):
    return any(m.group(2).upper()[-6:].zfill(6) == bgr for m in CTAG.finditer(text)) or \
        any(c.upper()[-6:] == bgr for c in style_cols.values())


def _vis(text):
    """事件开头那组标签的可见度 0..1 (\\1a / \\3a / \\alpha 取最不透明的那个; 没写 = 不透明)"""
    head = text.split("}", 1)[0] if text.startswith("{") else ""
    a = [int(m.group(2), 16) for m in ATAG.finditer(head.split("\\t(", 1)[0])]
    return 1.0 - (min(a) / 255.0 if a else 0.0)


def pick_time(info, name, used):
    """命中色真在画面上的那一刻: 带这个色的事件里, 同时在场且可见度总和最大的时刻 (取各事件中点为候选, 精到 0.01 s)."""
    bgr = ass_hex(used)
    evs = [(t0, t1, _vis(tx)) for t0, t1, st, tx in info["lines"].get(name, [])
           if _has(tx, info["styles"].get(st, {}), bgr)]
    if not evs:
        return None
    best, score = None, -1.0
    for t0, t1, _ in evs:
        t = round((t0 + t1) / 2, 2)
        if not t0 <= t < t1:
            t = round(t0, 2)
        sc = sum(v for a, b, v in evs if a <= t < b)
        if sc > score + 1e-6:
            best, score = t, sc
    return best


def band_y(info, name):
    """歌词带上沿 (渲染坐标): 以这句事件 \\pos / \\move 的 y 中位数为中心, 夹在画面内; 读不到就取画面下方."""
    ys = [float(m.group(1)) for t0, t1, st, tx in info["lines"].get(name, [])[:400] for m in [POS.search(tx)] if m]
    bh = int(H * BAND)
    if not ys:
        return H - bh
    cy = statistics.median(ys) * H / max(1, info["res"][1])
    return int(min(max(cy - bh / 2, 0), H - bh))


def recolor(text, style_cols, used, banned):
    """把一个事件里的命中色换成黑名单色: 覆盖标签里的 \\c \\1c..\\4c (含 \\t 里的), 样式色是命中色的在开头补覆盖标签"""
    bgr, nb = ass_hex(used), ass_hex(banned)

    def sub(m):
        return "\\%s&H%s&" % (m.group(1), nb) if m.group(2).upper()[-6:].zfill(6) == bgr else m.group(0)
    out = CTAG.sub(sub, text)
    pre = "".join("\\%dc&H%s&" % (i, nb) for i, k in enumerate(("PrimaryColour", "SecondaryColour", "OutlineColour", "BackColour"), 1)
                  if style_cols.get(k, "").upper()[-6:] == bgr)
    return ("{%s}" % pre + out) if pre else out


# ---------------------------------------------------------------- 一次截图要的东西
def _hit(reg, a, s, line, used, banned):
    songs = {(x[0], x[1]): x for x in RLH._songs(reg)}
    if (a, s) not in songs:
        raise ValueError("没有这个工程: %s/%s" % (a, s))
    f = songs[(a, s)][2]
    sc = RLH._scan(f)
    h = next((h for h in sc["hits"] if h["line"] == line and h["used"] == used.upper() and h["banned"] == banned.upper()), None)
    if not h:
        raise ValueError("这首没有这条红线命中: %s %s ~ %s" % (line, used, banned))
    return f, h


def _background(reg, a, s):
    """(视频, 时刻偏移) 或 (图片, None) 或 (None, None): 台子时间轴的片源 > 发布库 mp4 > 封面 > 深色底"""
    P = reg.get(a, s)
    if P is not None:
        try:
            segs = [g for g in (P.edl().get("segments") or []) if g.get("kind") == "orig" and g.get("src")]
        except Exception:  # noqa: BLE001
            segs = []
        if segs:
            return [(os.path.join(reg.root, g["src"]) if not os.path.isabs(g["src"]) else g["src"],
                     float(g.get("t0") or 0), g.get("t1"), float(g.get("src_t0") or 0)) for g in segs], "edl"
        v = P.video() if hasattr(P, "video") else None
        if v:
            return [(v, 0.0, None, P.video_offset())], "edl"
    import hubapi as HA
    for p in HA._published(reg, a, s):
        if p.lower().endswith(".mp4") and os.path.getsize(p) > 1 << 20:
            return [(p, 0.0, None, 0.0)], "edl"
    c = HA.cover_for_project(reg, a, s)
    return (c, "image") if c else (None, None)


def _bg_src(bg, t):
    """t (歌曲时间) -> (视频, 视频内时刻); 不在任何片段里 = None (深色底)"""
    src, kind = bg
    if kind != "edl":
        return None
    for v, t0, t1, st0 in src:
        if t >= t0 and (t1 is None or t < float(t1)) and os.path.isfile(v):
            return v, st0 + (t - t0)
    return None


def _fonts(reg, a, s, ass):
    import hubops as HO
    try:
        fs = HO._fonts_for(reg, a, s, ass)
    except Exception:  # noqa: BLE001
        fs = []
    if fs:
        return fs, None
    P = reg.get(a, s)
    return [], (P.fonts_dir() if P is not None and hasattr(P, "fonts_dir") else None)


def plan(reg, a, s, line, used, banned, mode, t=None):
    """一张图的全部输入 + 缓存键"""
    if mode not in ("used", "banned"):
        raise ValueError("mode 只能是 used / banned")
    f, h = _hit(reg, a, s, line, used, banned)
    info = parse(f)
    t = round(float(t), 2) if t not in (None, "") else (pick_time(info, h["name"], h["used"]) or round(h["t0"], 2))
    bg = _background(reg, a, s)
    vs = _bg_src(bg, t)
    bgsig = (vs[0], _sig(vs[0]), round(vs[1], 2)) if vs else ((bg[0], _sig(bg[0])) if bg[1] == "image" else None)
    y0 = band_y(info, h["name"])
    subs = {h["name"]: (h["used"], h["banned"])} if mode == "banned" else {}
    key = hashlib.sha1(json.dumps([VERSION, f, _sig(f), t, mode, h["name"], h["used"], h["banned"] if mode == "banned" else "",
                                   y0, bgsig], ensure_ascii=False, default=str).encode()).hexdigest()[:24]
    return dict(key=key, a=a, s=s, ass=f, t=t, y0=y0, subs=subs, bg=bg, mode=mode, name=h["name"])


def paths(key):
    return os.path.join(CACHE, key + ".jpg"), os.path.join(CACHE, key + ".full.jpg")


# ---------------------------------------------------------------- 渲染
def _trimmed(job0, jobs, tmp):
    """只留在这批时刻在场的 Dialogue (渲染一样, 28 MB 的 ASS 变成几百 KB), 并按 subs 改这句的颜色; 图片贴图按原相对路径链过来"""
    info = parse(job0["ass"])
    times = sorted({j["t"] for j in jobs})
    subs = {}
    for j in jobs:
        subs.update(j["subs"])
    adir = os.path.dirname(job0["ass"])
    out, imgs = [], set()
    with open(job0["ass"], encoding="utf-8-sig", errors="replace") as f:
        for raw in f:
            if raw.startswith("Comment:"):
                continue
            if raw.startswith("Dialogue:"):
                p = raw.rstrip("\n").split(",", 9)
                if len(p) < 10:
                    continue
                t0, t1 = _ts(p[1]), _ts(p[2])
                if not any(t0 <= t < t1 for t in times):
                    continue
                if p[4] in subs:
                    u, b = subs[p[4]]
                    p[9] = recolor(p[9], info["styles"].get(p[3], {}), u, b)
                    raw = ",".join(p) + "\n"
                imgs.update(m.group(1).strip() for m in IMG.finditer(p[9]))
            out.append(raw)
    path = os.path.join(tmp, "shot.ass")
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(out)
    for rel in imgs:
        src = os.path.join(adir, rel)
        if os.path.isfile(src) and not rel.startswith(("/", "data:")) and ".." not in rel:
            dst = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if not os.path.exists(dst):
                os.symlink(src, dst)
    return path


def _frame(bg, t, tmp, i):
    """底图 1920x1080 RGBA"""
    from PIL import Image
    vs = _bg_src(bg, t)
    if vs:
        out = os.path.join(tmp, "bg%d.png" % i)
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "%.3f" % max(0.0, vs[1]), "-i", vs[0], "-frames:v", "1",
                            "-vf", "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2" % (W, H, W, H), out],
                           capture_output=True, timeout=120)
        if r.returncode == 0 and os.path.exists(out):
            return Image.open(out).convert("RGBA")
    if bg[1] == "image":
        im = Image.open(bg[0]).convert("RGBA")
        im.thumbnail((W, H))
        base = Image.new("RGBA", (W, H), (7, 8, 10, 255))
        base.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        return base
    return Image.new("RGBA", (W, H), (7, 8, 10, 255))


def _render(jobs):
    """一批: 同一份 ASS 变体, 多个时刻, 一次 render_octopus (一次浏览器). 每张写 小图 + 全宽图."""
    from PIL import Image
    os.makedirs(CACHE, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="shot-", dir=CACHE)
    try:
        j0 = jobs[0]
        ass = _trimmed(j0, jobs, tmp)
        files, fdir = _fonts(j0["reg"], j0["a"], j0["s"], j0["ass"])
        if files:
            fdir = os.path.join(tmp, "fonts")
            os.makedirs(fdir)
            for fp in files:
                os.symlink(fp, os.path.join(fdir, os.path.basename(fp)))
        times = sorted({j["t"] for j in jobs})
        cmd = [HXK, "render_octopus.py", ass, "--out", os.path.join(tmp, "sub") + "/",
               "--times", ",".join("%.2f" % t for t in times), "--width", str(W), "--height", str(H)]
        if fdir:
            cmd += ["--fontsdir", fdir]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, env=dict(os.environ, HXOCTO_ALPHA="1"))
        for i, j in enumerate(jobs):
            sp = os.path.join(tmp, "sub", "%08.2f.png" % j["t"])
            if not os.path.exists(sp):
                raise RuntimeError("渲染失败 (%s): %s" % (os.path.basename(sp), ((r.stdout or "") + (r.stderr or ""))[-800:]))
            im = _frame(j["bg"], j["t"], tmp, i)
            sub = Image.open(sp).convert("RGBA")
            if sub.size != im.size:
                sub = sub.resize(im.size)
            im.alpha_composite(sub)
            band = im.convert("RGB").crop((0, j["y0"], W, j["y0"] + int(H * BAND)))
            small, full = paths(j["key"])
            band.save(full + ".part.jpg", quality=90)
            band.resize((SMALL_W, round(band.height * SMALL_W / W)), Image.LANCZOS).save(small + ".part.jpg", quality=88)
            os.replace(full + ".part.jpg", full)
            os.replace(small + ".part.jpg", small)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(jobs):
    try:
        _render(jobs)
    except Exception as e:  # noqa: BLE001
        with _LOCK:
            for j in jobs:
                _FAILED[j["key"]] = (time.time(), "%s: %s" % (type(e).__name__, e))
        raise
    finally:
        with _LOCK:
            for j in jobs:
                _INFLIGHT.pop(j["key"], None)


def submit(jobs):
    """排队一批 (已有图的 / 正在渲的跳过); 返回 {键: Future}"""
    out, todo = {}, []
    with _LOCK:
        for j in jobs:
            if os.path.exists(paths(j["key"])[0]):
                continue
            if j["key"] in _INFLIGHT:
                out[j["key"]] = _INFLIGHT[j["key"]]
                continue
            todo.append(j)
        if todo:
            fut = POOL.submit(_run, todo)
            for j in todo:
                _INFLIGHT[j["key"]] = fut
                out[j["key"]] = fut
    return out


def shot(reg, q):
    """GET /api/hub/redline/shot?a=&s=&line=&used=&banned=&mode=used|banned[&t=][&size=full]: 返回缓存图的路径 (没有就当场渲, 等它)"""
    j = plan(reg, q["a"], q["s"], q["line"], q["used"], q["banned"], q.get("mode", "used"), q.get("t"))
    j["reg"] = reg
    small, full = paths(j["key"])
    want = full if q.get("size") == "full" else small
    if os.path.exists(want):
        return want
    with _LOCK:
        f = _FAILED.get(j["key"])
    if f and time.time() - f[0] < 60:
        raise RuntimeError(f[1])
    fut = submit([j]).get(j["key"])
    if fut:
        fut.result(timeout=900)
    if not os.path.exists(want):
        raise RuntimeError("渲染完了但没有图")
    return want


def shot_t(reg, a, s, f, h):
    """总表每条命中要截的时刻 (前端显示在图下, 也拼进图的 URL)"""
    try:
        return pick_time(parse(f), h["name"], h["used"])
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------- 预热
def _groups(info, jobs):
    """banned 模式每条命中的改色只能影响它自己那张: 一批里任一句在别的命中时刻有事件在场就分开"""
    groups = []
    for j in jobs:
        for g in groups:
            ok = all(not any(a <= x["t"] < b for a, b, *_ in info["lines"].get(j["name"], [])) and
                     not any(a <= j["t"] < b for a, b, *_ in info["lines"].get(x["name"], [])) for x in g)
            if ok:
                g.append(j)
                break
        else:
            groups.append([j])
    return groups


def warm(reg, delay=3.0):
    """服务起来后在后台把全部待定命中的两种图渲好 (同一首同一模式合一批); 失败只记日志"""
    def go():
        time.sleep(delay)
        try:
            st = RLH.state(reg)
        except Exception as e:  # noqa: BLE001
            print("[redline-shot] 预热扫描失败: %s" % e, flush=True)
            return
        batches = {}
        for h in st["hits"]:
            if h["decision"]:
                continue
            for mode in ("used", "banned"):
                try:
                    j = plan(reg, h["anime"], h["song"], h["line"], h["used"], h["banned"], mode)
                except Exception as e:  # noqa: BLE001
                    print("[redline-shot] %s/%s %s: %s" % (h["anime"], h["song"], h["line"], e), flush=True)
                    continue
                j["reg"] = reg
                if not os.path.exists(paths(j["key"])[0]):
                    batches.setdefault((j["ass"], mode), []).append(j)
        n = 0
        for (ass, mode), jobs in batches.items():
            for g in ([jobs] if mode == "used" else _groups(parse(ass), jobs)):
                for fut in set(submit(g).values()):
                    n += 1
                    fut.add_done_callback(lambda f: f.exception() and print("[redline-shot] 预热失败: %s" % f.exception(), flush=True))
        print("[redline-shot] 预热 %d 批" % n, flush=True)
    threading.Thread(target=go, daemon=True, name="redline-warm").start()
