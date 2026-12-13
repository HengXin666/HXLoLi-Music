import { Checkbox } from '@hx/ui/ui/checkbox';
import { Button } from '@hx/ui/ui/button';
import type { HubBanned, HubRedlineHit, HubRedlineKind } from './redlineApi';
import { ShotImg } from './RedlineShot';
import s from './RedlineBoard.module.css';

export const fmtT = (t: number) => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, '0')}`;
const DECIDE: Record<HubRedlineKind, string> = { exempt: '已豁免', recolor: '要改色' };

/** 一条命中: 歌, 行, 时间 (点开这首并跳到那一刻), 那一刻的真实渲染 原样 / 换成黑名单色 (点图放大), ΔRGB, 用户原话, 决定 */
export function RedlineRow({ h, sel, busy, onSel, onDecide, onZoom }: {
  h: HubRedlineHit; sel: boolean; busy: boolean;
  onSel: (on: boolean) => void; onDecide: (h: HubRedlineHit, d: HubRedlineKind) => void; onZoom: (h: HubRedlineHit) => void;
}) {
  const state = h.decision?.decision;
  const at = `${h.url}#t=${h.t0.toFixed(2)}&tab=redline`;
  return (
    <tr className={s.row} data-state={state ?? 'open'} data-sel={sel || undefined} data-testid="hub-redline-row" data-line={h.line} data-song={h.song}>
      <td><Checkbox checked={sel} onCheckedChange={(v) => onSel(v === true)} aria-label={`选中 ${h.song} ${h.line}`} /></td>
      <td className="max-w-48">
        <a href={h.url} target="_blank" rel="noreferrer" className="block truncate font-medium hover:underline" title={`${h.anime} / ${h.song}`}>{h.song}</a>
        <span className="block truncate text-[11px] text-muted-foreground">{h.anime}{h.shared_title ? ' · Title 与别的歌重名' : ''}</span>
      </td>
      <td className={s.mono}>{h.line}</td>
      <td className={s.mono}>
        <a href={at} target="_blank" rel="noreferrer" className="text-sky-400 underline decoration-dotted underline-offset-2 hover:decoration-solid" title="打开这首并跳到这一刻">{fmtT(h.t0)}</a>
      </td>
      <td className={s.dark}>
        <button type="button" className={s.zoom} onClick={() => onZoom(h)} title={`${h.lyric} · 点开放大对比`}><ShotImg h={h} mode="used" /></button>
        <span className={s.cap}><i className={s.sw} style={{ background: h.used }} />用了 {h.used}{h.shot_t != null ? ` · 截于 ${fmtT(h.shot_t)}` : ''}</span>
      </td>
      <td className={s.dark}>
        <button type="button" className={s.zoom} onClick={() => onZoom(h)} title={`${h.lyric} · 点开放大对比`}><ShotImg h={h} mode="banned" /></button>
        <span className={s.cap}>
          <i className={s.sw} style={{ background: h.used }} />{h.used}
          <span>vs</span>
          <i className={s.sw} style={{ background: h.banned }} />黑名单 {h.banned}
        </span>
      </td>
      <td className={s.mono}>{h.dist}</td>
      <td className={s.quote}>
        {h.quote ? <span className="block">「{h.quote}」</span> : <span className="text-muted-foreground">{h.banned_name}</span>}
        <span className="block text-[11px] text-muted-foreground">{h.date ? `用户 ${h.date}${h.time ? ' ' + h.time : ''}` : ''}</span>
      </td>
      <td className="whitespace-nowrap">
        <span className={`mb-1 block text-[11px] ${state ? 'text-muted-foreground' : 'text-amber-500'}`}>
          {state ? `${DECIDE[state]} · ${h.decision!.at}` : '待定'}
        </span>
        <span className="flex gap-1">
          <Button type="button" size="xs" variant={state === 'exempt' ? 'default' : 'outline'} disabled={busy}
            onClick={() => onDecide(h, 'exempt')} data-testid="hub-redline-exempt">豁免</Button>
          <Button type="button" size="xs" variant={state === 'recolor' ? 'destructive' : 'outline'} disabled={busy}
            onClick={() => onDecide(h, 'recolor')} data-testid="hub-redline-recolor">改色</Button>
        </span>
      </td>
    </tr>
  );
}

/** 黑名单本身, 紧凑一行一色: 色块, 色值, 名字, 用户原话与日期, 这色在全部歌里的命中 / 待定数 */
export function BlacklistStrip({ banned, count }: { banned: HubBanned[]; count: (hex: string) => [number, number] }) {
  return (
    <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3" data-testid="hub-redline-banned">
      {banned.map((b) => {
        const [n, open] = count(b.hex);
        return (
          <div key={b.hex} className="flex items-center gap-2 rounded-lg border bg-card px-2 py-1.5">
            <i className={s.big} style={{ background: b.hex }} />
            <div className="min-w-0 text-xs">
              <div><b className={s.mono}>{b.hex}</b> <span className="text-muted-foreground">{b.name}</span></div>
              <div className="truncate" title={b.why}>{b.quote ? `「${b.quote}」` : b.why}</div>
              <div className="text-[11px] text-muted-foreground">
                {b.date ? `用户 ${b.date}${b.time ? ' ' + b.time : ''} · ` : ''}{n} 条命中{open ? ` · ${open} 待定` : ''}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
