# -*- coding: utf-8 -*-
"""验收台首页接口 /api/hub/*: 工程封面, 版本历史, 发布库目录树, 发布到 static, 内封 (MV + 字幕) 导出.

为什么单独一个模块: app.py 已经很长, 首页的东西和单首歌的台子没有耦合, 放一起只会更难改.
多工程模式 (--root) 才有; 单首歌的页面在 /s/<番>/<歌>/api/hub/... 下也能调 (route 里按子串转过来).

版本: 一首歌的全部 ASS = 工程目录顶层 *.ass + saved-* / backup-* 快照 + static 发布库里文件名含歌名的 .ass 与 .ass.bak-*.
  按修改时间排, 第一份标「最近编辑」. 非当前成品的版本用 /s/ver:<番>/<歌>|<仓库相对路径>/ 只读打开 (用工程的音频 / 视频 / 字体).
发布: 把选中的版本复制成 static/music/<番>/<名字>.ass; 已有同名文件先改名 .ass.bak-<时间>, 不覆盖不删.
导出: ffmpeg 封装 mkv, 视频流与音频流原样复制, ASS 作为字幕轨, 用到的字体作为附件 (播放器 / B 站投稿前转码都认).
"""
import json, os, subprocess, threading
from urllib.parse import quote

from hub import pick_ass

AUDIO_EXT = (".flac", ".wav", ".m4a", ".mp3", ".ogg", ".opus")
VIDEO_EXT = (".mp4", ".mkv", ".webm", ".mov")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
SNAP_PREFIX = ("saved-", "backup-")
SEP = "|"
LOSSLESS = {"flac", "alac", "wavpack", "ape", "tta"}
FONT_MIME = {".ttf": "application/x-truetype-font", ".ttc": "application/x-truetype-font",
             ".otf": "application/vnd.ms-opentype", ".woff2": "font/woff2"}
CTX = {}            # app 注入: project_cls, used_fonts, family_of, skill
_COVER_LOCK = threading.Lock()
_KIND = {}          # 发布库来源判据缓存: 路径 -> (mtime, kind, tpl)


# Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
# .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
def configure(**kw):
    CTX.update(kw)


def url_of(anime, song):
    return "/s/%s/%s/" % (quote(anime, safe=""), quote(song, safe=""))


def _rel(reg, p):
    return os.path.relpath(p, reg.root)


def _st(p):
    try:
        return os.stat(p)
    except OSError:
        return None


