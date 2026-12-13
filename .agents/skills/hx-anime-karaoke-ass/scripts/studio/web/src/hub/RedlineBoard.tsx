import { Fragment, useCallback, useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';
import { Button } from '@hx/ui/ui/button';
import { Checkbox } from '@hx/ui/ui/checkbox';
import { Skeleton } from '@hx/ui/ui/skeleton';
import { PAGES } from '../lib/base';
import { hitKey, hubRedlineApi, type HubRedline, type HubRedlineHit, type HubRedlineKind } from './redlineApi';
import { BlacklistStrip, RedlineRow } from './RedlineRow';
import { ShotLightbox } from './RedlineShot';
import s from './RedlineBoard.module.css';

/** 首页红线数据: 进首页取一次, 之后每 10 s 轮询 (服务端按文件 mtime 缓存, 没改的歌不重扫) */
export function useHubRedline() {
  const [data, setData] = useState<HubRedline | null>(null);
  const [err, setErr] = useState('');
  const reload = useCallback(() => {
    if (PAGES) return;
    hubRedlineApi.get().then((d) => { setData(d); setErr(''); }).catch((e: unknown) => setErr(e instanceof Error ? e.message : String(e)));
  }, []);
  useEffect(() => {
    reload();
    if (PAGES) return undefined;
    const id = window.setInterval(reload, 10000);
    return () => window.clearInterval(id);
  }, [reload]);
  return { data, err, setData, setErr, reload };
}

const sel = 'h-8 rounded-md border bg-background px-2 text-xs';

/**
 * 首页红线总表: 全部歌的颜色黑名单命中一张表审 (用户 2026-12-09 23:25 "难道我还要一个一个点吗").
 * 默认只看待定; 可按歌 / 黑名单色筛, 按黑名单色分组; 勾选后批量豁免 / 改色, 也可逐行. 每首歌页面里的红线标签保留.
 * Agent Notes: .agents/notes/implemented/feature/2026-12-09-studio-hub-redline.md
 */
export default function RedlineBoard({ data, err, setData, setErr, q }: ReturnType<typeof useHubRedline> & { q: string }) {
  const [onlyOpen, setOnlyOpen] = useState(true);
  const [song, setSong] = useState('');
  const [color, setColor] = useState('');
  const [group, setGroup] = useState(false);
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  const [zoom, setZoom] = useState<HubRedlineHit | null>(null);

  const shown = useMemo(() => (data?.hits ?? []).filter((h) =>
    (!onlyOpen || !h.decision) && (!song || `${h.anime}/${h.song}` === song) && (!color || h.banned === color) &&
    (!q || `${h.anime} ${h.song} ${h.lyric}`.toLowerCase().includes(q))), [data, onlyOpen, song, color, q]);
  const groups = useMemo(() => {
    if (!group || !data) return [{ hex: '', hits: shown }];
    return data.banned.map((b) => ({ hex: b.hex, hits: shown.filter((h) => h.banned === b.hex) })).filter((g) => g.hits.length);
  }, [group, data, shown]);
  const chosen = shown.filter((h) => picked.has(hitKey(h)));
  const allOn = shown.length > 0 && chosen.length === shown.length;
  const songs = useMemo(() => [...new Set((data?.hits ?? []).map((h) => `${h.anime}/${h.song}`))], [data]);
  const count = useCallback((hex: string): [number, number] => {
    const hs = (data?.hits ?? []).filter((h) => h.banned === hex);
    return [hs.length, hs.filter((h) => !h.decision).length];
  }, [data]);

  const toggle = (hs: HubRedlineHit[], on: boolean) => setPicked((p) => {
    const n = new Set(p);
    hs.forEach((h) => (on ? n.add(hitKey(h)) : n.delete(hitKey(h))));
    return n;
  });
  const decide = (hs: HubRedlineHit[], d: HubRedlineKind) => {
    if (!hs.length) return;
    setBusy(true);
    hubRedlineApi.decide(hs, d).then((r) => {
      setData(r); setErr(''); setPicked(new Set());
      toast.success(`${hs.length} 条已${d === 'exempt' ? '豁免' : '标为改色'}, 写入 ${r.file}`);
    }).catch((e: unknown) => {
      const m = e instanceof Error ? e.message : String(e);
      setErr(m); toast.error(m);
    }).finally(() => setBusy(false));
  };

  if (!data) {
    return err ? <p className="py-10 text-center text-sm text-destructive">{err}</p>
      : <div className="flex flex-col gap-2">{Array.from({ length: 6 }, (_, i) => <Skeleton key={i} className="h-12 w-full" />)}</div>;
  }
  const decided = data.hits.length - data.undecided;
  return (
    <div className="flex flex-col gap-4" data-testid="hub-redline">
      <BlacklistStrip banned={data.banned} count={count} />
      {Object.keys(data.dup_titles).length > 0 && (
        <p className="text-xs text-amber-500">这些歌的 ASS Title 重名, 决定会互相串: {Object.values(data.dup_titles).map((v) => v.join(' = ')).join('; ')}</p>
      )}
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <label className="flex items-center gap-1.5"><Checkbox checked={onlyOpen} onCheckedChange={(v) => setOnlyOpen(v === true)} />只看待定</label>
        <select className={sel} value={song} onChange={(e) => setSong(e.target.value)} aria-label="按歌筛">
          <option value="">全部歌 ({songs.length})</option>
          {songs.map((x) => <option key={x} value={x}>{x}</option>)}
        </select>
        <select className={sel} value={color} onChange={(e) => setColor(e.target.value)} aria-label="按黑名单色筛">
          <option value="">全部黑名单色</option>
          {data.banned.map((b) => <option key={b.hex} value={b.hex}>{b.hex} {b.name}</option>)}
        </select>
        <label className="flex items-center gap-1.5"><Checkbox checked={group} onCheckedChange={(v) => setGroup(v === true)} />按黑名单色分组</label>
        <span className="flex-1" />
        <span className="text-muted-foreground">{data.hits.length} 条命中 · {data.undecided} 待定 · {decided} 已定 · 显示 {shown.length}</span>
        <Button type="button" size="sm" disabled={busy || !chosen.length} onClick={() => decide(chosen, 'exempt')} data-testid="hub-redline-bulk-exempt">
          全部豁免{chosen.length ? ` (${chosen.length})` : ''}
        </Button>
        <Button type="button" size="sm" variant="destructive" disabled={busy || !chosen.length} onClick={() => decide(chosen, 'recolor')} data-testid="hub-redline-bulk-recolor">
          全部改色{chosen.length ? ` (${chosen.length})` : ''}
        </Button>
      </div>
      {shown.length === 0 ? (
        <p className="py-12 text-center text-sm text-muted-foreground">{onlyOpen ? '没有待定的红线命中' : '没有匹配的命中'}</p>
      ) : (
        <div className="overflow-x-auto rounded-xl border bg-card">
          <table className={s.table}>
            <thead className="bg-muted text-muted-foreground">
              <tr>
                <th><Checkbox checked={allOn} onCheckedChange={(v) => toggle(shown, v === true)} aria-label="全选" data-testid="hub-redline-all" /></th>
                <th>歌曲</th><th>行</th><th>时间</th><th>真实渲染 (成品原样)</th><th>对比 (这句换成黑名单色)</th><th>ΔRGB</th><th>用户原话</th><th>决定</th>
              </tr>
            </thead>
            <tbody>
              {groups.map((g) => {
                const b = data.banned.find((x) => x.hex === g.hex);
                const gOn = g.hits.every((h) => picked.has(hitKey(h)));
                return (
                  <Fragment key={g.hex || 'all'}>
                    {b && (
                      <tr className={s.group}>
                        <td><Checkbox checked={gOn} onCheckedChange={(v) => toggle(g.hits, v === true)} aria-label={`选中 ${b.hex} 全部`} /></td>
                        <td colSpan={8}>
                          <span className="flex items-center gap-2">
                            <i className={s.sw} style={{ background: b.hex }} /><span className={s.mono}>{b.hex}</span>
                            <span className="text-muted-foreground">{b.name}</span>{b.quote && <span>「{b.quote}」</span>}
                            <span className="text-muted-foreground">{g.hits.length} 条</span>
                          </span>
                        </td>
                      </tr>
                    )}
                    {g.hits.map((h) => (
                      <RedlineRow key={hitKey(h)} h={h} sel={picked.has(hitKey(h))} busy={busy}
                        onSel={(on) => toggle([h], on)} onDecide={(x, d) => decide([x], d)} onZoom={setZoom} />
                    ))}
                  </Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      <p className="text-[11px] text-muted-foreground">决定写在 {data.file}, kfx_check K5 读它: 豁免的不再算失败, 改色的仍失败. 点时间在新标签页打开这首并跳到那一刻. 图是那一刻的真实 ASS 渲染 (与播放器同一个 libass) 叠在 MV 上, 点图放大并排对比.</p>
      <ShotLightbox h={zoom} onClose={() => setZoom(null)} />
    </div>
  );
}
