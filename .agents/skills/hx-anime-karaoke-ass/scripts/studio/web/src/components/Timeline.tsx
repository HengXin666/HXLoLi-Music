import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { crisp, useHiDpiCanvas } from '../hooks/useHiDpiCanvas';
import { useSize } from '../hooks/useSize';
import { loopSelection, selectLine, setSelection } from '../lib/actions';
import type { Clip, Review } from '../lib/api';
import { clock } from '../lib/clock';
import { fmtTime, toast, useStore } from '../lib/store';
import { GROUP_NAME, REVIEW_KIND, hasEye } from '../lib/tracks';
import { drawStatic } from '../lib/timelineDraw';
import { HEAD_W, layoutRows, niceStep, type Row } from '../lib/timelineRows';
import { ChevronDown, ChevronRight, Eye, EyeOff, Lock, LockOpen } from 'lucide-react';
import s from './Timeline.module.css';

/**
 * 时间线 (plan 3.4 / 3.7): 三层 = 静态画布 (刻度/轨底/片段/波形/密度) + 动态画布 (播放头/选区/悬停/循环) + DOM 文字层.
 * 轨: 全曲缩略 | 刻度 | MV | 波形 | 节拍 | 字层组 JP RB CN | FX 组 0-8 | 卡片 | 密度 (out 面积 + 参考虚线).
 * 轨头: 眼 (显示) / S (独显) / 锁, 轨高可拖, 轨组可折叠. 眼/S 同时决定监视器里渲染哪些事件.
 * 高度分配见 layoutRows 上方注释: 展开/折叠不改时间线总高; FX 展开放不下时在时间线内纵向滚动 (自绘细条), 页面永不出滚动条.
 */
/*
 * Agent Notes: 轨头眼睛按钮只渲染给 hasEye() 的轨
 * .agents/notes/implemented/feature/2026-11-11-karaoke-studio-track-visibility.md
 */