def _probe(path):
    """ffprobe 一次拿全: 时长, 第一条视频 / 音频流的参数. 失败返回空 dict."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                           capture_output=True, text=True, timeout=30)
        d = json.loads(r.stdout or "{}")
    except Exception:  # noqa: BLE001
        return {}
    out = dict(duration=float((d.get("format") or {}).get("duration") or 0),
               bitrate=int((d.get("format") or {}).get("bit_rate") or 0))
    for s in d.get("streams") or []:
        t = s.get("codec_type")
        if t == "video" and "video" not in out and (s.get("disposition") or {}).get("attached_pic") != 1:
            out["video"] = dict(codec=s.get("codec_name"), w=s.get("width") or 0, h=s.get("height") or 0,
                                fps=s.get("avg_frame_rate"), bitrate=int(s.get("bit_rate") or 0))
        if t == "audio" and "audio" not in out:
            out["audio"] = dict(codec=s.get("codec_name"), rate=int(s.get("sample_rate") or 0),
                                bits=int(s.get("bits_per_raw_sample") or 0), bitrate=int(s.get("bit_rate") or 0),
                                lossless=s.get("codec_name") in LOSSLESS or str(s.get("codec_name", "")).startswith("pcm_"))
    return out


# ---------------------------------------------------------------- 版本
def _static_dir(reg, anime):
    return os.path.join(reg.root, "static", "music", anime)


def _published(reg, anime, song):
    """发布库里这首歌的文件 (文件名含歌名): 主 ASS, 备份, 封面, 音频."""
    d = _static_dir(reg, anime)
    if not os.path.isdir(d):
        return []
    return sorted(os.path.join(d, f) for f in os.listdir(d) if song in f and os.path.isfile(os.path.join(d, f)))


def versions(reg, anime, song):
    """一首歌的全部 ASS, 新的在前. 每份: rel, label, kind (current/variant/snapshot/published/backup), mtime, url."""
    d = os.path.join(reg.root, "dev", anime, song)
    cur = pick_ass(d) if os.path.isdir(d) else None
    rows = []

    def add(p, kind, label):
        st = _st(p)
        if not st:
            return
        rel = _rel(reg, p)
        if kind == "current":
            url = url_of(anime, song)
        elif kind == "published" and p.endswith(".ass") and os.path.dirname(p) == _static_dir(reg, anime):
            url = url_of("static:" + anime, os.path.basename(p)[:-4])
        else:
            url = url_of("ver:" + anime, song + SEP + rel)
        rows.append(dict(rel=rel, label=label, kind=kind, mtime=st.st_mtime, size_mb=round(st.st_size / 1e6, 2), url=url))
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if f.endswith(".ass") and os.path.isfile(p):
                add(p, "current" if f == cur else "variant", f)
            elif f.startswith(SNAP_PREFIX) and os.path.isdir(p):
                for g in sorted(os.listdir(p)):
                    if g.endswith(".ass"):
                        add(os.path.join(p, g), "snapshot" if f.startswith("saved-") else "backup", "%s/%s" % (f, g))
    for p in _published(reg, anime, song):
        n = os.path.basename(p)
        if n.endswith(".ass"):
            add(p, "published", "发布库 " + n)
        elif ".ass.bak" in n:
            add(p, "backup", "发布库 " + n)
    rows.sort(key=lambda r: -r["mtime"])
    if rows:
        rows[0]["latest"] = True
    return rows


def version_project(reg, key, song_part):
    """/s/ver:<番>/<歌>|<rel>/ -> 只读工程: 工程目录的音频 / 视频 / 字体, 成品换成 rel 指的那份."""
    anime = key
    if SEP not in song_part:
        return None
    song, rel = song_part.split(SEP, 1)
    ok = {r["rel"] for r in versions(reg, anime, song)}
    if rel not in ok:
        return None
    with reg.lock:
        p = reg.cache.get(("ver:" + anime, song_part))
        if p:
            return p
    d = os.path.join(reg.root, "dev", anime, song)
    base = d if os.path.isdir(d) else _static_dir(reg, anime)
    cls = _version_cls()
    p = cls(base)
    p.out_name = os.path.join(reg.root, rel)
    p.anime, p.song, p.version_rel = anime, song, rel
    if base != d:
        stem = os.path.join(base, os.path.basename(rel).split(".ass")[0])
        p._audio = next((stem + e for e in AUDIO_EXT if os.path.exists(stem + e)), None)
    with reg.lock:
        reg.cache[("ver:" + anime, song_part)] = p
    return p


_VCLS = []


def _version_cls():
    if _VCLS:
        return _VCLS[0]
    base = CTX["project_cls"]

    class VersionProject(base):
        """历史版本: 只读. 不自动重建 (out_name 不是 out.kfx.ass), 设计稿 / 位置都不许写 (写了会改到当前成品)."""
        _audio = None

        def audio(self):
            return self._audio or super().audio()

        def design_put(self, b):
            raise PermissionError("历史版本只读: 回到当前成品再改设计稿")

        def placement_apply(self, preset):
            raise PermissionError("历史版本只读")
    _VCLS.append(VersionProject)
    return VersionProject


# ---------------------------------------------------------------- 首页列表
def last_edit(reg, d):
    """工程最近一次编辑: 设计稿 / 生成脚本 / 各版本 ASS 的最新修改时间, 以及是哪个文件."""
    best = (0.0, None)
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if f in ("design.md", "mkdesign.py", "studio.json") or f.endswith(".ass"):
            st = _st(p)
            if st and st.st_mtime > best[0]:
                best = (st.st_mtime, f)
        elif f.startswith(SNAP_PREFIX) and os.path.isdir(p):
            st = _st(p)
            if st and st.st_mtime > best[0]:
                best = (st.st_mtime, f + "/")
    return best


def projects(reg):
    rows = reg.summary()
    for r in rows:
        d = os.path.join(reg.root, "dev", r["anime"], r["song"])
        ts, f = last_edit(reg, d)
        vs = versions(reg, r["anime"], r["song"])
        r.update(edited_ts=ts or r.get("mtime_ts") or 0, edited_file=f, versions=len(vs),
                 published=[v["rel"] for v in vs if v["kind"] == "published"],
                 cover="/api/hub/cover?a=%s&s=%s" % (quote(r["anime"]), quote(r["song"])))
    rows.sort(key=lambda r: -r["edited_ts"])
    return rows


def _kind(reg, p):
    st = _st(p)
    hit = _KIND.get(p)
    if hit and st and hit[0] == st.st_mtime:
        return hit[1], hit[2]
    k, tpl = reg.kind_of(p)
    _KIND[p] = (st.st_mtime if st else 0, k, tpl)
    return k, tpl


def _stem(name):
    """发布库文件按歌分组: x.ass / x.mp3 / x.jpg / x.ass.bak-1 / x.assfx.ass 都归 x."""
    if ".ass.bak" in name:
        return name.split(".ass.bak")[0], "bak"
    if name.endswith(".assfx.ass"):
        return name[:-len(".assfx.ass")], "alt"
    s, e = os.path.splitext(name)
    return s, e.lower().lstrip(".")


def _has_cover(d, stem):
    """发布库这首歌有没有能当封面的东西 (同名图 / 同名视频 / 目录封面), 没有就不给地址, 免得前端白请求一个 404."""
    for e in IMG_EXT:
        st = _st(os.path.join(d, stem + e))
        if st and st.st_size > 1024:
            return True
    for e in VIDEO_EXT:
        st = _st(os.path.join(d, stem + e))
        if st and st.st_size > 1 << 20:
            return True
    return bool(_images_in(d, ("cover", "folder")))


def tree(reg, rel=""):
    """static/music 的目录树: 每层 dirs (子目录) + songs (同名文件归一首)."""
    base = os.path.join(reg.root, "static", "music")
    d = os.path.join(base, rel)
    node = dict(name=os.path.basename(rel) or "music", path=rel, dirs=[], songs=[], count=0)
    if not os.path.isdir(d):
        return node
    groups = {}
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if os.path.isdir(p):
            if f == "fonts" or f.startswith((".", "_")):
                continue
            sub = tree(reg, os.path.join(rel, f) if rel else f)
            if not sub["songs"] and not sub["dirs"]:
                continue
            node["dirs"].append(sub)
            node["count"] += sub["count"]
            continue
        stem, role = _stem(f)
        g = groups.setdefault(stem, dict(stem=stem, files=[], backups=0))
        st = _st(p)
        g["files"].append(dict(name=f, role=role, size=st.st_size if st else 0))
        if role == "bak":
            g["backups"] += 1
    for stem, g in groups.items():
        ass = os.path.join(d, stem + ".ass")
        roles = {x["role"] for x in g["files"]}
        g.update(audio=bool(roles & {e.lstrip(".") for e in AUDIO_EXT}), video=bool(roles & {e.lstrip(".") for e in VIDEO_EXT}),
                 image=bool(roles & {e.lstrip(".") for e in IMG_EXT}), draft=stem.startswith("_") or "预览" in stem)
        if os.path.isfile(ass):
            st = _st(ass)
            k, tpl = _kind(reg, ass)
            g.update(ass=_rel(reg, ass), url=url_of("static:" + rel, stem) if rel else None, kind=k, template=tpl,
                     size_mb=round(st.st_size / 1e6, 2), mtime=st.st_mtime,
                     cover="/api/hub/cover?f=%s" % quote(_rel(reg, ass)) if _has_cover(d, stem) else None)
        if g.get("ass") or g["audio"] or g["video"]:   # 只有图片的 (插图素材) 不算歌
            node["songs"].append(g)
    node["songs"].sort(key=lambda g: (not g.get("ass"), g["stem"]))
    node["count"] += sum(1 for g in node["songs"] if g.get("ass"))
    return node


# ---------------------------------------------------------------- 封面
def _cover_cache(reg, *parts):
    return os.path.join(reg.root, "dev", "review", "covers", *parts)


def _frame(video, out):
    """从 MV 截一帧当封面, 缓存到 dev/review/covers. 取 6 个时刻 (20%-70%) 里 jpg 最大的一帧:
    同分辨率下 jpg 越大细节越多, 能避开片头片尾和白场 / 黑场 (罪恶王冠 35% 处正好是白场, 截出来一片白)."""
    with _COVER_LOCK:
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(video):
            return out
        dur = _probe(video).get("duration") or 60
        os.makedirs(os.path.dirname(out), exist_ok=True)
        best, size = None, -1
        for i, k in enumerate((0.2, 0.3, 0.4, 0.5, 0.6, 0.7)):
            tmp = "%s.part%d.jpg" % (out, i)
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % (dur * k), "-i", video, "-frames:v", "1",
                                "-vf", "scale=640:-2", "-q:v", "4", tmp], capture_output=True, timeout=60)
            if r.returncode == 0 and os.path.exists(tmp):
                n = os.path.getsize(tmp)
                if n > size:
                    if best:
                        os.remove(best)
                    best, size = tmp, n
                else:
                    os.remove(tmp)
        if not best:
            return None
        os.replace(best, out)
        return out


def _images_in(d, names):
    for n in names:
        for e in IMG_EXT:
            if os.path.isfile(os.path.join(d, n + e)):
                return os.path.join(d, n + e)
    return None


def cover_for_project(reg, anime, song):
    d = os.path.join(reg.root, "dev", anime, song)
    hit = _images_in(d, ("cover", "folder"))
    if hit:
        return hit
    for p in _published(reg, anime, song):
        if p.lower().endswith(IMG_EXT) and os.path.getsize(p) > 1024:
            return p
    P = reg.get(anime, song)
    v = P.video() if P else None
    return _frame(v, _cover_cache(reg, anime, song + ".jpg")) if v else None


def cover_for_static(reg, ass_rel):
    p = os.path.realpath(os.path.join(reg.root, ass_rel))
    base = os.path.realpath(os.path.join(reg.root, "static", "music"))
    if not p.startswith(base + os.sep):
        return None
    d, stem = os.path.dirname(p), os.path.basename(p)[:-4]
    hit = _images_in(d, (stem,))
    if hit and os.path.getsize(hit) > 1024:
        return hit
    for e in VIDEO_EXT:
        v = os.path.join(d, stem + e)
        if os.path.isfile(v) and os.path.getsize(v) > 1 << 20:
            return _frame(v, _cover_cache(reg, "static", os.path.relpath(d, base), stem + ".jpg"))
    return _images_in(d, ("cover", "folder"))
