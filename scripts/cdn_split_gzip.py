"""Split each static/cdn/gzip .gz into static/cdn/all chunks for hx-cdn-forge reqByCDNAuto."""

import hashlib
import shutil
import subprocess
from pathlib import Path

STATIC = Path("static")
GZIP_DIR = STATIC / "cdn" / "gzip"
SPLIT_DIR = STATIC / "cdn" / "all"
CHUNK_MAX = 1024 * 1024


def split_gzip_lyrics() -> None:
    """
    .agents/notes/implemented/bug-fix/2026-12-03-music-static-cdn.md
    每个 static/cdn/gzip/<m>/<file>/<file>.gz 切到 static/cdn/all/cdn/gzip/<m>/<file>/<file>.gz/ (info.yaml + 分片).
    CF 静态资源忽略 Range, 并行和续传只能靠分片; 不足两片也对半切, 保证每个 .gz 都有 info.yaml.
    .gz 没变就跳过, 变了先删旧分片再切, .gz 已不存在的分片目录整个删掉.
    """
    gzs = sorted(GZIP_DIR.rglob("*.gz"))
    for gz in gzs:
        target = SPLIT_DIR / gz.relative_to(STATIC)
        digest = hashlib.sha256(gz.read_bytes()).hexdigest()
        cache = target / ".cache.yaml"
        cached = (
            cache.read_text(encoding="utf-8").splitlines() if cache.is_file() else []
        )
        if (target / "info.yaml").is_file() and f"sourceHash: {digest}" in cached:
            continue
        shutil.rmtree(target, ignore_errors=True)
        chunk = min(CHUNK_MAX, (gz.stat().st_size + 1) // 2)
        subprocess.run(
            [
                "hx-cdn-split",
                "--source",
                str(gz),
                "--output",
                str(SPLIT_DIR),
                "--prefix",
                str(STATIC),
                "--chunk-size",
                str(chunk),
            ],
            check=True,
        )

    root = SPLIT_DIR / GZIP_DIR.relative_to(STATIC)
    if not root.is_dir():
        return
    live = {SPLIT_DIR / gz.relative_to(STATIC) for gz in gzs}
    for info in sorted(root.rglob("info.yaml")):
        if info.parent not in live:
            print(f"🗑️  删除过期分片: {info.parent}")
            shutil.rmtree(info.parent)
    for d in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()


if __name__ == "__main__":
    split_gzip_lyrics()
