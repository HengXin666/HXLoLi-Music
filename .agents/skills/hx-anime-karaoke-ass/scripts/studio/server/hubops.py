# -*- coding: utf-8 -*-
"""首页的写操作与路由: 发布到 static/music, 内封导出 (ffmpeg mkv), /api/hub/* 分发.

只读的查询 (版本, 目录树, 封面) 在 hubapi.py; 这里只放会写盘的事, 每件都先写临时文件再改名, 失败不留半个文件.
"""
import json, os, re, shutil, subprocess, threading, time, uuid
from urllib.parse import parse_qs

import hubapi as HA
import redline_hub as RLH  # 首页红线总表: 全部歌的 K5 黑名单命中
import redline_shot as RLS  # 红线命中那一刻的真实 ASS 渲染截帧 (原色 / 换成黑名单色)

_PUB_LOCK = threading.Lock()
JOBS = {}
_JOB_LOCK = threading.Lock()
EXPORT_DIR = "export"


def _pick_version(reg, anime, song, rel):
    vs = HA.versions(reg, anime, song)
    if rel:
        hit = [v for v in vs if v["rel"] == rel]
        if not hit:
            raise ValueError("没有这个版本: %s" % rel)
        return hit[0], vs
    cur = [v for v in vs if v["kind"] == "current"]
    if not cur:
        raise ValueError("这首歌还没有成品 ASS")
    return cur[0], vs


def _safe_name(name):
    name = (name or "").strip()
    if not name or name.startswith(".") or re.search(r'[/\\\x00]', name) or name in (".", ".."):
        raise ValueError("发布名不合法: %r" % name)
    return name[:-4] if name.endswith(".ass") else name


# ---------------------------------------------------------------- 发布
def publish_plan(reg, anime, song, rel=None, name=None):
    """发布前预览: 目标文件, 会不会备份旧的, 会顺带复制哪些 (音频 / 封面)."""
    ver, vs = _pick_version(reg, anime, song, rel)
    pub = [v for v in vs if v["kind"] == "published" and v["rel"].endswith(".ass") and ".assfx." not in v["rel"]]
    default = os.path.basename(pub[0]["rel"])[:-4] if pub else song
    stem = _safe_name(name) if name else default
    d = HA._static_dir(reg, anime)
    dst = os.path.join(d, stem + ".ass")
    P = reg.get(anime, song)
    audio = P.audio() if P else None
    has_audio = any(os.path.exists(os.path.join(d, stem + e)) for e in HA.AUDIO_EXT)
    has_img = any(os.path.exists(os.path.join(d, stem + e)) for e in HA.IMG_EXT)
    cover = HA.cover_for_project(reg, anime, song) if not has_img else None
    return dict(src=ver["rel"], target=HA._rel(reg, dst), name=stem, default_name=default, exists=os.path.exists(dst),
                existing=[os.path.basename(v["rel"])[:-4] for v in pub],
                audio=None if has_audio or not audio else HA._rel(reg, audio),
                cover=None if not cover else HA._rel(reg, cover))


