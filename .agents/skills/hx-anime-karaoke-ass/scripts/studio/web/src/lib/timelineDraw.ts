import { crisp, type CanvasSize } from '../hooks/useHiDpiCanvas';
import type { Beats, Clip, Edl, LyricLine, Peaks, ProfileRes, Review } from './api';
import type { View } from './store';
import { REVIEW_KIND, visible, type VisMap } from './tracks';
import { ROLE, TRACK_COLOR, niceStep, type Row } from './timelineRows';

/*
 * 时间线静态层 (刻度 / 轨底 / 片段 / 波形 / 节拍 / 标注 / 密度) 的绘制. 只读入参, 不碰 store, 从 Timeline.tsx 拆出.
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
export interface StaticArgs {
  S: CanvasSize;
  rows: Row[];
  R: Record<string, Row>;
  lines: LyricLine[];
  out: ProfileRes | null;
  ref: ProfileRes | null;
  peaks: Peaks | null;
  edl: Edl | null;
  beats: Beats | null;
  vis: VisMap;
  rowClips: (r: Row) => Clip[];
  dur: number;
  view: View;
  t2x: (t: number) => number;
  x2t: (x: number) => number;
  reviews: Review[];
}

export function drawStatic(g: CanvasRenderingContext2D, a: StaticArgs) {
  const { S, rows, R, lines, out, ref, peaks, edl, beats, vis, rowClips, dur, view, t2x, x2t, reviews } = a;
    const { dpr } = S;
    const px = (v: number) => Math.round(v * dpr) / dpr;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, S.w, S.h);
    rows.forEach((tr, i) => {
      if (tr.h <= 0) return;
      g.fillStyle = i % 2 ? '#14161b' : '#171a20';
      g.fillRect(0, tr.y, S.w, tr.h);
      g.fillStyle = '#262a33';
      g.fillRect(0, Math.round((tr.y + tr.h) * dpr - 1) / dpr, S.w, 1 / dpr);
    });
    const full = dur || 1;
    const dim = (id: string) => { g.globalAlpha = (vis[id]?.eye ?? true) ? 1 : 0.18; };
    // 全曲缩略条 + 视野框
    const ov = R.overview;
    for (const l of lines) {
      g.fillStyle = ROLE[l.role ?? 'rest'] ?? '#5b6474';
      g.fillRect((l.t[0] / full) * S.w, ov.y + 3, Math.max(1, ((l.t[1] - l.t[0]) / full) * S.w), ov.h - 6);
    }
    g.strokeStyle = '#6ea8ff';
    g.lineWidth = 1 / dpr;
    g.strokeRect(crisp((view.v0 / full) * S.w, dpr), crisp(ov.y + 1, dpr), Math.max(2, ((view.v1 - view.v0) / full) * S.w - 1 / dpr), ov.h - 2);
    // 刻度
    const ru = R.ruler;
    const st = niceStep((view.v1 - view.v0) / S.w);
    g.fillStyle = '#4a5160';
    for (let t = Math.ceil(view.v0 / st) * st; t <= view.v1; t += st) {
      const x = crisp(t2x(t), dpr);
      g.fillRect(x - 0.5 / dpr, ru.y + ru.h - 8, 1 / dpr, 8);
      for (let k = 1; k < 4; k++) g.fillRect(crisp(t2x(t + (st * k) / 4), dpr) - 0.5 / dpr, ru.y + ru.h - 4, 1 / dpr, 4);
    }
    // MV
    if (R.mv) {
      dim('mv');
      const mv = R.mv;
      for (const sg of edl?.segments ?? []) {
        const a = t2x(sg.t0), b = t2x(sg.t1 ?? Math.min(full, sg.t0 + 87));
        g.fillStyle = sg.kind === 'orig' ? '#3b7a5a' : sg.kind === 'reuse' ? '#7a6a3b' : '#4a4f5c';
        g.fillRect(px(a), mv.y + 2, Math.max(1, px(b - a)), mv.h - 4);
      }
      g.globalAlpha = 1;
    }
    // 波形
    const wv = R.wave;
    if (wv && peaks && peaks.peaks.length) {
      g.globalAlpha = 1; // wave 没有眼睛 (对画面无作用), 旧 localStorage 里的 eye:false 也不许把它变暗
      const mid = wv.y + wv.h / 2;
      g.fillStyle = '#4f7fb8';
      const pw = 1 / dpr;
      for (let x = 0; x < S.w; x += pw) {
        const i0 = Math.max(0, Math.floor(x2t(x) * peaks.rate));
        const i1 = Math.min(peaks.peaks.length, Math.max(i0 + 1, Math.ceil(x2t(x + pw) * peaks.rate)));
        let m = 0;
        for (let i = i0; i < i1; i++) if (peaks.peaks[i] > m) m = peaks.peaks[i];
        const hh = m * (wv.h / 2 - 2);
        if (hh > 0) g.fillRect(x, mid - hh, pw, hh * 2);
      }
      g.globalAlpha = 1;
    }
    // 节拍: 拍线 (每 4 拍一小节加粗) + 起音点 (强度 -> 透明度)
    const bt = R.beat;
    if (bt && beats) {
      g.globalAlpha = 1; // beat 没有眼睛 (对画面无作用), 旧 localStorage 里的 eye:false 也不许把它变暗
      const secPerPx = (view.v1 - view.v0) / S.w;
      const every = secPerPx * 6 > 0.2 ? 4 : 1;
      beats.grid.forEach((t, i) => {
        if (t < view.v0 || t > view.v1 || i % every) return;
        g.fillStyle = i % 4 === 0 ? '#59606e' : '#3a404c';
        g.fillRect(crisp(t2x(t), dpr) - 0.5 / dpr, bt.y + (i % 4 === 0 ? 1 : bt.h / 2), 1 / dpr, i % 4 === 0 ? bt.h - 2 : bt.h / 2 - 1);
      });
      for (const t of beats.onset) {
        if (t < view.v0 || t > view.v1) continue;
        const sv = beats.strength[String(t)] ?? 0.5;
        g.fillStyle = `rgba(240,184,90,${0.25 + sv * 0.75})`;
        g.fillRect(px(t2x(t)) - 1, bt.y + bt.h / 2 - 1.5, 2, 3);
      }
      g.globalAlpha = 1;
    }
    // 片段轨
    for (const r of rows) {
      if (!(r.def?.filter || r.members)) continue;
      const cs = rowClips(r);
      const id = r.members ? r.members[0] : r.id;
      g.globalAlpha = r.members ? (r.members.some((m) => visible(vis, m)) ? 1 : 0.18) : visible(vis, id) ? 1 : 0.18;
      for (const cl of cs) {
        const a = t2x(cl.t0), b = t2x(cl.t1);
        if (b < 0 || a > S.w) continue;
        g.fillStyle = TRACK_COLOR[cl.track] ?? '#5b6474';
        const pad = r.h > 10 ? 2 : 1;
        if (r.h <= pad * 2) continue;
        // 滚动窗口边缘只露出一部分的 FX 行: 按内容坐标算出 clip 的上下边, 再与可见区求交 (而不是把整条压扁)
        if (r.vy != null) {
          const top = Math.max(r.y, r.vy + pad), bot = Math.min(r.y + r.h, r.vy + (r.vh ?? r.h) - pad);
          if (bot > top) g.fillRect(px(a), top, Math.max(1, px(b - a) - 1 / dpr), bot - top);
          continue;
        }
        g.fillRect(px(a), r.y + pad, Math.max(1, px(b - a) - 1 / dpr), r.h - pad * 2);
      }
      if (vis[id]?.lock && !r.members) {
        g.fillStyle = 'rgba(0,0,0,0.35)';
        for (let x = 0; x < S.w; x += 8) g.fillRect(x, r.y, 4, r.h);
      }
      g.globalAlpha = 1;
    }
    // 标注轨: 每条 review 一段, 按类型着色; 同一时刻多条时按类型分上下四格
    const rv = R.review;
    if (rv) {
      const kinds: Review['kind'][] = ['bad', 'good', 'redo', 'note'];
      const lh = Math.max(2, (rv.h - 2) / 4);
      for (const it of reviews) {
        const a = t2x(it.t0), b = t2x(it.t1);
        if (b < 0 || a > S.w) continue;
        const k = kinds.indexOf(it.kind);
        g.fillStyle = REVIEW_KIND[it.kind]?.c ?? '#888';
        g.fillRect(px(a), rv.y + 1 + Math.max(0, k) * lh, Math.max(2, px(b - a)), Math.max(1, lh - 1));
      }
    }
    // 密度: out 面积 + 参考虚线 (同口径 100ms)
    const de = R.density;
    const curve = (r: typeof out) => r ? { c: r.profile.alive_curve, t0: r.profile.span[0], st: r.step } : null;
    const o = curve(out);
    const rf = curve(ref);
    const mx = Math.max(1, ...(o ? o.c : [1]), ...(rf ? rf.c : [1]));
    const yOf = (v: number) => de.y + de.h - 2 - (v / mx) * (de.h - 6);
    const val = (cv: NonNullable<ReturnType<typeof curve>>, t: number) => {
      const i = Math.floor((t - cv.t0) / cv.st);
      return i >= 0 && i < cv.c.length ? cv.c[i] : 0;
    };
    g.globalAlpha = 1; // density 没有眼睛 (对画面无作用), 旧 localStorage 里的 eye:false 也不许把它变暗
    if (o) {
      g.beginPath();
      g.moveTo(0, yOf(0));
      for (let x = 0; x <= S.w; x += 1) g.lineTo(x, yOf(val(o, x2t(x))));
      g.lineTo(S.w, yOf(0));
      g.closePath();
      g.fillStyle = 'rgba(110,168,255,0.35)';
      g.fill();
    }
    if (rf) {
      g.beginPath();
      for (let x = 0; x <= S.w; x += 1) { const y = yOf(val(rf, x2t(x))); if (x === 0) g.moveTo(x, y); else g.lineTo(x, y); }
      g.setLineDash([4, 3]);
      g.strokeStyle = '#f0a24a';
      g.lineWidth = 1;
      g.stroke();
      g.setLineDash([]);
    }
    g.globalAlpha = 1;
}
