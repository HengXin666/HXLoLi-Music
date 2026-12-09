import { clock } from './clock';

/*
 * 地址带 #t=<秒> 时 (首页红线总表点 "时间" 打开这首), 载入后跳到那一刻; 之后改 hash 也跳.
 * 音频还没设 src / 元数据没到时 seek 会被丢掉, 所以等 loadedmetadata 再跳一次 (没有音频的工程直接走手动时钟).
 * Agent Notes: .agents/notes/implemented/feature/2026-12-09-studio-hub-redline.md
 */
export function hashTime(h = location.hash): number | null {
  const m = h.match(/(?:^#|&)t=(\d+(?:\.\d+)?)/);
  return m ? parseFloat(m[1]) : null;
}

export function installHashSeek(): () => void {
  const a = clock.audio;
  const go = () => {
    const t = hashTime();
    if (t == null) return;
    clock.seek(t);
    if (!a.src || a.readyState < 1) a.addEventListener('loadedmetadata', () => clock.seek(t), { once: true });
  };
  go();
  window.addEventListener('hashchange', go);
  return () => window.removeEventListener('hashchange', go);
}