def publish(reg, anime, song, rel=None, name=None, copy_audio=True, copy_cover=True, playlist=True):
    plan = publish_plan(reg, anime, song, rel, name)
    root = reg.root
    with _PUB_LOCK:
        dst = os.path.join(root, plan["target"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        done = []
        if os.path.exists(dst):
            bak = dst + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
            os.replace(dst, bak)
            done.append("旧版改名为 " + os.path.basename(bak))
        tmp = dst + ".part"
        shutil.copy2(os.path.join(root, plan["src"]), tmp)
        os.replace(tmp, dst)
        done.append("写入 " + plan["target"])
        stem = os.path.join(os.path.dirname(dst), plan["name"])
        for key, want in (("audio", copy_audio), ("cover", copy_cover)):
            src = plan.get(key)
            if want and src:
                out = stem + os.path.splitext(src)[1].lower()
                shutil.copy2(os.path.join(root, src), out + ".part")
                os.replace(out + ".part", out)
                done.append("复制 " + os.path.basename(out))
    log = ""
    if playlist:
        r = subprocess.run(["bash", "make.sh"], cwd=root, capture_output=True, text=True, timeout=600)
        log = "\n".join(((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-12:])
        done.append("make.sh 退出码 %d" % r.returncode)
        if r.returncode != 0:
            return dict(ok=False, plan=plan, done=done, log=log, error="已发布, 但 make.sh (生成 playlist) 失败")
    return dict(ok=True, plan=plan, done=done, log=log)


# ---------------------------------------------------------------- 导出
def _media_in(reg, d, exts):
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, f)
        if f.lower().endswith(exts) and os.path.isfile(p) and not os.path.islink(p) and not f.startswith("out."):
            out.append(p)
    return out


def export_options(reg, anime, song, rel=None):
    """可选的视频 / 音频源 (带分辨率与码率) + 默认值. 默认 = 台子的时间轴 (base.mp4 + 台子放的音频), 换别的源可能错位."""
    ver, _ = _pick_version(reg, anime, song, rel)
    P = reg.get(anime, song)
    d = os.path.join(reg.root, "dev", anime, song)
    tv = os.path.realpath(P.video()) if P and P.video() else None
    ta = os.path.realpath(P.audio()) if P and P.audio() else None
    vids, auds = [], []
    for p in _media_in(reg, d, HA.VIDEO_EXT):
        pr = HA._probe(p)
        if pr.get("video"):
            v = pr["video"]
            vids.append(dict(rel=HA._rel(reg, p), w=v["w"], h=v["h"], codec=v["codec"], fps=v["fps"],
                             mbps=round((v["bitrate"] or pr["bitrate"]) / 1e6, 1), duration=round(pr["duration"], 1),
                             timeline=os.path.realpath(p) == tv))
    for p in _media_in(reg, d, HA.AUDIO_EXT):
        pr = HA._probe(p)
        if pr.get("audio"):
            a = pr["audio"]
            auds.append(dict(rel=HA._rel(reg, p), codec=a["codec"], rate=a["rate"], bits=a["bits"], lossless=a["lossless"],
                             kbps=round((a["bitrate"] or pr["bitrate"]) / 1e3), duration=round(pr["duration"], 1),
                             timeline=os.path.realpath(p) == ta))
    vids.sort(key=lambda x: (-x["timeline"], -x["h"], -x["mbps"]))
    auds.sort(key=lambda x: (-x["timeline"], -x["lossless"], -x["kbps"]))
    best_v = max(vids, key=lambda x: (x["h"], x["mbps"]), default=None)
    best_a = max(auds, key=lambda x: (x["lossless"], x["kbps"]), default=None)
    return dict(ass=ver["rel"], videos=vids, audios=auds,
                video=vids[0]["rel"] if vids else None, audio=auds[0]["rel"] if auds else None,
                best_video=best_v["rel"] if best_v else None, best_audio=best_a["rel"] if best_a else None,
                fonts=[os.path.basename(f) for f in _fonts_for(reg, anime, song, os.path.join(reg.root, ver["rel"]))],
                out=HA._rel(reg, _out_path(reg, anime, song, ver)))


def _out_path(reg, anime, song, ver):
    tag = "" if ver["kind"] == "current" else "." + re.sub(r"[^\w.-]+", "_", ver["label"])[:40]
    return os.path.join(reg.root, "dev", anime, song, EXPORT_DIR, song + tag + ".mkv")


def _fonts_for(reg, anime, song, ass):
    """ASS 里用到的字体对应的文件 (工程 fonts > 发布库 fonts > skill fonts), 按名字表比对, 和台子的字体检查同一口径."""
    P = reg.get(anime, song)
    if not P:
        return []
    used = P.cached("usedfonts:" + ass, ass, lambda p: CTX_USED(P.text(p))) or {}
    want = {k.lower() for k in used}
    files, seen = [], set()
    dirs = [P.fonts_dir(), os.path.join(reg.root, "static", "music", "fonts"), os.path.join(HA.CTX["skill"], "fonts")]
    for d in [x for x in dirs if x and os.path.isdir(x)]:
        for f in sorted(os.listdir(d)):
            fp = os.path.join(d, f)
            if not f.lower().endswith(tuple(HA.FONT_MIME)) or f in seen:
                continue
            n = P.cached("fam:" + fp, fp, HA.CTX["family_of"]) or {}
            hit = want & set(n.get("match") or ())
            if hit:
                files.append(fp)
                seen.add(f)
                want -= hit
    return files


def CTX_USED(text):
    return HA.CTX["used_fonts"](text)


def export_start(reg, anime, song, rel=None, video=None, audio=None):
    opts = export_options(reg, anime, song, rel)
    root = reg.root
    allowed_v = {v["rel"] for v in opts["videos"]}
    allowed_a = {a["rel"] for a in opts["audios"]}
    video = video or opts["video"]
    audio = audio or opts["audio"]
    if video and video not in allowed_v:
        raise ValueError("视频源不在工程目录里: %s" % video)
    if not audio or audio not in allowed_a:
        raise ValueError("没有可用的音频")
    out = os.path.join(root, opts["out"])
    with _JOB_LOCK:
        for j in JOBS.values():
            if j["out"] == opts["out"] and j["status"] == "running":
                return j
        jid = uuid.uuid4().hex[:10]
        job = dict(id=jid, anime=anime, song=song, ass=opts["ass"], video=video, audio=audio, out=opts["out"],
                   status="running", progress=0.0, error=None, log="", started=time.time(), finished=None,
                   fonts=opts["fonts"])
        JOBS[jid] = job
    threading.Thread(target=_run_export, args=(reg, job, out), daemon=True).start()
    return job


def _cmd(reg, job, out_tmp, dur):
    root = reg.root
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-progress", "pipe:1", "-nostats"]
    if job["video"]:
        cmd += ["-i", os.path.join(root, job["video"])]
    else:   # 没有 MV: 黑底, 时长跟音频
        cmd += ["-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=30:d=%.3f" % max(1.0, dur)]
    cmd += ["-i", os.path.join(root, job["audio"]), "-i", os.path.join(root, job["ass"])]
    cmd += ["-map", "0:v:0", "-map", "1:a:0", "-map", "2:0"]
    cmd += ["-c:v", "copy"] if job["video"] else ["-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-pix_fmt", "yuv420p"]
    cmd += ["-c:a", "copy", "-c:s", "copy", "-disposition:s:0", "default",
            "-metadata:s:s:0", "title=%s" % os.path.basename(job["ass"]), "-metadata:s:s:0", "language=jpn",
            "-metadata", "title=%s" % job["song"]]
    for i, f in enumerate(_fonts_for(reg, job["anime"], job["song"], os.path.join(root, job["ass"]))):
        cmd += ["-attach", f, "-metadata:s:t:%d" % i, "mimetype=" + HA.FONT_MIME.get(os.path.splitext(f)[1].lower(), "application/octet-stream")]
    return cmd + [out_tmp]


def _run_export(reg, job, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out[:-4] + ".part.mkv"
    try:
        dur = HA._probe(os.path.join(reg.root, job["audio"])).get("duration") or 0
        p = subprocess.Popen(_cmd(reg, job, tmp, dur), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        err = []
        t = threading.Thread(target=lambda: err.extend(p.stderr), daemon=True)
        t.start()
        for line in p.stdout:
            if line.startswith("out_time_us=") and dur:
                try:
                    job["progress"] = min(0.999, int(line.split("=", 1)[1]) / 1e6 / dur)
                except ValueError:
                    pass
        p.wait()
        t.join(timeout=5)
        job["log"] = "".join(err[-20:])
        if p.returncode != 0 or not os.path.exists(tmp):
            raise RuntimeError("ffmpeg 退出码 %s" % p.returncode)
        os.replace(tmp, out)
        st = os.stat(out)
        job.update(status="done", progress=1.0, size_mb=round(st.st_size / 1e6, 1),
                   url="/api/hub/file?rel=" + job["out"])
    except Exception as e:  # noqa: BLE001
        job.update(status="error", error="%s: %s" % (type(e).__name__, e))
        if os.path.exists(tmp):
            os.remove(tmp)
    finally:
        job["finished"] = time.time()


def exports_of(reg, anime=None, song=None):
    """已导出的文件 (export/*.mkv) + 进行中的任务."""
    rows = []
    for a, s, d in reg.scan():
        if anime and (a, s) != (anime, song):
            continue
        e = os.path.join(d, EXPORT_DIR)
        for f in sorted(os.listdir(e)) if os.path.isdir(e) else []:
            if f.endswith(".mkv") and not f.endswith(".part.mkv"):
                st = os.stat(os.path.join(e, f))
                rel = HA._rel(reg, os.path.join(e, f))
                rows.append(dict(anime=a, song=s, rel=rel, size_mb=round(st.st_size / 1e6, 1), mtime=st.st_mtime,
                                 url="/api/hub/file?rel=" + rel))
    jobs = [j for j in JOBS.values() if not anime or (j["anime"], j["song"]) == (anime, song)]
    return dict(files=sorted(rows, key=lambda r: -r["mtime"]), jobs=sorted(jobs, key=lambda j: -j["started"]))


# ---------------------------------------------------------------- 路由
def handle(h, reg, path, query, method):
    """h: app 的请求处理器 (send_json / send_file / err / body). path 已去掉 /s/<番>/<歌> 前缀."""
    q = {k: v[-1] for k, v in parse_qs(query).items()}
    sub = path[len("/api/hub/"):]
    try:
        if method == "GET":
            if sub == "projects":
                return h.send_json(dict(projects=HA.projects(reg)))
            if sub == "redline":
                return h.send_json(RLH.state(reg))
            if sub == "redline/shot":
                try:
                    return h.send_file(RLS.shot(reg, q), "max-age=86400")
                except (RuntimeError, TimeoutError, OSError) as e:
                    return h.err(500, "%s: %s" % (type(e).__name__, e))
            if sub == "tree":
                return h.send_json(HA.tree(reg))
            if sub == "versions":
                return h.send_json(dict(versions=HA.versions(reg, q["a"], q["s"])))
            if sub == "cover":
                f = HA.cover_for_static(reg, q["f"]) if "f" in q else HA.cover_for_project(reg, q["a"], q["s"])
                return h.send_file(f, "max-age=300") if f else h.err(404, "没有封面")
            if sub == "publish":
                return h.send_json(publish_plan(reg, q["a"], q["s"], q.get("rel"), q.get("name")))
            if sub == "export":
                return h.send_json(export_options(reg, q["a"], q["s"], q.get("rel")))
            if sub == "exports":
                return h.send_json(exports_of(reg, q.get("a"), q.get("s")))
            if sub == "job":
                j = JOBS.get(q.get("id", ""))
                return h.send_json(j) if j else h.err(404, "没有这个任务")
            if sub == "file":
                f = os.path.realpath(os.path.join(reg.root, q.get("rel", "")))
                dev = os.path.realpath(os.path.join(reg.root, "dev"))
                ok = f.startswith(dev + os.sep) and os.sep + EXPORT_DIR + os.sep in f and f.endswith(".mkv")
                return h.send_file(f) if ok else h.err(403, "只能下载 export/ 里的 mkv")
        if method == "POST":
            b = h.body() or {}
            if sub == "redline":
                n = RLH.decide_many(reg, b)
                return h.send_json(dict(RLH.state(reg), written=n))
            if sub == "publish":
                r = publish(reg, b["a"], b["s"], b.get("rel"), b.get("name"), b.get("copy_audio", True),
                            b.get("copy_cover", True), b.get("playlist", True))
                return h.send_json(r, 200 if r["ok"] else 500)
            if sub == "export":
                return h.send_json(export_start(reg, b["a"], b["s"], b.get("rel"), b.get("video"), b.get("audio")))
        return h.err(404, "unknown hub api: " + sub)
    except (KeyError, ValueError, PermissionError) as e:
        return h.err(400, "%s: %s" % (type(e).__name__, e))
    except json.JSONDecodeError as e:
        return h.err(400, "JSON: %s" % e)
