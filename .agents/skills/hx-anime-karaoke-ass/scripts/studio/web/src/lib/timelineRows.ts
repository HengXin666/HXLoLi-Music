import { GROUP_NAME, TRACKS, type TrackDef } from './tracks';

/*
 * 时间线的轨道布局 (纯函数, 不碰 DOM): 轨高分配, 折叠, FX 滚动窗口, 刻度步长. 从 Timeline.tsx 拆出 (单文件不超过 500 行).
 */
export const HEAD_W = 140;
export const ROLE: Record<string, string> = { high: '#f0b85a', carrier: '#5e8fd8', rest: '#5b6474' };
export const TRACK_COLOR: Record<string, string> = {
  jp: '#c9a7f0', rb: '#a08bd0', cn: '#8fb8e8', card: '#e88f8f',
  fx0: '#3f6f9e', fx1: '#46799f', fx2: '#4f84a3', fx3: '#5a8fa6', fx4: '#6699a6', fx5: '#5fa58c', fx6: '#6aa874', fx7: '#86ab62', fx8: '#a7aa5a',
};

export interface Row { id: string; name: string; y: number; h: number; def?: TrackDef; group?: 'text' | 'fx'; members?: string[]; auto?: boolean; vy?: number; vh?: number }

// 折叠语义: collapsed[g] === true 折叠; === false 用户明确展开 (不自动折叠); 缺省 = 按高度自动. FX 组默认折叠.
// 高度分配 (2026-11-09 用户定):
//  - 时间线总高只由用户拖分隔条决定; 展开/折叠组不改变它, 所以监视器画面大小不跳.
//  - 密度/波形是弹性轨, 先让到最小; 密度最多长到 80.
//  - FX 组展开后放不下: FX 9 条保持原高, 在时间线里开一个纵向滚动窗口 (自绘细滚动条), 其余轨不压.
//    窗口不足 FXWIN_MIN 时才依次: 自动折叠字层组 -> 按档压 MV/节拍/卡片/标注 -> 字层.
//  - FX 组为自动态 (缺省) 且放不下时先自动折叠 FX, 再自动折叠字层, 最后才按档压.
//  - 有富余: 密度到 80 -> 波形到 64 -> 其余普通轨各自最多 +50% -> 剩下才留在底部.
const ELASTIC = ['density', 'wave'];
const DENSITY_MAX = 80;
const WAVE_MAX = 64;
const FXWIN_MIN = 52; // 滚动窗口至少露出两条 FX
type BRow = { id: string; name: string; h: number; min: number; fixed: boolean; def?: TrackDef; group?: 'text' | 'fx'; members?: string[] };
export interface FxWin { y: number; h: number; content: number; scroll: number; max: number }
function buildRows(trackH: Record<string, number>, col: Record<string, boolean>): BRow[] {
  const rows: BRow[] = [];
  const seen = new Set<string>();
  for (const t of TRACKS) {
    if (t.group && col[t.group]) {
      if (seen.has(t.group)) continue;
      seen.add(t.group);
      const members = TRACKS.filter((x) => x.group === t.group).map((x) => x.id);
      rows.push({ id: `g:${t.group}`, name: GROUP_NAME[t.group], h: trackH[`g:${t.group}`] ?? 20, min: 10, fixed: false, group: t.group, members });
      continue;
    }
    rows.push({ id: t.id, name: t.name, h: trackH[t.id] ?? t.def, min: t.min, fixed: !!t.fixed, def: t, group: t.group });
  }
  return rows;
}
const isFx = (r: { group?: string; members?: string[] }) => r.group === 'fx' && !r.members;
/** 不压任何非弹性轨时需要的高度 (密度/波形取最小); fxScroll 时 FX 只算最小窗口. */
function need(trackH: Record<string, number>, col: Record<string, boolean>, fxScroll: boolean): number {
  const rows = buildRows(trackH, col);
  const fx = rows.filter(isFx).reduce((a, r) => a + r.h, 0);
  const rest = rows.filter((r) => !isFx(r)).reduce((a, r) => a + (ELASTIC.includes(r.id) && trackH[r.id] == null ? r.min : r.h), 0);
  return rest + (fxScroll ? Math.min(fx, FXWIN_MIN) : fx);
}
export function layoutRows(H: number, trackH: Record<string, number>, collapsed: Record<string, boolean>, fxScrollTop = 0): { rows: Row[]; win: FxWin | null } {
  let col = { ...collapsed };
  const auto = new Set<string>();
  const fxOpen = () => !col.fx; // 展开 (明确或自动态未折叠)
  for (const g of ['fx', 'text'] as const) {
    if (need(trackH, col, col.fx === false) <= H) break;
    if (col[g] === undefined) { col = { ...col, [g]: true }; auto.add(g); }
  }
  const rows = buildRows(trackH, col);
  const userSized = (id: string) => trackH[id] != null;
  const scrollable = fxOpen() && col.fx === false; // 只有用户明确展开的 FX 才开滚动窗口
  const fxContent = rows.filter(isFx).reduce((a, r) => a + r.h, 0);
  // 参与总高计算时, 可滚动的 FX 先按最小窗口算
  const hOf = (r: BRow) => (scrollable && isFx(r) ? 0 : r.h);
  const fxBase = scrollable ? Math.min(fxContent, FXWIN_MIN) : 0;
  const sum = () => rows.reduce((a, r) => a + hOf(r), 0) + fxBase;
  const TIERS: ((r: BRow) => boolean)[] = [
    (r) => ELASTIC.includes(r.id),
    (r) => ['mv', 'beat', 'card', 'review', 'g:text', 'g:fx'].includes(r.id),
    (r) => r.group === 'text' && !r.members,
    (r) => !scrollable && isFx(r),
    () => true, // 最后才动用户亲手拖过高度的轨
  ];
  // 第 0 档 (密度/波形) 为 FX 全部内容让路; 后面各档只为保住 FX 最小窗口才压
  let deficit = sum() - fxBase + fxContent * (scrollable ? 1 : 0) - H;
  for (let ti = 0; ti < TIERS.length && deficit > 0; ti++) {
    if (ti === 1) deficit = sum() - H;
    if (deficit <= 0) break;
    const last = ti === TIERS.length - 1;
    const tier = rows.filter((r) => !r.fixed && !(scrollable && isFx(r)) && (last ? userSized(r.id) : !userSized(r.id) && TIERS[ti](r)));
    const avail = tier.reduce((a, r) => a + (r.h - r.min), 0);
    if (avail <= 0) continue;
    const k = Math.min(1, deficit / avail);
    for (const r of tier) r.h = Math.max(r.min, Math.floor(r.h - (r.h - r.min) * k));
    deficit = sum() - (ti === 0 ? fxBase - fxContent * (scrollable ? 1 : 0) : 0) - H;
  }
  deficit = sum() - H;
  let winH = 0;
  if (scrollable) {
    // 窗口 = 其余轨之外的全部高度, 但不超过 FX 内容高
    winH = Math.max(Math.min(fxContent, FXWIN_MIN), Math.min(fxContent, fxBase - deficit));
    deficit = sum() - fxBase + winH - H;
  }
  if (deficit < 0) {
    let spare = -deficit;
    const grow = (r: BRow | undefined, cap: number) => {
      if (!r || userSized(r.id) || spare <= 0) return;
      const add = Math.min(spare, Math.max(0, cap - r.h)); r.h += add; spare -= add;
    };
    grow(rows.find((r) => r.id === 'density'), DENSITY_MAX);
    grow(rows.find((r) => r.id === 'wave'), WAVE_MAX);
    const plain = rows.filter((r) => !r.fixed && !r.members && !isFx(r) && !ELASTIC.includes(r.id) && !userSized(r.id) && r.def);
    while (spare > 0 && plain.some((r) => r.h < Math.round(r.def!.def * 1.5))) {
      for (const r of plain) { if (spare <= 0) break; if (r.h < Math.round(r.def!.def * 1.5)) { r.h += 1; spare -= 1; } }
    }
  }
  // 摆放: FX 滚动窗口内的行给出可见几何 (与窗口求交), 另带内容坐标 vy
  const out: Row[] = [];
  let y = 0;
  let win: FxWin | null = null;
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i];
    const base = { id: r.id, name: r.name, def: r.def, group: r.group, members: r.members, auto: r.members ? auto.has(r.group!) : false };
    if (scrollable && isFx(r)) {
      if (!win) {
        const max = Math.max(0, fxContent - winH);
        win = { y, h: winH, content: fxContent, scroll: Math.max(0, Math.min(max, fxScrollTop)), max };
      }
      let vy = win.y - win.scroll;
      for (const q of rows.slice(rows.indexOf(rows.find(isFx)!), i)) vy += q.h;
      const top = Math.max(vy, win.y), bot = Math.min(vy + r.h, win.y + win.h);
      out.push({ ...base, y: top, h: Math.max(0, bot - top), vy, vh: r.h });
      if (!isFx(rows[i + 1] ?? {})) y = win.y + win.h;
      continue;
    }
    out.push({ ...base, y, h: r.h });
    y += r.h;
  }
  return { rows: out, win };
}

export function niceStep(secPerPx: number): number {
  const target = secPerPx * 90;
  for (const st of [0.1, 0.25, 0.5, 1, 2, 5, 10, 15, 30, 60, 120]) if (st >= target) return st;
  return 300;
}
