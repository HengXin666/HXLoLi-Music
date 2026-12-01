/*
 * 时间 / 大小的显示. 首页和台子共用.
 */
export function ago(ts: number | null | undefined): string {
  if (!ts) return '';
  const s = Date.now() / 1000 - ts;
  if (s < 60) return '刚刚';
  if (s < 3600) return `${Math.round(s / 60)} 分钟前`;
  if (s < 86400) return `${Math.round(s / 3600)} 小时前`;
  if (s < 86400 * 30) return `${Math.round(s / 86400)} 天前`;
  return new Date(ts * 1000).toLocaleDateString('zh-CN');
}

export function stamp(ts: number | null | undefined): string {
  if (!ts) return '';
  const d = new Date(ts * 1000);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
}

export const mb = (x: number | null | undefined) => (x == null ? '' : x >= 1 ? `${x.toFixed(1)} MB` : `${Math.round(x * 1024)} KB`);
export const baseName = (p: string) => p.split('/').pop() ?? p;
