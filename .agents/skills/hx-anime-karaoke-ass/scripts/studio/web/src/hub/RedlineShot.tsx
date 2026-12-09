import { useState } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@hx/ui/ui/dialog';
import { shotUrl, type HubRedlineHit, type ShotMode } from './redlineApi';
import s from './RedlineBoard.module.css';

const fmt = (t: number) => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, '0')}`;
const LABEL: Record<ShotMode, string> = { used: '成品原样', banned: '换成黑名单色' };

/**
 * 一张真实渲染截帧 (定制版 libass 叠在 MV 帧上, 裁歌词带; 服务端 redline_shot.py).
 * 第一次要现场渲染几秒, 期间显示占位; 失败显示原因. 用户 2026-12-09 23:50 "你要真实地做 ASS 渲染才行".
 */
export function ShotImg({ h, mode, size, className }: { h: HubRedlineHit; mode: ShotMode; size?: 'full'; className?: string }) {
  const src = shotUrl(h, mode, size);
  const [state, setState] = useState<{ src: string; st: 'load' | 'ok' | 'err' }>({ src, st: 'load' });
  const st = state.src === src ? state.st : 'load';
  return (
    <span className={`${s.shot} ${className ?? ''}`} data-state={st} data-testid="hub-redline-shot" data-mode={mode}>
      {st === 'load' && <span className={s.shotWait}>真实渲染中…</span>}
      {st === 'err' && <span className={s.shotErr}>渲染失败, 打开图片地址看原因</span>}
      <img src={src} alt={`${h.song} ${h.line} ${LABEL[mode]}`} loading="lazy" decoding="async"
        onLoad={() => setState({ src, st: 'ok' })} onError={() => setState({ src, st: 'err' })} />
    </span>
  );
}

/** 点图放大: 同一刻的 成品原样 / 换成黑名单色 两张全宽并排 */
export function ShotLightbox({ h, onClose }: { h: HubRedlineHit | null; onClose: () => void }) {
  return (
    <Dialog open={!!h} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="max-h-[95vh] overflow-y-auto sm:max-w-[96vw]" data-testid="hub-redline-lightbox">
        <DialogHeader>
          <DialogTitle>{h ? `${h.song} · ${h.line} · ${fmt(h.shot_t ?? h.t0)}` : ''}</DialogTitle>
          <DialogDescription>{h ? `${h.lyric}  ·  真实 ASS 渲染 (与播放器同一个 libass), 左边成品原样, 右边只把这句的 ${h.used} 换成黑名单 ${h.banned}` : ''}</DialogDescription>
        </DialogHeader>
        {h && (
          <div className="grid gap-3 xl:grid-cols-2">
            {(['used', 'banned'] as const).map((m) => (
              <figure key={m} className="flex flex-col gap-1">
                <ShotImg h={h} mode={m} size="full" className={s.shotFull} />
                <figcaption className={s.cap}>
                  <i className={s.sw} style={{ background: m === 'used' ? h.used : h.banned }} />
                  {LABEL[m]} {m === 'used' ? h.used : `${h.banned} (${h.banned_name ?? '黑名单'})`}
                </figcaption>
              </figure>
            ))}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
