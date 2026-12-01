import { useEffect, useState } from 'react';
import { Archive, ExternalLink, FileClock, Film, History, Send, Sparkles } from 'lucide-react';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@hx/ui/ui/sheet';
import { Skeleton } from '@hx/ui/ui/skeleton';
import { ago, mb, stamp } from './format';
import { hubApi, type Version, type VersionKind } from './hubApi';

/*
 * 一首歌的全部 ASS 版本 (当前成品 / 工程里的变体 / saved- backup- 快照 / 发布库与其备份), 新的在前, 第一份标最近编辑.
 * 每份都能打开 (历史版本只读) / 发布 / 导出. 首页卡片和台子顶栏共用.
 */
const KIND: Record<VersionKind, { label: string; icon: typeof History }> = {
  current: { label: '当前成品', icon: Sparkles },
  variant: { label: '工程变体', icon: FileClock },
  snapshot: { label: '快照', icon: History },
  backup: { label: '备份', icon: Archive },
  published: { label: '已发布', icon: Send },
};

export interface VersionAction { onPublish?: (v: Version) => void; onExport?: (v: Version) => void }

export default function VersionsSheet({ anime, song, open, onOpenChange, currentUrl, onPublish, onExport }: {
  anime: string; song: string; open: boolean; onOpenChange: (o: boolean) => void; currentUrl?: string;
} & VersionAction) {
  const [rows, setRows] = useState<Version[] | null>(null);
  const [err, setErr] = useState('');
  useEffect(() => {
    if (!open) return;
    setRows(null);
    setErr('');
    hubApi.versions(anime, song).then(setRows).catch((e: Error) => setErr(e.message));
  }, [open, anime, song]);
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-lg">
        <SheetHeader className="border-b">
          <SheetTitle className="flex items-center gap-2"><History className="size-4" />版本历史</SheetTitle>
          <SheetDescription>{anime} / {song}</SheetDescription>
        </SheetHeader>
        <div className="min-h-0 flex-1 overflow-y-auto">
          <div className="flex flex-col gap-2 p-4">
            {err && <p className="text-sm text-destructive">{err}</p>}
            {!rows && !err && Array.from({ length: 4 }, (_, i) => <Skeleton key={i} className="h-20 w-full" />)}
            {rows?.length === 0 && <p className="text-sm text-muted-foreground">还没有任何 ASS</p>}
            {rows?.map((v) => <VersionRow key={v.rel} v={v} here={!!currentUrl && decodeURIComponent(currentUrl) === decodeURIComponent(v.url)} onPublish={onPublish} onExport={onExport} />)}
          </div>
        </div>
      </SheetContent>
    </Sheet>
  );
}

function VersionRow({ v, here, onPublish, onExport }: { v: Version; here: boolean } & VersionAction) {
  const K = KIND[v.kind];
  const Icon = K.icon;
  return (
    <div className="group rounded-lg border bg-card p-3 data-[here=true]:border-primary" data-here={here} data-testid="version-row">
      <div className="flex items-start gap-3">
        <Icon className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
        <div className="min-w-0 flex-1">
          <div className="truncate text-sm font-medium" title={v.rel}>{v.label}</div>
          <div className="mt-1 flex flex-wrap items-center gap-1.5">
            <Badge variant={v.kind === 'current' ? 'default' : 'secondary'}>{K.label}</Badge>
            {v.latest && <Badge variant="outline" dot="success">最近编辑</Badge>}
            {here && <Badge variant="outline" dot="info">正在看</Badge>}
            <span className="text-xs text-muted-foreground" title={stamp(v.mtime)}>{ago(v.mtime)} · {mb(v.size_mb)}</span>
          </div>
          <div className="mt-1 truncate text-[11px] text-muted-foreground" title={v.rel}>{v.rel}</div>
        </div>
      </div>
      <div className="mt-2 flex flex-wrap justify-end gap-1.5">
        {onExport && v.kind !== 'published' && (
          <Button type="button" size="xs" variant="ghost" onClick={() => onExport(v)}><Film />导出</Button>
        )}
        {onPublish && v.kind !== 'published' && (
          <Button type="button" size="xs" variant="ghost" onClick={() => onPublish(v)}><Send />发布</Button>
        )}
        <Button type="button" size="xs" variant={here ? 'secondary' : 'outline'} asChild>
          <a href={v.url} target={here ? undefined : '_blank'} rel="noreferrer"><ExternalLink />{v.kind === 'current' ? '打开' : '只读打开'}</a>
        </Button>
      </div>
    </div>
  );
}
