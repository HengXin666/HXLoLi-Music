/* 多工程验收台: 页面在 /s/<番>/<歌>/ 下时, 所有 /api /media 请求都要带这个前缀 (服务端按前缀选工程).
 * 单工程 (--project) 时前缀为空, 行为与以前一样. 服务端回的 JSON 里的地址已经带前缀; 这里只补前端写死的地址.
 */

/**
 * 静态展示版 (vite build --mode pages): 没有服务端, 接口是导出时存下的文件, 只读, 不放 MV.
 * Agent Notes: 验收台多工程 (一个服务挂全部歌)
 * .agents/notes/implemented/feature/2026-11-24-karaoke-studio-multi.md
 * Agent Notes: 验收台静态展示版 (GitHub Pages, 只放发布库成品, 只读)
 * .agents/notes/implemented/feature/2026-11-27-studio-pages.md
 */
export const PAGES = import.meta.env.MODE === 'pages';
/** 站点根: 本地 '/', 展示版是仓库子路径 (如 '/HXLoLi-Music/') */
export const SITE = PAGES ? import.meta.env.BASE_URL : '/';
const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
export const BASE = (location.pathname.match(new RegExp(`^${esc(SITE)}s/[^/]+/[^/]+`)) ?? [''])[0].replace(/^\/$/, '');

/** 展示版的接口文件名: 查询串并进文件名 (静态托管不认 ?). 与 server/pages_export.py 的 static_key 同一规则 */
export const staticKey = (u: string) => {
  const i = u.indexOf('?');
  return i < 0 ? u : `${u.slice(0, i)}@${u.slice(i + 1).replace(/[^A-Za-z0-9=&_.,-]/g, '_')}`;
};

export const withBase = (u: string) => {
  if (!/^\/(api|media|fonts|octopus)\//.test(u)) return u;
  if (!PAGES) return BASE ? BASE + u : u;
  return staticKey((BASE ? BASE : SITE.replace(/\/$/, '')) + u);
};

const raw = window.fetch.bind(window);
window.fetch = ((i: RequestInfo | URL, init?: RequestInit) => {
  if (PAGES && init?.method && init.method.toUpperCase() !== 'GET') {
    return Promise.reject(new Error('展示版只读: 标注 / 改设计稿 / 重建请在本地验收台做'));
  }
  if (typeof i !== 'string') return raw(i, init);
  const u = withBase(i);
  return raw(PAGES && u.startsWith(SITE) ? staticKey(u) : u, init);
}) as typeof window.fetch;
if (BASE) document.title = `${decodeURIComponent(BASE.split('/').slice(-1)[0] ?? '')} · ${PAGES ? 'HXLoLi-Music 字幕作品' : 'HX 验收台'}`;
