/*
 * 首页红线总表的接口 (服务端 server/redline_hub.py, 经 hubops.py 的 /api/hub/redline).
 * 全部歌的 K5 颜色黑名单命中; 决定写 kfx/kfx_redline.json, 门禁 K5 读同一份 (决策见 RedlineBoard.tsx 的 Agent Notes).
 */
export type HubRedlineKind = 'exempt' | 'recolor';
export interface HubBanned { hex: string; rgb: [number, number, number]; name: string; why: string; date: string | null; time: string | null; quote: string | null }
export interface HubRedlineDecision { banned: string; decision: HubRedlineKind; note: string; at: string }
export interface HubRedlineHit {
  anime: string; song: string; url: string; title: string; line: string; name: string; t0: number; t1: number;
  used: string; banned: string; dist: number; lyric: string; banned_name: string | null;
  quote: string | null; date: string | null; time: string | null;
  decision: HubRedlineDecision | null; shared_title: boolean;
}
export interface HubRedlineSong { anime: string; song: string; url: string; ass: string; title: string; hits: number }
export interface HubRedline {
  banned: HubBanned[]; songs: HubRedlineSong[]; hits: HubRedlineHit[]; undecided: number;
  dup_titles: Record<string, string[]>; file: string; written?: number;
}

export const hitKey = (h: HubRedlineHit) => `${h.anime}/${h.song} ${h.line} ${h.used}`;

async function j<T>(r: Response): Promise<T> {
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error((body as { error?: string }).error ?? `HTTP ${r.status}`);
  return body as T;
}

export const hubRedlineApi = {
  get: () => fetch('/api/hub/redline').then((r) => j<HubRedline>(r)),
  decide: (hits: HubRedlineHit[], decision: HubRedlineKind, note = '') =>
    fetch('/api/hub/redline', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        decision, note,
        items: hits.map((h) => ({ a: h.anime, s: h.song, line: h.line, hex_used: h.used, banned_hex: h.banned })),
      }),
    }).then((r) => j<HubRedline>(r)),
};
