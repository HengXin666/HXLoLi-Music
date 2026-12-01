export interface BuildResult { ok: boolean; ms?: number; events?: number; errors?: string[] }
export interface ProjectRow {
  anime: string; song: string; url: string; ass: string; kfx: boolean;
  size_mb: number | null; mtime_ts: number; viewers: number; building: boolean; stale: boolean;
  last_build: BuildResult | null; last_build_at: string | null;
  edited_ts: number; edited_file: string | null; versions: number; published: string[]; cover: string;
}
export type VersionKind = 'current' | 'variant' | 'snapshot' | 'backup' | 'published';
export interface Version { rel: string; label: string; kind: VersionKind; mtime: number; size_mb: number; url: string; latest?: boolean }
export interface TreeFile { name: string; role: string; size: number }
export interface TreeSong {
  stem: string; files: TreeFile[]; backups: number; audio: boolean; video: boolean; image: boolean; draft: boolean;
  ass?: string; url?: string | null; kind?: string; template?: boolean; size_mb?: number; mtime?: number; cover?: string;
}
export interface TreeNode { name: string; path: string; dirs: TreeNode[]; songs: TreeSong[]; count: number }
export interface PublishPlan {
  src: string; target: string; name: string; default_name: string; exists: boolean; existing: string[];
  audio: string | null; cover: string | null;
}
export interface PublishResult { ok: boolean; plan: PublishPlan; done: string[]; log: string; error?: string }
export interface VideoOpt { rel: string; w: number; h: number; codec: string; fps: string; mbps: number; duration: number; timeline: boolean }
export interface AudioOpt { rel: string; codec: string; rate: number; bits: number; lossless: boolean; kbps: number; duration: number; timeline: boolean }
export interface ExportOptions {
  ass: string; videos: VideoOpt[]; audios: AudioOpt[]; video: string | null; audio: string | null;
  best_video: string | null; best_audio: string | null; fonts: string[]; out: string;
}
export interface ExportJob {
  id: string; anime: string; song: string; ass: string; video: string | null; audio: string; out: string;
  status: 'running' | 'done' | 'error'; progress: number; error: string | null; log: string;
  started: number; finished: number | null; fonts: string[]; size_mb?: number; url?: string;
}
export interface ExportFile { anime: string; song: string; rel: string; size_mb: number; mtime: number; url: string }

/*
 * 首页与台子共用的 /api/hub/* 接口 (服务端 server/hubapi.py + hubops.py).
 * 台子页面里 fetch 被 lib/base.ts 补了 /s/<番>/<歌> 前缀, 服务端按子串 /api/hub/ 转过去, 所以两边写同一个地址.
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
async function j<T>(r: Response): Promise<T> {
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error((body as { error?: string }).error ?? `HTTP ${r.status}`);
  return body as T;
}
const qs = (o: Record<string, string | undefined | null>) =>
  Object.entries(o).filter(([, v]) => v != null && v !== '').map(([k, v]) => `${k}=${encodeURIComponent(v as string)}`).join('&');
const post = (u: string, b: unknown) => fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) });

export const hubApi = {
  projects: () => fetch('/api/hub/projects').then((r) => j<{ projects: ProjectRow[] }>(r)).then((x) => x.projects),
  tree: () => fetch('/api/hub/tree').then((r) => j<TreeNode>(r)),
  versions: (a: string, s: string) => fetch(`/api/hub/versions?${qs({ a, s })}`).then((r) => j<{ versions: Version[] }>(r)).then((x) => x.versions),
  publishPlan: (a: string, s: string, rel?: string, name?: string) => fetch(`/api/hub/publish?${qs({ a, s, rel, name })}`).then((r) => j<PublishPlan>(r)),
  publish: (b: { a: string; s: string; rel?: string; name?: string; copy_audio: boolean; copy_cover: boolean; playlist: boolean }) =>
    post('/api/hub/publish', b).then((r) => j<PublishResult>(r)),
  exportOptions: (a: string, s: string, rel?: string) => fetch(`/api/hub/export?${qs({ a, s, rel })}`).then((r) => j<ExportOptions>(r)),
  exportStart: (b: { a: string; s: string; rel?: string; video?: string | null; audio?: string | null }) => post('/api/hub/export', b).then((r) => j<ExportJob>(r)),
  job: (id: string) => fetch(`/api/hub/job?${qs({ id })}`).then((r) => j<ExportJob>(r)),
  exports: (a?: string, s?: string) => fetch(`/api/hub/exports?${qs({ a, s })}`).then((r) => j<{ files: ExportFile[]; jobs: ExportJob[] }>(r)),
  rebuild: (url: string) => fetch(`${url}api/rebuild`, { method: 'POST' }).then((r) => j<BuildResult>(r)),
};

