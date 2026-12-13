import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Ban, ChevronsDownUp, ChevronsUpDown, FolderTree, LayoutGrid, Moon, Search, Sun } from 'lucide-react';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { Input } from '@hx/ui/ui/input';
import { Kbd } from '@hx/ui/ui/kbd';
import { Skeleton } from '@hx/ui/ui/skeleton';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@hx/ui/ui/tabs';
import { useTheme } from '@hx/ui/theme';
import ExportDialog, { type ExportTarget } from '../shared/ExportDialog';
import PublishDialog, { type PublishTarget } from '../shared/PublishDialog';
import VersionsSheet from '../shared/VersionsSheet';
import { hubApi, type ProjectRow, type TreeNode, type Version } from '../shared/hubApi';
import { PAGES } from '../lib/base';
import LibraryTree, { type Expand } from './LibraryTree';
import ProjectCard from './ProjectCard';
import RedlineBoard, { useHubRedline } from './RedlineBoard';

/*
 * 验收台首页: 工程 (dev/ 下的, 按最近编辑排, 封面卡片; 不叫 "在做的", 发布过的也在这里) / 发布库 (static/music 目录树).
 * 工程列表每 3 s 轮询 (在看人数, 重建状态). 展示版 (PAGES) 只有发布库, 只读, 不轮询.
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
const LS_TAB = 'hxhub.tab';
type Tab = 'projects' | 'library' | 'redline';

export default function HubApp() {
  const [tab, setTab] = useState<Tab>(() => {
    const t = localStorage.getItem(LS_TAB);
    return PAGES || t === 'library' ? 'library' : t === 'redline' ? 'redline' : 'projects';
  });
  const red = useHubRedline();   // 红线总表: 全部歌的颜色黑名单命中, 首页直接审
  const [projects, setProjects] = useState<ProjectRow[] | null>(null);
  const [tree, setTree] = useState<TreeNode | null>(null);
  const [online, setOnline] = useState(true);
  const [q, setQ] = useState('');
  const [expand, setExpand] = useState<Expand>({ all: null, gen: 0 });
  const [verOf, setVerOf] = useState<ProjectRow | null>(null);
  const [pub, setPub] = useState<PublishTarget | null>(null);
  const [exp, setExp] = useState<ExportTarget | null>(null);
  const search = useRef<HTMLInputElement>(null);
  const { resolved, setMode } = useTheme();

  const load = useCallback(() => {
    hubApi.projects().then((p) => { setProjects(p); setOnline(true); }).catch(() => setOnline(false));
  }, []);
  const loadTree = useCallback(() => { hubApi.tree().then(setTree).catch(() => setTree({ name: 'music', path: '', dirs: [], songs: [], count: 0 })); }, []);
  useEffect(() => {
    loadTree();
    if (PAGES) return undefined;
    load();
    const id = window.setInterval(load, 3000);
    return () => window.clearInterval(id);
  }, [load, loadTree]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === '/' && document.activeElement !== search.current && !(e.target as HTMLElement)?.closest('input,textarea')) {
        e.preventDefault();
        search.current?.focus();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const ql = q.trim().toLowerCase();
  const shown = useMemo(() => (projects ?? []).filter((p) => !ql || `${p.anime} ${p.song}`.toLowerCase().includes(ql)), [projects, ql]);
  const pickTab = (t: string) => { setTab(t as Tab); localStorage.setItem(LS_TAB, t); };
  const fromVersion = (p: ProjectRow, v?: Version) => ({ anime: p.anime, song: p.song, rel: v?.rel, label: v?.label });

  return (
    <div className="min-h-dvh bg-background text-foreground">
      <header className="sticky top-0 z-20 border-b bg-background/80 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-3 px-4 py-3 sm:px-6">
          <img src={`${import.meta.env.BASE_URL}logo.png`} alt="HXLoLi-Music" className="size-9 shrink-0 rounded-lg object-cover" />
          <div className="min-w-0">
            <h1 className="text-base font-semibold leading-tight">{PAGES ? 'HXLoLi-Music 字幕作品' : '验收台'}</h1>
            <p className="hidden text-xs text-muted-foreground md:block">
              {PAGES ? '卡拉OK特效字幕成品, 浏览器里直接渲染; MV 只在本地运行' : '每首歌单独一个标签页; 设计稿一改, 正在看的那首自动重建'}
            </p>
          </div>
          <span className="flex-1" />
          <div className="relative order-last w-full sm:order-none sm:w-72">
            <Search className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input ref={search} value={q} onChange={(e) => setQ(e.target.value)} placeholder="搜歌名 / 番名" className="pr-9 pl-8" autoComplete="off" />
            <Kbd className="absolute top-1/2 right-2 -translate-y-1/2">/</Kbd>
          </div>
          {!PAGES && <Badge variant="outline" dot={online ? 'success' : 'destructive'} live={online}>{online ? '在线' : '服务未连接'}</Badge>}
          <Button type="button" size="icon-sm" variant="ghost" aria-label="切换亮暗" onClick={() => setMode(resolved === 'dark' ? 'light' : 'dark')}>
            {resolved === 'dark' ? <Sun /> : <Moon />}
          </Button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-5 sm:px-6">
        {!PAGES && red.data && red.data.undecided > 0 && tab !== 'redline' && (
          <button type="button" onClick={() => pickTab('redline')} data-testid="hub-redline-banner"
            className="mb-4 flex w-full items-center gap-2 rounded-xl border border-destructive/50 bg-destructive/10 px-4 py-3 text-left text-sm hover:bg-destructive/15">
            <Ban className="size-4 shrink-0 text-destructive" />
            <b>红线: {red.data.undecided} 条颜色黑名单命中待你审</b>
            <span className="text-muted-foreground">({new Set(red.data.hits.filter((h) => !h.decision).map((h) => `${h.anime}/${h.song}`)).size} 首歌, 一张表批量豁免 / 改色)</span>
            <span className="flex-1" /><span className="text-destructive">去审 →</span>
          </button>
        )}
        <Tabs value={tab} onValueChange={pickTab} className="gap-4">
          <div className="flex flex-wrap items-center gap-2">
            <TabsList>
              {!PAGES && <TabsTrigger value="projects"><LayoutGrid />工程{projects ? <span className="text-muted-foreground">{projects.length}</span> : null}</TabsTrigger>}
              {!PAGES && (
                <TabsTrigger value="redline" data-testid="hub-tab-redline"><Ban />红线
                  {red.data ? <span className={red.data.undecided ? 'rounded-full bg-destructive px-1.5 text-[11px] leading-4 text-white' : 'text-muted-foreground'}
                    data-testid="hub-redline-badge">{red.data.undecided}</span> : null}
                </TabsTrigger>
              )}
              <TabsTrigger value="library"><FolderTree />{PAGES ? '作品' : '发布库'}{tree ? <span className="text-muted-foreground">{tree.count}</span> : null}</TabsTrigger>
            </TabsList>
            <span className="flex-1" />
            {tab === 'projects' && <span className="text-xs text-muted-foreground">按最近编辑排序 · dev/&lt;番&gt;/&lt;歌&gt;</span>}
            {tab === 'redline' && <span className="text-xs text-muted-foreground">全部歌的颜色黑名单命中 (kfx_check K5) · 搜索框也筛这张表</span>}
            {tab === 'library' && (
              <>
                <span className="hidden text-xs text-muted-foreground sm:inline">{PAGES ? '点开即可在浏览器里看字幕特效' : 'static/music · 只读, 没有视频也照样渲染字幕'}</span>
                <Button type="button" size="xs" variant="ghost" onClick={() => setExpand((e) => ({ all: true, gen: e.gen + 1 }))}><ChevronsUpDown />全部展开</Button>
                <Button type="button" size="xs" variant="ghost" onClick={() => setExpand((e) => ({ all: false, gen: e.gen + 1 }))}><ChevronsDownUp />全部收起</Button>
              </>
            )}
          </div>

          <TabsContent value="projects">
            {!projects ? (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {Array.from({ length: 8 }, (_, i) => <Skeleton key={i} className="aspect-[4/5] w-full rounded-xl" />)}
              </div>
            ) : shown.length === 0 ? (
              <p className="py-16 text-center text-sm text-muted-foreground">没有匹配的工程</p>
            ) : (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {shown.map((p) => (
                  <ProjectCard key={`${p.anime}/${p.song}`} p={p} onChanged={load}
                    onVersions={setVerOf} onPublish={(x) => setPub(fromVersion(x))} onExport={(x) => setExp(fromVersion(x))} />
                ))}
              </div>
            )}
          </TabsContent>

          {!PAGES && (
            <TabsContent value="redline">
              <RedlineBoard {...red} q={ql} />
            </TabsContent>
          )}

          <TabsContent value="library">
            <div className="rounded-xl border bg-card p-2">
              {tree ? <LibraryTree root={tree} q={ql} expand={expand} /> : (
                <div className="flex flex-col gap-2 p-2">{Array.from({ length: 6 }, (_, i) => <Skeleton key={i} className="h-10 w-full" />)}</div>
              )}
            </div>
          </TabsContent>
        </Tabs>
      </main>

      {verOf && (
        <VersionsSheet anime={verOf.anime} song={verOf.song} open={!!verOf} onOpenChange={(o) => !o && setVerOf(null)}
          onPublish={(v) => setPub(fromVersion(verOf, v))} onExport={(v) => setExp(fromVersion(verOf, v))} />
      )}
      <PublishDialog target={pub} onClose={() => setPub(null)} onDone={() => { load(); loadTree(); }} />
      <ExportDialog target={exp} onClose={() => setExp(null)} />
    </div>
  );
}
