import { useMemo, useState } from 'react';
import { ChevronRight, FileAudio, FileVideo, Folder, FolderOpen, Image, SquareArrowOutUpRight } from 'lucide-react';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@hx/ui/ui/collapsible';
import { Tooltip, TooltipContent, TooltipTrigger } from '@hx/ui/ui/tooltip';
import { ago, mb, stamp } from '../shared/format';
import type { TreeNode, TreeSong } from '../shared/hubApi';
import { Cover } from './ProjectCard';

/*
 * 发布库 (static/music) 的目录树: 文件夹可折叠, 同名的 .ass / 音频 / 视频 / 封面 / .bak 归成一首歌.
 * 搜索时只留命中的歌和它们的上级, 并全部展开.
 */
const KIND_VARIANT: Record<string, 'default' | 'secondary' | 'outline'> = { 'AI kfx': 'default', '人做 (Aegisub)': 'outline' };

function filterTree(n: TreeNode, q: string): TreeNode | null {
  if (!q) return n;
  const hitSelf = n.name.toLowerCase().includes(q);
  const songs = hitSelf ? n.songs : n.songs.filter((s) => s.stem.toLowerCase().includes(q));
  const dirs = n.dirs.map((d) => (hitSelf ? d : filterTree(d, q))).filter((d): d is TreeNode => !!d);
  if (!songs.length && !dirs.length && !hitSelf) return null;
  return { ...n, songs, dirs };
}

export interface Expand { all: boolean | null; gen: number }

export default function LibraryTree({ root, q, expand }: { root: TreeNode; q: string; expand: Expand }) {
  const view = useMemo(() => filterTree(root, q), [root, q]);
  if (!view || (!view.dirs.length && !view.songs.length)) return <p className="py-10 text-center text-sm text-muted-foreground">没有匹配的歌</p>;
  return (
    <div className="flex flex-col gap-1" role="tree" data-testid="library-tree">
      {view.dirs.map((d) => <DirNode key={`${d.path}:${expand.gen}`} n={d} depth={0} ex={expand} forced={!!q} />)}
      {view.songs.map((s) => <SongRow key={s.stem} s={s} depth={0} />)}
    </div>
  );
}

function DirNode({ n, depth, ex, forced }: { n: TreeNode; depth: number; ex: Expand; forced: boolean }) {
  const [own, setOwn] = useState(ex.all ?? (depth === 0 && n.count <= 3));
  const open = forced || own;
  return (
    <Collapsible open={open} onOpenChange={setOwn} role="treeitem" aria-expanded={open}>
      <CollapsibleTrigger asChild>
        <button type="button" className="group flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-accent" style={{ paddingLeft: 8 + depth * 18 }}>
          <ChevronRight className="size-4 shrink-0 text-muted-foreground transition-transform group-data-[state=open]:rotate-90" />
          {open ? <FolderOpen className="size-4 shrink-0 text-primary" /> : <Folder className="size-4 shrink-0 text-muted-foreground" />}
          <span className="truncate font-medium">{n.name}</span>
          <span className="text-xs text-muted-foreground">{n.count} 首</span>
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        <div className="flex flex-col gap-1 py-0.5" role="group">
          {n.dirs.map((d) => <DirNode key={`${d.path}:${ex.gen}`} n={d} depth={depth + 1} ex={ex} forced={forced} />)}
          {n.songs.map((s) => <SongRow key={s.stem} s={s} depth={depth + 1} />)}
        </div>
      </CollapsibleContent>
    </Collapsible>
  );
}

function SongRow({ s, depth }: { s: TreeSong; depth: number }) {
  const extra = s.files.filter((f) => f.role === 'alt').length;
  return (
    <div role="treeitem" className="group flex items-center gap-3 rounded-md px-2 py-1.5 hover:bg-accent/60" style={{ paddingLeft: 8 + depth * 18 + 22 }} data-testid="library-song">
      <Cover src={s.cover} alt={s.stem} className="h-10 w-16 shrink-0 rounded" />
      <div className="min-w-0 flex-1">
        <div className="truncate text-sm font-medium" title={s.stem}>{s.stem}</div>
        <div className="mt-0.5 flex flex-wrap items-center gap-1">
          {s.kind && <Badge variant={KIND_VARIANT[s.kind] ?? 'secondary'}>{s.kind}</Badge>}
          {s.template && (
            <Tooltip>
              <TooltipTrigger asChild><Badge variant="outline">带模板源码</Badge></TooltipTrigger>
              <TooltipContent>ASS 里留着 Aegisub 模板源码 (Comment 行), 设计可以直接读</TooltipContent>
            </Tooltip>
          )}
          {s.draft && <Badge variant="outline" dot="warning">草稿</Badge>}
          {!s.ass && <Badge variant="outline">没有 ASS</Badge>}
          {s.backups > 0 && <Badge variant="outline">备份 {s.backups}</Badge>}
          {extra > 0 && <Badge variant="outline">另有 {extra} 份</Badge>}
          <span className="flex items-center gap-1 text-muted-foreground">
            {s.audio && <FileAudio className="size-3.5" aria-label="有音频" />}
            {s.video && <FileVideo className="size-3.5" aria-label="有视频" />}
            {s.image && <Image className="size-3.5" aria-label="有封面" />}
          </span>
        </div>
      </div>
      <span className="hidden text-xs text-muted-foreground sm:inline" title={stamp(s.mtime)}>{s.size_mb != null ? `${mb(s.size_mb)} · ${ago(s.mtime)}` : ''}</span>
      {s.url && (
        <Button type="button" size="xs" variant="outline" asChild>
          <a href={s.url} target="_blank" rel="noreferrer"><SquareArrowOutUpRight />打开</a>
        </Button>
      )}
    </div>
  );
}
