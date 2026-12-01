import { useState } from 'react';
import { Film, History, House, Send } from 'lucide-react';
import { Button } from '@hx/ui/ui/button';
import { Tooltip, TooltipContent, TooltipTrigger } from '@hx/ui/ui/tooltip';
import { BASE, PAGES, SITE } from '../lib/base';
import { useStore } from '../lib/store';
import ExportDialog, { type ExportTarget } from '../shared/ExportDialog';
import PublishDialog, { type PublishTarget } from '../shared/PublishDialog';
import VersionsSheet from '../shared/VersionsSheet';
import type { Version } from '../shared/hubApi';

/*
 * 台子顶栏右侧: 回首页 / 版本历史 / 发布到发布库 / 导出内封视频. 与首页共用同一套对话框 (src/shared).
 * 单工程模式 (--project, 没有 /s/ 前缀) 没有首页接口, 整组不显示.
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
const verOf = () => decodeURIComponent(BASE.split('/')[2] ?? '').startsWith('ver:');

function Tip({ tip, children }: { tip: string; children: React.ReactNode }) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>{children}</TooltipTrigger>
      <TooltipContent>{tip}</TooltipContent>
    </Tooltip>
  );
}

export function HomeButton() {
  if (!BASE) return null;
  return (
    <Tip tip={PAGES ? '回作品列表' : '回首页 (全部工程 / 发布库)'}>
      <Button type="button" variant="ghost" size="icon-xs" asChild><a href={SITE} aria-label="回首页" data-testid="home-btn"><House /></a></Button>
    </Tip>
  );
}

export default function HubActions() {
  const p = useStore((x) => x.project);
  const [open, setOpen] = useState(false);
  const [pub, setPub] = useState<PublishTarget | null>(null);
  const [exp, setExp] = useState<ExportTarget | null>(null);
  if (!BASE || !p || PAGES) return null;   // 展示版: 没有版本 / 发布 / 导出
  const isStatic = !!p.static;
  const tgt = (v?: Version) => ({ anime: p.anime, song: p.song, rel: v?.rel, label: v?.label });
  const readonlyVer = verOf();
  return (
    <>
      <Tip tip="这首歌的全部 ASS 版本 (最近编辑 / 快照 / 备份 / 已发布)">
        <Button type="button" variant="ghost" size="xs" className="h-5 rounded-full px-2 text-[11px]" onClick={() => setOpen(true)} data-testid="versions-btn">
          <History />版本{readonlyVer ? ' · 只读' : ''}
        </Button>
      </Tip>
      {!isStatic && !readonlyVer && (
        <>
          <Tip tip="把当前成品复制到 static/music (旧的改名备份)">
            <Button type="button" variant="ghost" size="xs" className="h-5 rounded-full px-2 text-[11px]" onClick={() => setPub(tgt())} data-testid="publish-btn"><Send />发布</Button>
          </Tip>
          <Tip tip="MV + 音频 + ASS 字幕 + 字体 封装成 mkv">
            <Button type="button" variant="ghost" size="xs" className="h-5 rounded-full px-2 text-[11px]" onClick={() => setExp(tgt())} data-testid="export-btn"><Film />导出</Button>
          </Tip>
        </>
      )}
      <VersionsSheet anime={p.anime} song={p.song} open={open} onOpenChange={setOpen} currentUrl={`${BASE}/`}
        onPublish={isStatic ? undefined : (v) => setPub(tgt(v))} onExport={isStatic ? undefined : (v) => setExp(tgt(v))} />
      <PublishDialog target={pub} onClose={() => setPub(null)} />
      <ExportDialog target={exp} onClose={() => setExp(null)} />
    </>
  );
}
