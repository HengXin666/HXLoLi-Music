"""
VBR MP3 无损换容器

Firefox 跳转 VBR MP3 时按 Xing 头的 100 格 TOC 估字节位置, 实际声音和 currentTime 差几秒, ASS 歌词跟着错位;
MP4 按 sample table 逐帧定位, 跳转准确. 这里把 VBR MP3 的 MP3 码流原样拷进 MP4 (不解码不重编码, 音质不变),
写到 static/cdn/remux/<源文件相对仓库根的路径>.m4a, 播放列表的 audioUrl 指向它; static/music/ 里的源文件不动.

- 判定: 首帧带 Xing / VBRI 头, 或各帧码率不一. CBR 与其它格式原样用源文件
- 元信息: -map_metadata 0 把 ID3 标签写进 MP4, 内嵌封面作为 attached_pic 一并拷过去
- 源文件 md5 不变且产物在就复用, 本次没用到的旧产物在 cleanup_unused() 里删掉
- 转换失败 (缺 ffmpeg 等) 时返回源文件, 不影响播放列表生成
"""

import subprocess
from pathlib import Path

from .cache import get_cache, set_cache
from .config import PROJECT_ROOT

REMUX_DIR = PROJECT_ROOT / 'static' / 'cdn' / 'remux'

# MPEG 版本 (header bit 19-20) -> 码率表 / 采样率表的行
_BITRATES = {
    # (version_bits, layer_bits): kbps by index
    (3, 1): [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],    # MPEG1 Layer III
    (2, 1): [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160],         # MPEG2 Layer III
    (0, 1): [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160],         # MPEG2.5 Layer III
}
_SAMPLE_RATES = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}

_used: set[Path] = set()


def _id3v2_end(data: bytes) -> int:
    if len(data) < 10 or data[:3] != b'ID3':
        return 0
    size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
    return 10 + size + (10 if data[5] & 0x10 else 0)


def _frame(data: bytes, pos: int) -> tuple[int, int] | None:
    """pos 处的 Layer III 帧: (码率 kbps, 帧长); 不是合法帧返回 None."""
    if pos + 4 > len(data) or data[pos] != 0xFF or (data[pos + 1] & 0xE0) != 0xE0:
        return None
    ver, layer = (data[pos + 1] >> 3) & 3, (data[pos + 1] >> 1) & 3
    bri, sri, pad = data[pos + 2] >> 4, (data[pos + 2] >> 2) & 3, (data[pos + 2] >> 1) & 1
    table = _BITRATES.get((ver, layer))
    if table is None or bri in (0, 15) or sri == 3:
        return None
    kbps, rate = table[bri], _SAMPLE_RATES[ver][sri]
    length = (144000 if ver == 3 else 72000) * kbps // rate + pad
    return kbps, length


def is_vbr_mp3(path: Path) -> bool:
    """首帧带 Xing / VBRI 头, 或各帧码率不一."""
    data = path.read_bytes()
    pos = _id3v2_end(data)
    while pos < len(data) - 4 and _frame(data, pos) is None:  # 标签后的填充
        pos += 1
    first = _frame(data, pos)
    if first is None:
        return False
    head = data[pos:pos + min(first[1], 48)]  # Xing / Info 在侧信息后 (偏移 13~36), VBRI 在偏移 36
    if b'Xing' in head or b'VBRI' in head:
        return True
    if b'Info' in head:  # LAME / ffmpeg 给 CBR 写的头帧, 码率不计
        pos += first[1]
    rates: set[int] = set()
    while (f := _frame(data, pos)) is not None:
        rates.add(f[0])
        pos += f[1]
    return len(rates) > 1


def _has_cover(path: Path) -> bool:
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=index',
                        '-of', 'csv=p=0', str(path)], capture_output=True, text=True, timeout=60)
    return bool(r.stdout.strip())


def _remux(src: Path, out: Path) -> None:
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-map', '0:a']
    if _has_cover(src):
        cmd += ['-map', '0:v', '-disposition:v', 'attached_pic']
    cmd += ['-c', 'copy', '-map_metadata', '0', '-f', 'mp4', '-movflags', '+faststart']
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + '.tmp')
    r = subprocess.run(cmd + [str(tmp)], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(r.stderr.strip() or f'ffmpeg 退出码 {r.returncode}')
    tmp.replace(out)


def seekable_audio(audio_path: Path, audio_hash: str) -> Path:
    """
    .agents/notes/implemented/feature/2026-12-09-music-vbr-mp3-remux.md
    播放列表该用的音频: VBR MP3 返回码流直拷的 MP4 (static/cdn/remux/...), 其余原样返回源文件.
    """
    if audio_path.suffix.lower() != '.mp3':
        return audio_path
    rel = audio_path.relative_to(PROJECT_ROOT).as_posix()
    cached = get_cache('remux', rel, audio_hash)
    vbr = cached['vbr'] if cached else is_vbr_mp3(audio_path)
    if not cached:
        set_cache('remux', rel, audio_hash, {'vbr': vbr})
    if not vbr:
        return audio_path
    out = REMUX_DIR / (rel + '.m4a')
    try:
        if not (cached and out.is_file()):
            _remux(audio_path, out)
            print(f"    └─ VBR MP3 → {out.relative_to(PROJECT_ROOT)} (码流直拷, 不重编码)")
    except Exception as e:
        print(f"    └─ [警告] VBR MP3 换容器失败, 用源文件: {e}")
        return audio_path
    _used.add(out)
    return out


def cleanup_unused() -> None:
    """删掉本次没用到的旧产物 (只在完整扫描后调用)."""
    if not REMUX_DIR.is_dir():
        return
    for f in sorted(REMUX_DIR.rglob('*'), reverse=True):
        if f.is_file() and f not in _used:
            f.unlink()
            print(f"[信息] 删除旧 VBR 换容器产物: {f.relative_to(PROJECT_ROOT)}")
        elif f.is_dir() and not any(f.iterdir()):
            f.rmdir()
