import { useCallback, useEffect, useState } from 'react';
import { redlineApi, type Redline, type RedlineDecisionKind, type RedlineHit } from '../lib/api';
import { PAGES } from '../lib/base';
import { clock } from '../lib/clock';
import { useStore } from '../lib/store';
import s from './RedlinePanel.module.css';

const fmt = (t: number) => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, '0')}`;
const DECIDE: Record<RedlineDecisionKind, string> = { exempt: '豁免', recolor: '改色' };

/** 红线数据: out.ass 换了 (assRev) 或决定文件变了 (hx-redline) 就重取; App 拿它算标签上的待定数 */
export function useRedline() {
  const rev = useStore((x) => x.assRev);
  const [data, setData] = useState<Redline | null>(null);
  const [err, setErr] = useState('');
  const reload = useCallback(() => {
    if (PAGES) return;
    redlineApi.get().then((d) => { setData(d); setErr(''); }).catch((e: unknown) => setErr(String(e instanceof Error ? e.message : e)));
  }, []);
  useEffect(() => { reload(); }, [reload, rev]);
  useEffect(() => {
    window.addEventListener('hx-redline', reload);
    return () => window.removeEventListener('hx-redline', reload);
  }, [reload]);
  return { data, err, setData, setErr };
}

export const undecided = (d: Redline | null) => (d ? d.hits.filter((h) => !h.decision).length : 0);

function Hit({ h, busy, onDecide }: { h: RedlineHit; busy: boolean; onDecide: (h: RedlineHit, d: RedlineDecisionKind) => void }) {
  const text = h.lyric || h.text;
  const state = h.decision?.decision;
  return (
    <li className={s.hit} data-state={state ?? 'open'} data-testid="redline-hit" data-line={h.line}
      onClick={() => clock.seek(h.t0)} title="点击跳到这一刻">
      <div className={s.hhead}>
        <span className={s.key}>{h.line}</span>
        <span className={s.dim}>{fmt(h.t0)}</span>
        <span className={s.dim}>ΔRGB {h.dist}</span>
        <span className={s.grow} />
        <span className={s.state}>{state ? `已${DECIDE[state]} · ${h.decision!.at}` : '待定'}</span>
      </div>
      <div className={s.cmp}>
        <div className={s.side}>
          <div className={s.lyric} style={{ color: h.used }}>{text}</div>
          <div className={s.cap}><i className={s.sw} style={{ background: h.used }} />用了 {h.used}</div>
        </div>
        <div className={s.side}>
          <div className={s.lyric} style={{ color: h.banned }}>{text}</div>
          <div className={s.cap}><i className={s.sw} style={{ background: h.banned }} />黑名单 {h.banned}</div>
        </div>
      </div>
      <div className={s.btns} onClick={(e) => e.stopPropagation()}>
        {(['exempt', 'recolor'] as const).map((d) => (
          <button key={d} className={s.btn} data-kind={d} data-on={state === d || undefined} disabled={busy}
            onClick={() => onDecide(h, d)} data-testid={`redline-${d}`}>
            {d === 'exempt' ? '豁免 (保留)' : '改色 (要重配)'}
          </button>
        ))}
      </div>
    </li>
  );
}

/**
 * 红线面板: 上面是 K5 颜色黑名单 (色块, 色值, 用户原话与时间), 下面是这首成品里离黑名单色 <= 16 的歌词填色.
 * 每条命中把同一句歌词用 "用了的色" 和 "黑名单色" 并排画在深底上; 点行跳到那一刻, 豁免 / 改色 写进门禁读的决定文件
 * Agent Notes: .agents/notes/implemented/feature/2026-12-09-studio-redline-panel.md
 */
export default function RedlinePanel({ data, err, setData, setErr }: ReturnType<typeof useRedline>) {
  const [busy, setBusy] = useState(false);
  const decide = (h: RedlineHit, d: RedlineDecisionKind) => {
    setBusy(true);
    redlineApi.decide(h, d).then((r) => { setData(r); setErr(''); })
      .catch((e: unknown) => setErr(String(e instanceof Error ? e.message : e)))
      .finally(() => setBusy(false));
  };
  const open = undecided(data);
  return (
    <div className={s.panel} data-testid="redline-panel">
      <div className={s.head}>
        <span>颜色黑名单</span>
        <span className={s.grow} />
        {data && <span className={s.dim}>{data.hits.length} 条命中 · {open} 条待定</span>}
      </div>
      <div className={s.body} data-scroll-ok>
        {err && <div className={s.err}>{err}</div>}
        {!data && !err && <div className={s.dim}>读取中…</div>}
        {data && (
          <>
            <ul className={s.list}>
              {data.banned.map((b) => (
                <li key={b.hex} className={s.ban} data-testid="redline-banned">
                  <i className={s.big} style={{ background: b.hex }} />
                  <div className={s.bmeta}>
                    <div><b className={s.hex}>{b.hex}</b> <span className={s.dim}>{b.name}</span></div>
                    {b.quote && <div className={s.quote}>「{b.quote}」</div>}
                    <div className={s.dim}>{b.date ? `用户 ${b.date}${b.time ? ' ' + b.time : ''}` : b.why}</div>
                  </div>
                </li>
              ))}
            </ul>
            <div className={s.sec}>这首的命中</div>
            {data.hits.length === 0 ? <div className={s.dim}>这首没有歌词填色落在黑名单上</div> : (
              <ul className={s.list}>
                {data.hits.map((h) => <Hit key={`${h.line} ${h.used}`} h={h} busy={busy} onDecide={decide} />)}
              </ul>
            )}
            {data.file && <div className={s.foot}>决定写在 {data.file}, kfx_check K5 读它: 豁免的不再算失败</div>}
          </>
        )}
      </div>
    </div>
  );
}