export default function Timeline() {
  const wrap = useRef<HTMLDivElement>(null);
  const cvS = useRef<HTMLCanvasElement>(null);
  const cvD = useRef<HTMLCanvasElement>(null);
  const lane = useRef<HTMLDivElement>(null);
  const S = useHiDpiCanvas(cvS);
  const D = useHiDpiCanvas(cvD);
  const box = useSize(wrap);
  const lines = useStore((x) => x.lines);
  const out = useStore((x) => x.out);
  const ref = useStore((x) => x.ref);
  const peaks = useStore((x) => x.peaks);
  const edl = useStore((x) => x.edl);
  const clips = useStore((x) => x.clips);
  const beats = useStore((x) => x.beats);
  const dur = useStore((x) => x.duration);
  const view = useStore((x) => x.view);
  const vis = useStore((x) => x.vis);
  const syncErr = useStore((x) => x.syncErr);
  // 热更新失败的轨: 标注轨 <- review, MV 轨 <- edl. 轨头写 "(旧)"
  const staleOf = (id: string) => (id === 'review' ? syncErr.review : id === 'mv' ? syncErr.edl : undefined);
  const trackH = useStore((x) => x.trackH);
  const collapsed = useStore((x) => x.collapsed);
  const explain = useStore((x) => x.explain);
  const hoverLine = useStore((x) => x.hoverLine);
  const loop = useStore((x) => x.loop);
  const reviews = useStore((x) => x.reviews);
  const set = useStore((x) => x.set);
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null);

  const [fxScroll, setFxScroll] = useState(0);
  const { rows, win } = useMemo(() => layoutRows(S.h || box.h, trackH, collapsed, fxScroll), [S.h, box.h, trackH, collapsed, fxScroll]);
  const winRef = useRef(win);
  winRef.current = win;
  const scrollFx = useCallback((d: number) => { const w = winRef.current; if (w) setFxScroll(Math.max(0, Math.min(w.max, w.scroll + d))); }, []);
  const R = useMemo(() => Object.fromEntries(rows.map((r) => [r.id, r])), [rows]);
  const byTrack = useMemo(() => {
    const m: Record<string, Clip[]> = {};
    for (const c of clips) (m[c.track] ||= []).push(c);
    return m;
  }, [clips]);
  const rowClips = useCallback((r: Row): Clip[] => (r.members ? r.members.flatMap((id) => byTrack[id] || []) : byTrack[r.id] || []), [byTrack]);
  const lineIdx = useMemo(() => new Map(lines.map((l, i) => [l.name, i])), [lines]);

  const W = S.w;
  const x2t = useCallback((x: number) => view.v0 + (x / Math.max(1, W)) * (view.v1 - view.v0), [view, W]);
  const t2x = useCallback((t: number) => ((t - view.v0) / (view.v1 - view.v0)) * W, [view, W]);

  // ---- 静态层
  useEffect(() => {
    const c = cvS.current;
    if (!c || !S.w) return;
    drawStatic(c.getContext('2d')!, { S, rows, R, lines, out, ref, peaks, edl, beats, vis, rowClips, dur, view, t2x, x2t, reviews });
  }, [S, rows, R, lines, out, ref, peaks, edl, beats, vis, rowClips, dur, view, t2x, x2t, reviews]);

  // ---- 动态层: 选区 (涉及轨加亮) + 浏览悬停句 + 循环区 + 播放头 + 悬停线
  const drawDyn = useCallback((t: number) => {
    const c = cvD.current;
    if (!c || !D.w) return;
    const g = c.getContext('2d')!;
    const { dpr } = D;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, D.w, D.h);
    const st = useStore.getState();
    const top = R.ruler ? R.ruler.y + R.ruler.h : 0;
    for (const it of st.explain || []) {
      const a = t2x(it.t0), b = t2x(it.t1);
      g.fillStyle = 'rgba(110,168,255,0.12)';
      g.fillRect(a, top, Math.max(1, b - a), D.h - top);
      g.fillStyle = 'rgba(110,168,255,0.35)';
      for (const r of rows) {
        const ids = r.members ?? [r.id];
        if (ids.some((id) => (it.counts[id] ?? 0) > 0)) g.fillRect(a, r.y, Math.max(1, b - a), r.h);
      }
      g.strokeStyle = '#6ea8ff';
      g.lineWidth = 1 / dpr;
      g.strokeRect(crisp(a, dpr), top + 0.5, Math.max(1, b - a), D.h - top - 1);
    }
    if (st.hoverLine != null && st.lines[st.hoverLine]) {
      const L = st.lines[st.hoverLine];
      const a = t2x(L.t[0]), b = t2x(L.t[1]);
      g.fillStyle = 'rgba(240,184,90,0.16)';
      g.fillRect(a, top, Math.max(1, b - a), D.h - top);
      g.fillStyle = '#f0b85a';
      g.fillRect(a, top, Math.max(1, b - a), 2);
    }
    if (st.loop && R.ruler) {
      g.fillStyle = 'rgba(89,195,138,0.8)';
      g.fillRect(t2x(st.loop.t0), R.ruler.y + 1, Math.max(2, t2x(st.loop.t1) - t2x(st.loop.t0)), 4);
    }
    if (st.hover != null) {
      g.fillStyle = 'rgba(255,255,255,0.25)';
      g.fillRect(crisp(t2x(st.hover), dpr) - 0.5 / dpr, 0, 1 / dpr, D.h);
    }
    const x = crisp(t2x(t), dpr);
    g.fillStyle = '#ff5d5d';
    g.fillRect(x - 0.5 / dpr, 0, Math.max(1, Math.round(dpr)) / dpr, D.h);
    const full = dur || 1;
    if (R.overview) g.fillRect(crisp((t / full) * D.w, dpr) - 0.5 / dpr, R.overview.y, 1 / dpr, R.overview.h);
  }, [D, t2x, dur, R, rows]);
  useEffect(() => clock.subscribe(drawDyn), [drawDyn]);
  useEffect(() => { drawDyn(clock.t()); }, [drawDyn, explain, hoverLine, loop]);
  useEffect(() => useStore.subscribe((st, pv) => { if (st.hover !== pv.hover) drawDyn(clock.t()); }), [drawDyn]);

  // 播放时跟随: 播放头出视野则翻页
  useEffect(() => clock.subscribe((t) => {
    const v = useStore.getState().view;
    if (clock.playing && (t > v.v1 || t < v.v0)) {
      const w = v.v1 - v.v0;
      set({ view: { v0: Math.max(0, t - w * 0.1), v1: Math.max(0, t - w * 0.1) + w } });
    }
  }), [set]);

  // ---- 交互
  const clampView = useCallback((v0: number, v1: number) => {
    const full = dur || 1;
    let w = Math.max(0.5, Math.min(full, v1 - v0));
    let a = Math.max(0, Math.min(full - w, v0));
    if (!Number.isFinite(a)) { a = 0; w = full; }
    return { v0: a, v1: a + w };
  }, [dur]);
  useEffect(() => {
    const el = lane.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const v = useStore.getState().view;
      const rect = el.getBoundingClientRect();
      // Alt+滚轮 在 FX 滚动窗口里 = 纵向滚动 FX (轨头列上普通滚轮也是)
      const w = winRef.current;
      const yy = e.clientY - rect.top;
      if (e.altKey && w && yy >= w.y && yy < w.y + w.h) { scrollFx(e.deltaY); return; }
      const tAt = v.v0 + ((e.clientX - rect.left) / rect.width) * (v.v1 - v.v0);
      // 普通滚轮 = 以指针处为中心缩放; Shift+滚轮 或 触控板横向 = 平移 (Ctrl+滚轮同样缩放, 兼容老习惯)
      const pan = e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY);
      if (!pan) {
        const k = Math.exp(e.deltaY * 0.0015);
        set({ view: clampView(tAt - (tAt - v.v0) * k, tAt + (v.v1 - tAt) * k) });
      } else {
        const dd = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
        const d = (dd / rect.width) * (v.v1 - v.v0);
        set({ view: clampView(v.v0 + d, v.v1 + d) });
      }
    };
    el.addEventListener('wheel', onWheel, { passive: false });
    return () => el.removeEventListener('wheel', onWheel);
  }, [clampView, set, scrollFx]);

  const rowAt = (y: number) => rows.find((r) => y >= r.y && y < r.y + r.h);
  const clipAt = (r: Row | undefined, t: number): Clip | null => {
    if (!r || !(r.def?.filter || r.members)) return null;
    const cs = rowClips(r).filter((c) => t >= c.t0 && t <= c.t1);
    return cs.sort((a, b) => (a.t1 - a.t0) - (b.t1 - b.t0))[0] ?? null;
  };
  const lockedRow = (r: Row | undefined) => !!r && !r.members && !!vis[r.id]?.lock;

  const onDown = (e: React.PointerEvent) => {
    if (e.button !== 0) return;
    const el = lane.current!;
    const rect = el.getBoundingClientRect();
    const y = e.clientY - rect.top;
    const rvHit = reviewAt(rowAt(y), x2t(e.clientX - rect.left), y);
    if (rvHit) { selectReview(rvHit); return; }
    const full = dur || 1;
    const inOv = y < R.overview.y + R.overview.h;
    const at = (cx: number) => {
      const x = cx - rect.left;
      if (inOv) {
        const v = useStore.getState().view;
        const w = v.v1 - v.v0;
        const c = (x / rect.width) * full;
        set({ view: clampView(c - w / 2, c + w / 2) });
      } else clock.seek(x2t(x));
    };
    el.setPointerCapture(e.pointerId);
    at(e.clientX);
    const mv = (m: PointerEvent) => at(m.clientX);
    const up = () => { el.removeEventListener('pointermove', mv); el.removeEventListener('pointerup', up); };
    el.addEventListener('pointermove', mv);
    el.addEventListener('pointerup', up);
  };
  const onMove = (e: React.PointerEvent) => {
    const rect = lane.current!.getBoundingClientRect();
    const t = x2t(e.clientX - rect.left);
    set({ hover: t });
    const r = rowAt(e.clientY - rect.top);
    const rvh = reviewAt(r, t, e.clientY - rect.top);
    if (rvh) { setTip({ x: e.clientX - rect.left + 12, y: e.clientY - rect.top + 12, text: reviewText(rvh) }); return; }
    const cl = clipAt(r, t);
    if (cl) {
      const fns = cl.fns.filter(([f]) => f !== '?').map(([f, n]) => `${f.includes(':') ? f.split(':').slice(1).join(':') : f}×${n}`).join(', ');
      setTip({ x: e.clientX - rect.left + 12, y: e.clientY - rect.top + 12, text: `${cl.unit} · ${cl.track} · ${cl.n} 条 · 层 ${cl.layers.join(',')}${fns ? ` · ${fns}` : ''}` });
    } else setTip(null);
  };
  const reviewAt = (r: Row | undefined, t: number, y: number): Review | null => {
    if (!r || r.id !== 'review') return null;
    const tol = ((view.v1 - view.v0) / Math.max(1, W)) * 3; // 3px 容差, 窄标注也点得中
    const hit = reviews.filter((it) => t >= it.t0 - tol && t <= it.t1 + tol);
    // 标注轨按类型分上下四格 (与绘制同口径): 优先取指针所在那一格的类型, 那一格没有才退回同一时刻的其它标注
    const lh = Math.max(2, (r.h - 2) / 4);
    const kind = (['bad', 'good', 'redo', 'note'] as const)[Math.max(0, Math.min(3, Math.floor((y - r.y - 1) / lh)))];
    const byLen = (a: Review, b: Review) => (a.t1 - a.t0) - (b.t1 - b.t0);
    return hit.filter((it) => it.kind === kind).sort(byLen)[0] ?? hit.sort(byLen)[0] ?? null;
  };
  const reviewText = (it: Review) => {
    const n = it.sel.reduce((a, sr) => a + sr.to - sr.from + 1, 0);
    const where = it.sel.map((sr) => `L${String(sr.line).padStart(2, '0')}`).filter((v, i, a) => a.indexOf(v) === i).join('-');
    const body = [it.tags.join(' / '), it.text].filter(Boolean).join(' · ');
    return `${REVIEW_KIND[it.kind]?.cn ?? it.kind} · ${where} ${n} 字 · ${it.t0.toFixed(2)}-${it.t1.toFixed(2)}s${body ? ` · ${body}` : ''}`;
  };
  const selectReview = (it: Review) => {
    const st = useStore.getState();
    const li = new Map(st.lines.map((l, i) => [l.line ?? i, i]));
    const rs: [number, number][] = [];
    for (const sr of it.sel) { const i = li.get(sr.line); if (i != null) rs.push([st.ix.start[i] + sr.from, st.ix.start[i] + sr.to]); }
    if (rs.length) setSelection(rs, rs[0][0], rs[0][0]);
    clock.seek(it.t0 + 0.001);
  };
  const lineOfClip = (cl: Clip | null) => (cl ? lineIdx.get(cl.unit) : undefined);
  const onDbl = (e: React.MouseEvent) => {
    const rect = lane.current!.getBoundingClientRect();
    const r = rowAt(e.clientY - rect.top);
    if (lockedRow(r)) { toast('轨已锁定'); return; }
    const li = lineOfClip(clipAt(r, x2t(e.clientX - rect.left)));
    if (li == null) return;
    selectLine(li);
    loopSelection(1);
  };
  const onCtx = (e: React.MouseEvent) => {
    e.preventDefault();
    const rect = lane.current!.getBoundingClientRect();
    const r = rowAt(e.clientY - rect.top);
    if (lockedRow(r)) { toast('轨已锁定, 不能在锁定轨上选取'); return; }
    const t = x2t(e.clientX - rect.left);
    let li = lineOfClip(clipAt(r, t));
    if (li == null) { const l = lines.findIndex((L) => t >= L.t[0] && t < L.t[1]); if (l >= 0 && r && (r.def?.filter || r.members)) li = l; }
    if (li != null) selectLine(li);
    set({ menu: { x: e.clientX, y: e.clientY, source: 'timeline' } });
  };

  // ---- 轨头
  const toggle = (id: string, k: 'eye' | 'solo' | 'lock', ids?: string[]) => {
    const v = { ...useStore.getState().vis };
    const list = ids ?? [id];
    const on = !list.every((x) => v[x]?.[k]);
    if (k === 'eye' && ids) for (const x of list) v[x] = { ...v[x], eye: !list.every((y) => v[y]?.eye) };
    else for (const x of list) v[x] = { ...v[x], [k]: on };
    set({ vis: v });
  };
  const startResize = (e: React.PointerEvent, r: Row) => {
    e.stopPropagation();
    e.preventDefault();
    const el = e.currentTarget as HTMLElement;
    el.setPointerCapture(e.pointerId);
    const y0 = e.clientY, h0 = r.h;
    const min = r.def?.min ?? 10;
    const mv = (m: PointerEvent) => set({ trackH: { ...useStore.getState().trackH, [r.id]: Math.max(min, Math.min(160, Math.round(h0 + m.clientY - y0))) } });
    const up = () => { el.removeEventListener('pointermove', mv); el.removeEventListener('pointerup', up); };
    el.addEventListener('pointermove', mv);
    el.addEventListener('pointerup', up);
  };

  // ---- DOM 文字层
  const ticks = useMemo(() => {
    if (!W) return [];
    const st = niceStep((view.v1 - view.v0) / W);
    const r: { x: number; s: string }[] = [];
    for (let t = Math.ceil(view.v0 / st) * st; t <= view.v1; t += st) r.push({ x: t2x(t), s: fmtTime(t, st < 1) });
    return r;
  }, [view, W, t2x]);
  const labels = useMemo(() => {
    const out: { key: string; x: number; y: number; w: number; text: string }[] = [];
    for (const r of rows) {
      if (!r.def?.filter || r.members || (r.vh ?? r.h) < 13 || r.h <= 0) continue; // 折叠组行里 9 层叠在一起, 不画逐段文字 (会互相压)
      for (const cl of rowClips(r)) {
        const a = t2x(cl.t0), b = t2x(cl.t1);
        if (b - a < 30 || b < 0 || a > W) continue;
        const ly = r.vy != null ? r.vy + ((r.vh ?? r.h) - 12) / 2 : r.y + (r.h - 12) / 2;
        if (r.vy != null && (ly < r.y || ly + 12 > r.y + r.h)) continue; // 窗口边缘露不全的字不画
        out.push({ key: `${r.id}${cl.track}${cl.unit}`, x: Math.max(0, a) + 3, y: ly, w: b - Math.max(0, a) - 5, text: b - a > 70 ? `${cl.unit} ${cl.n}` : cl.unit });
      }
    }
    return out;
  }, [rows, rowClips, t2x, W]);

  const groupSpans = useMemo(() => {
    const g: { group: 'text' | 'fx'; y: number; h: number; collapsed: boolean; auto: boolean }[] = [];
    for (const grp of ['text', 'fx'] as const) {
      const rs = rows.filter((r) => r.group === grp);
      if (!rs.length) continue;
      g.push({ group: grp, y: rs[0].y, h: rs[rs.length - 1].y + rs[rs.length - 1].h - rs[0].y, collapsed: !!rs[0].members, auto: !!rs[0].auto });
    }
    return g;
  }, [rows]);

  return (
    <section className={s.tl} ref={wrap} data-testid="timeline" data-hover-line={hoverLine ?? ''}
      data-sel={explain ? JSON.stringify(explain.map((it) => [it.t0, it.t1, Object.keys(it.counts)])) : ''}
      data-view={`${view.v0.toFixed(3)},${view.v1.toFixed(3)}`}
      data-rows={rows.map((r) => `${r.id}:${r.y}:${r.h}`).join(' ')}
      data-fxwin={win ? `${win.y}:${win.h}:${win.content}:${win.scroll}` : ''}
      data-fxrows={rows.filter((r) => r.group === 'fx' && !r.members).map((r) => `${r.id}:${r.vh ?? r.h}`).join(' ')}>
      <div className={s.heads} style={{ width: HEAD_W }} data-testid="tl-heads">
        {groupSpans.map((gs) => (
          <button key={gs.group} className={s.grp} style={{ top: gs.y, height: gs.h }} data-testid={`group-${gs.group}`}
            data-collapsed={gs.collapsed || undefined} title={`${GROUP_NAME[gs.group]}: ${gs.collapsed ? '展开' : '折叠'}${gs.auto ? ' (高度不够, 已自动折叠)' : ''}`}
            onClick={() => set({ collapsed: { ...collapsed, [gs.group]: !gs.collapsed } })}>{gs.collapsed ? <ChevronRight size={11} aria-hidden /> : <ChevronDown size={11} aria-hidden />}</button>
        ))}
        {(() => {
          const head = (r: Row, top: number, h: number) => {
          const ids = r.members ?? [r.id];
          const eye = ids.every((x) => vis[x]?.eye ?? true);
          const solo = ids.every((x) => vis[x]?.solo);
          const lock = ids.every((x) => vis[x]?.lock);
          const filt = !!(r.def?.filter || r.members);
          const small = h < 13;
          return (
            <div key={r.id} className={s.head} style={{ top, height: h, paddingLeft: r.group ? 16 : 8 }} data-track={r.id} data-small={small || undefined}>
              {r.members
                ? <span className={s.hname} data-testid={`group-head-${r.group}`} style={{ cursor: 'pointer' }} title={`${GROUP_NAME[r.group!]}: 点击展开${r.auto ? ' (高度不够, 已自动折叠)' : ''}`}
                    onClick={() => set({ collapsed: { ...collapsed, [r.group!]: false } })}><ChevronRight size={10} aria-hidden style={{ verticalAlign: -1 }} /> {r.group === 'fx' ? 'FX 0-8' : '字层'}</span>
                : <span className={s.hname} data-stale={staleOf(r.id) ? 'y' : undefined}
                    title={staleOf(r.id) ? `${r.def?.title ?? r.name}\n刷新失败, 显示的是上一次成功的版本: ${staleOf(r.id)}` : r.def?.title ?? r.name}>
                    {r.name}{staleOf(r.id) ? ' (旧)' : ''}</span>}
              {r.id !== 'overview' && (
                <span className={s.btns}>
                  {(filt || hasEye(r.def)) && <button data-act="eye" aria-pressed={eye} className={s.hb} title={r.id === 'mv' ? '显示视频 (关掉则监视器只画字幕)' : '显示'} onClick={() => toggle(r.id, 'eye', r.members)}>{eye ? <Eye size={12} aria-hidden /> : <EyeOff size={12} aria-hidden />}</button>}
                  {filt && <button data-act="solo" aria-pressed={solo} className={s.hb} data-on={solo || undefined} title="独显 (只在监视器渲染独显轨)" onClick={() => toggle(r.id, 'solo', r.members)}>S</button>}
                  {filt && <button data-act="lock" aria-pressed={lock} className={s.hb} data-on={lock || undefined} title="锁 (锁定轨上不能选取/右键)" onClick={() => toggle(r.id, 'lock', r.members)}>{lock ? <Lock size={11} aria-hidden /> : <LockOpen size={11} aria-hidden />}</button>}
                </span>
              )}
              {!r.def?.fixed && r.id !== 'density' && <div className={s.rz} data-testid={`resize-${r.id}`} onPointerDown={(e) => startResize(e, r)} />}
            </div>
          );
          };
          const normal = rows.filter((r) => r.name && r.vy == null).map((r) => head(r, r.y, r.h));
          if (!win) return normal;
          return [...normal,
            <div key="fxwin" className={s.fxwin} style={{ top: win.y, height: win.h }} data-testid="fx-win-heads"
              onWheel={(e) => scrollFx(e.deltaY)}>
              {rows.filter((r) => r.vy != null).map((r) => head(r, r.vy! - win.y, r.vh ?? r.h))}
            </div>];
        })()}
      </div>
      <div className={s.lane} ref={lane} onPointerDown={onDown} onPointerMove={onMove} onDoubleClick={onDbl} onContextMenu={onCtx}
        onPointerLeave={() => { set({ hover: null }); setTip(null); }}>
        <canvas ref={cvS} className={s.cv} data-hidpi="timeline-static" />
        <canvas ref={cvD} className={s.cv} data-hidpi="timeline-dynamic" />
        <div className={s.text}>
          {R.ruler && ticks.map((k) => <span key={k.s + k.x} className={s.tick} style={{ left: k.x + 3, top: R.ruler.y + 2 }}>{k.s}</span>)}
          {rows.filter((r) => r.members).map((r) => (
            <button key={r.id} className={s.gpill} data-testid={`group-pill-${r.group}`} style={{ top: r.y + 1, height: r.h - 2 }}
              onPointerDown={(e) => e.stopPropagation()} onDoubleClick={(e) => e.stopPropagation()} onContextMenu={(e) => e.stopPropagation()}
              onClick={() => set({ collapsed: { ...collapsed, [r.group!]: false } })}><ChevronRight size={10} aria-hidden style={{ verticalAlign: -1 }} /> {GROUP_NAME[r.group!]}{r.auto ? ' · 高度不够已自动折叠' : ''} · 点击展开</button>
          ))}
          {win && win.max > 0 && (
            <div className={s.vbar} data-testid="fx-vbar" style={{ top: win.y + (win.scroll / win.content) * win.h, height: Math.max(16, (win.h * win.h) / win.content) }}
              onPointerDown={(e) => {
                e.stopPropagation();
                const el = e.currentTarget; el.setPointerCapture(e.pointerId);
                const y0 = e.clientY, s0 = win.scroll, k = win.content / win.h;
                const mv = (m: PointerEvent) => setFxScroll(Math.max(0, Math.min(win.max, s0 + (m.clientY - y0) * k)));
                const up = () => { el.removeEventListener('pointermove', mv); el.removeEventListener('pointerup', up); };
                el.addEventListener('pointermove', mv); el.addEventListener('pointerup', up);
              }} />
          )}
          {R.density && (
            <div className={s.legend} style={{ top: R.density.y + 2, left: 'auto', right: 8 }}>
              <i className={s.lo} /> out <i className={s.lr} /> 参考
            </div>
          )}
          {labels.map((l) => <span key={l.key} className={s.lab} style={{ left: l.x, top: l.y, maxWidth: l.w }}>{l.text}</span>)}
          {tip && <div className={s.tip} data-testid="clip-tip" style={{ left: Math.min(tip.x, W - 280), top: Math.min(tip.y, (S.h || 200) - 24) }}>{tip.text}</div>}
        </div>
      </div>
    </section>
  );
}
