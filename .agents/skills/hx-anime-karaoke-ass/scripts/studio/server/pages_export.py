"""验收台展示版导出: 把发布库 (static/music) 的成品存成一个纯静态站, 放 GitHub Pages.

    python3 pages_export.py --out <站点目录> [--site /HXLoLi-Music/] [--dist ../web/dist-pages]

做法: 在本进程里起一个多工程验收台 (与本地同一份 app.py), 按页面会读的接口逐个 GET, 原样存成文件;
JSON 里的地址改写成站点内地址 (查询串并进文件名, 规则与前端 lib/base.ts 的 staticKey 相同). 只读: 不导出
标注 / 设计稿编辑 / 重建这些写接口; 不放 MV (视频大, 且只在本地运行, 页面上是黑屏加一句说明).
工程 (dev/) 不进展示版, 只有发布库; 地址里不带 "static:" 前缀, 免得托管对冒号转义不一致.
"""
import argparse, json, os, re, shutil, sys, threading, urllib.error, urllib.request
from urllib.parse import quote, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

HEADS = ("/api/", "/media/", "/fonts/", "/octopus/")
# 一首歌页面会读的接口 (lib/api.ts, lib/octopus.ts). explain / hit / events 是按选区现算的, 展示版不提供
SONG_EPS = ("api/project", "api/lyrics", "api/profile?which=out", "api/profile?which=ref", "api/peaks", "api/edl",
            "api/clips", "api/review", "api/loop", "api/placement", "api/design", "api/ass/out", "api/ass/ref",
            "api/imgrefs?which=out", "api/imgrefs?which=ref")


# Agent Notes: 验收台静态展示版 (GitHub Pages, 只放发布库成品, 只读)
# .agents/notes/implemented/feature/2026-11-27-studio-pages.md
def static_key(u):
    """查询串并进文件名: a/b?x=1 -> a/b@x=1. 与 lib/base.ts staticKey 一致."""
    i = u.find("?")
    return u if i < 0 else u[:i] + "@" + re.sub(r"[^A-Za-z0-9=&_.,-]", "_", u[i + 1:])


