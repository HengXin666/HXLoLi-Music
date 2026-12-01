import { useState } from 'react';
import { CircleCheck, CircleX, Eye, Film, History, Music2, RefreshCw, Send, SquareArrowOutUpRight } from 'lucide-react';
import { toast } from 'sonner';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { Card } from '@hx/ui/ui/card';
import { Spin } from '@hx/ui/ui/spin';
import { Tooltip, TooltipContent, TooltipTrigger } from '@hx/ui/ui/tooltip';
import { ago, mb, stamp } from '../shared/format';
import { hubApi, type ProjectRow } from '../shared/hubApi';

/*
 * 一个工程: 封面 (cover.* > 发布库同名图 > MV 截帧) + 最近编辑 + 成品状态 + 操作 (打开 / 版本 / 发布 / 导出 / 重建).
 */
export interface CardActions {
  onVersions: (p: ProjectRow) => void;
  onPublish: (p: ProjectRow) => void;
  onExport: (p: ProjectRow) => void;
  onChanged: () => void;
}

export function Cover({ src, alt, className }: { src?: string; alt: string; className?: string }) {
  const [bad, setBad] = useState(false);
  return (
    <div className={`relative overflow-hidden bg-muted ${className ?? ''}`}>
      {src && !bad ? (
        <img src={src} alt={alt} loading="lazy" onError={() => setBad(true)} className="size-full object-cover transition-transform duration-500 group-hover:scale-[1.03]" />
      ) : (
        <div className="flex size-full items-center justify-center bg-gradient-to-br from-primary/25 via-muted to-chart-4/25">
          <Music2 className="size-10 text-muted-foreground/60" />
        </div>
      )}
    </div>
  );
}

export default function ProjectCard({ p, onVersions, onPublish, onExport, onChanged }: { p: ProjectRow } & CardActions) {
  const [building, setBuilding] = useState(false);
  const b = p.last_build;
  const rebuild = async () => {
    setBuilding(true);
    try {
      const r = await hubApi.rebuild(p.url);
      toast.success(`${p.song} 已重建`, { description: r.ms ? `${r.ms} ms` : undefined });
    } catch (e) {
      toast.error(`${p.song} 重建失败`, { description: (e as Error).message });
    } finally {
      setBuilding(false);
      onChanged();
    }
  };
  return (
    <Card className="group gap-0 overflow-hidden py-0" data-testid="project-card">
      <a href={p.url} target="_blank" rel="noreferrer" className="relative block">
        <Cover src={p.cover} alt={p.song} className="aspect-video w-full" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent p-3 pt-10">
          <div className="truncate text-xs text-white/70">{p.anime}</div>
          <div className="line-clamp-2 text-base font-semibold leading-snug text-white">{p.song}</div>
        </div>
        {p.viewers > 0 && (
          <Badge className="absolute top-2 right-2" variant="secondary" dot="info" live><Eye />{p.viewers} 人在看</Badge>
        )}
      </a>
      <div className="flex flex-1 flex-col gap-2.5 p-3">
        <div className="flex flex-wrap items-center gap-1.5">
          <Badge variant={p.kfx ? 'default' : 'secondary'}>{p.ass}</Badge>
          {p.size_mb != null ? <Badge variant="outline">{mb(p.size_mb)}</Badge> : <Badge variant="destructive">还没有成品</Badge>}
          {p.published.length > 0 && <Badge variant="outline" dot="success">已发布</Badge>}
          {(p.building || building) && <Badge variant="outline" dot="warning" live>重建中</Badge>}
          {!p.building && b?.ok && <Badge variant="outline"><CircleCheck className="text-success" />重建 {b.ms} ms</Badge>}
          {!p.building && b && !b.ok && <Badge variant="destructive"><CircleX />重建失败</Badge>}
          {p.stale && !p.building && (
            <Tooltip>
              <TooltipTrigger asChild><Badge variant="outline" dot="warning">待重建</Badge></TooltipTrigger>
              <TooltipContent>设计稿或 kfx 代码比成品新</TooltipContent>
            </Tooltip>
          )}
        </div>
        {b && !b.ok && b.errors?.length ? (
          <pre className="max-h-20 overflow-auto whitespace-pre-wrap rounded-md bg-destructive/10 p-2 text-xs text-destructive">{b.errors.slice(0, 4).join('\n')}</pre>
        ) : null}
        <div className="text-xs text-muted-foreground" title={stamp(p.edited_ts)}>
          最近编辑 {ago(p.edited_ts)}{p.edited_file ? <> · <span >{p.edited_file}</span></> : null}
        </div>
        <div className="mt-auto flex flex-wrap items-center gap-1">
          <Button type="button" size="xs" variant="ghost" onClick={() => onVersions(p)}><History />版本 {p.versions}</Button>
          <Button type="button" size="xs" variant="ghost" onClick={() => onPublish(p)} disabled={p.size_mb == null}><Send />发布</Button>
          <Button type="button" size="xs" variant="ghost" onClick={() => onExport(p)} disabled={p.size_mb == null}><Film />导出</Button>
          {p.kfx && (
            <Button type="button" size="xs" variant="ghost" onClick={rebuild} disabled={building || p.building}>
              {building ? <Spin /> : <RefreshCw />}重建
            </Button>
          )}
          <span className="flex-1" />
          <Button type="button" size="xs" asChild><a href={p.url} target="_blank" rel="noreferrer"><SquareArrowOutUpRight />打开</a></Button>
        </div>
      </div>
    </Card>
  );
}
