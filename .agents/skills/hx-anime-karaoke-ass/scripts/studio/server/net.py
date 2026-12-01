"""验收台网络: gzip (带内存缓存) + 条件请求 (ETag / 304) + 大块发送. app.py 的 H.send_json / send_text / send_file 调这里.

为什么: 台子的大头是 10-50 MB 的 out.kfx.ass 和几 MB 的画像 / 歌词 JSON, 文本压缩比 8-15 倍;
以前每次原样整份发, 走隧道或局域网时首屏要等很久. 媒体 (音频 / 视频) 本身已压缩, 不再压, 只补 ETag 让刷新走 304.
"""
import gzip, hashlib, os, threading
from collections import OrderedDict

TEXTY = (".html", ".js", ".mjs", ".css", ".json", ".ass", ".ssa", ".txt", ".svg", ".wasm", ".map", ".md")
MIN_GZ = 1024              # 小于 1 KB 不压
MAX_GZ_FILE = 96 << 20     # 文件超过 96 MB 不压 (一次读进内存)
CACHE_BYTES = 192 << 20    # 压缩结果缓存上限 (按压缩后大小算)
CHUNK = 1 << 20            # send_file 每次写 1 MB (以前 64 KB)

_lock = threading.Lock()
_cache = OrderedDict()     # key -> gzip bytes
_size = 0


# Agent Notes: 验收台网络优化 (gzip / 304 / 监听队列)
# .agents/notes/implemented/feature/2026-11-27-studio-net.md
def accepts_gzip(h):
    return "gzip" in (h.headers.get("Accept-Encoding") or "").lower()


def gz(key, data):
    """压缩并缓存 (key 要能代表内容: 文件路径 + mtime + 大小, 或内容哈希)."""
    global _size
    with _lock:
        b = _cache.get(key)
        if b is not None:
            _cache.move_to_end(key)
            return b
    b = gzip.compress(data, compresslevel=5, mtime=0)
    with _lock:
        if key not in _cache:
            _cache[key] = b
            _size += len(b)
            while _size > CACHE_BYTES and _cache:
                _, old = _cache.popitem(last=False)
                _size -= len(old)
    return b


def not_modified(h, tag):
    """If-None-Match 命中就回 304, 返回 True."""
    inm = h.headers.get("If-None-Match")
    if not inm or tag not in [x.strip() for x in inm.split(",")]:
        return False
    h.send_response(304)
    h.send_header("ETag", tag)
    h.send_header("Content-Length", "0")
    h.end_headers()
    return True


def send_bytes(h, b, ctype, cache="no-cache", tag=None, code=200, compress=True):
    """整份发 (JSON / 文本 / 小文件): 能压就压, 有 tag 就带 ETag."""
    enc = None
    if compress and len(b) >= MIN_GZ and accepts_gzip(h):
        b = gz(tag or hashlib.sha1(b).hexdigest(), b) if tag else gzip.compress(b, compresslevel=5, mtime=0)
        enc = "gzip"
    h.send_response(code)
    h.send_header("Content-Type", ctype)
    h.send_header("Content-Length", str(len(b)))
    h.send_header("Cache-Control", cache)
    h.send_header("Vary", "Accept-Encoding")
    if tag:
        h.send_header("ETag", tag)
    if enc:
        h.send_header("Content-Encoding", enc)
    h.end_headers()
    if h.command != "HEAD":
        h.wfile.write(b)


def file_tag(path, st=None):
    st = st or os.stat(path)
    return '"%x-%x"' % (st.st_mtime_ns, st.st_size)


def try_gzip_file(h, path, ctype, cache, tag, size):
    """没有 Range 的文本类文件整份压缩发 (缓存按 tag). 发了返回 True."""
    if size < MIN_GZ or size > MAX_GZ_FILE or not path.lower().endswith(TEXTY) or not accepts_gzip(h) or h.headers.get("Range"):
        return False
    with open(path, "rb") as f:
        data = f.read()
    b = gz(path + tag, data)
    h.send_response(200)
    h.send_header("Content-Type", ctype)
    h.send_header("Content-Length", str(len(b)))
    h.send_header("Content-Encoding", "gzip")
    h.send_header("Vary", "Accept-Encoding")
    h.send_header("ETag", tag)
    h.send_header("Cache-Control", cache)
    h.end_headers()
    if h.command != "HEAD":
        h.wfile.write(b)
    return True