class Exporter:
    def __init__(self, base, out, site):
        self.base, self.out, self.site = base, out, site
        self.done = {}       # 服务端地址 -> 站点内路径 (None = 取不到)
        self.pages = set()   # 歌页面 (站点内目录)
        self.bytes = 0

    def site_path(self, u):
        """服务端地址 -> 站点内路径 (不带开头的 /, 查询串已并进文件名, 路径段已解码). 返回 (路径, 要不要取)."""
        if u.startswith("/s/"):
            parts = u.split("/", 4)
            if len(parts) < 4:
                return None, False
            a, s = unquote(parts[2]), unquote(parts[3].split("?")[0])
            a = a[len("static:"):] if a.startswith("static:") else a
            rest = parts[4] if len(parts) > 4 else ""
            if rest.startswith("octopus/"):
                return rest, False                      # 整个目录另外拷, 全站一份
            if rest.startswith("fonts/"):
                return static_key(unquote(rest)), True  # 全站一份
            if not rest:
                return "s/%s/%s/" % (a, s), False
            return "s/%s/%s/%s" % (a, s, static_key(unquote(rest))), True
        if u.startswith("/octopus/"):
            return u[1:], False
        if u.startswith(HEADS):
            return static_key(unquote(u[1:])), True
        return None, False

    def url_of(self, path):
        return self.site + quote(path, safe="/@=&_.,-")

    def get(self, u):
        try:
            with urllib.request.urlopen(self.base + quote(u, safe="/?=&%:@,._-"), timeout=600) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except (urllib.error.HTTPError, urllib.error.URLError, OSError):
            return None, ""

    def save(self, path, data):
        f = os.path.join(self.out, *path.split("/"))
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "wb") as fh:
            fh.write(data)
        self.bytes += len(data)

    def fetch(self, u, as_path=None):
        """取一个服务端地址存进站点; JSON 里的地址顺手改写并继续取. 返回站点内地址 (取不到 None)."""
        if u in self.done:
            return self.done[u]
        path, want = (as_path, True) if as_path else self.site_path(u)
        if path is None:
            self.done[u] = None
            return None
        if path.endswith("/") and not want:
            self.pages.add(path)
        if not want:
            self.done[u] = self.url_of(path)
            return self.done[u]
        self.done[u] = self.url_of(path)        # 先占位, 防环
        data, ctype = self.get(u)
        if data is None:
            self.done[u] = None
            return None
        if "json" in ctype:
            try:
                data = json.dumps(self.rewrite(json.loads(data)), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            except ValueError:
                pass
        self.save(path, data)
        return self.done[u]

    def rewrite(self, o):
        if isinstance(o, str):
            if o.startswith("/s/") or o.startswith(HEADS):
                r = self.fetch(o)
                return r if r is not None else o
            return o
        if isinstance(o, list):
            return [self.rewrite(x) for x in o]
        if isinstance(o, dict):
            return {k: self.rewrite(v) for k, v in o.items()}
        return o

    def song(self, url):
        """一首歌: 固定的接口 + 贴图. url = 服务端的 /s/static%3A<番>/<歌>/"""
        page, _ = self.site_path(url)
        if not page:
            return
        self.pages.add(page)
        for ep in SONG_EPS:
            self.fetch(url + ep, page + static_key(ep))
        for which in ("out", "ref"):
            f = os.path.join(self.out, *(page + static_key("api/imgrefs?which=" + which)).split("/"))
            if not os.path.isfile(f):
                continue
            for ref in json.load(open(f, encoding="utf-8")).get("refs", []):
                self.fetch(url + "api/img/%s/%s" % (which, ref), page + "api/img/%s/%s" % (which, ref))


def prune(node):
    """展示版只列有成品 ASS 的歌 (没有 ASS 的点不开); 空目录去掉, 数目重算."""
    node["songs"] = [x for x in node.get("songs", []) if x.get("url")]
    node["dirs"] = [d for d in (prune(d) for d in node.get("dirs", [])) if d["count"]]
    node["count"] = len(node["songs"]) + sum(d["count"] for d in node["dirs"])
    return node


def songs_of(node):
    for s in node.get("songs", []):
        if s.get("url"):
            yield s["url"]
    for d in node.get("dirs", []):
        yield from songs_of(d)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="站点目录 (会清空)")
    ap.add_argument("--site", default=os.environ.get("HX_PAGES_BASE", "/HXLoLi-Music/"), help="站点根路径, 与 vite --mode pages 的 base 相同")
    ap.add_argument("--dist", default=os.path.join(HERE, "..", "web", "dist-pages"), help="vite build --mode pages 的产物")
    ap.add_argument("--root", default=None, help="仓库根 (默认按本文件位置找)")
    a = ap.parse_args(argv)
    import app as APP
    dist = os.path.abspath(a.dist)
    if not os.path.isfile(os.path.join(dist, "index.html")):
        sys.exit("没有 %s/index.html: 先 npm --prefix scripts/studio/web run build -- --mode pages" % dist)
    root = a.root or APP.repo_root(HERE)
    srv = APP.make_server(None, "127.0.0.1", 0, root=root)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.path.abspath(a.out)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(dist, out)
    ex = Exporter("http://127.0.0.1:%d" % srv.server_address[1], out, a.site)
    tree, _ = ex.get("/api/hub/tree")
    tree = prune(json.loads(tree))
    urls = list(songs_of(tree))
    ex.save("api/hub/tree", json.dumps(ex.rewrite(tree), ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    ex.save("api/hub/projects", b'{"projects":[]}')     # 展示版没有工程
    for i, u in enumerate(urls):
        ex.song(u)
        print("[%d/%d] %s" % (i + 1, len(urls), unquote(u)), flush=True)
    octo = APP.find_octopus()
    if octo:
        shutil.copytree(octo, os.path.join(out, "octopus"), dirs_exist_ok=True)
    page = open(os.path.join(dist, "index.html"), "rb").read()
    for p in sorted(ex.pages):
        ex.save(p + "index.html", page)
    shutil.copyfile(os.path.join(dist, "hub.html"), os.path.join(out, "index.html"))
    shutil.copyfile(os.path.join(dist, "hub.html"), os.path.join(out, "404.html"))
    open(os.path.join(out, ".nojekyll"), "w").close()
    big = [(os.path.getsize(os.path.join(d, f)), os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs]
    over = [p for n, p in big if n > 100 * 1024 * 1024]
    print("songs %d  files %d  %.1f MB%s" % (len(urls), len(big), sum(n for n, _ in big) / 1e6,
                                               ("  超过 100 MB (Pages 单文件上限): " + ", ".join(over)) if over else ""))
    srv.shutdown()
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
