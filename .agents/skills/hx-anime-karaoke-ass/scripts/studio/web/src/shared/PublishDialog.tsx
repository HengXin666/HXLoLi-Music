import { useEffect, useState } from 'react';
import { CircleAlert, Send } from 'lucide-react';
import { toast } from 'sonner';
import { Alert, AlertDescription, AlertTitle } from '@hx/ui/ui/alert';
import { Button } from '@hx/ui/ui/button';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@hx/ui/ui/dialog';
import { Input } from '@hx/ui/ui/input';
import { Label } from '@hx/ui/ui/label';
import { Spin } from '@hx/ui/ui/spin';
import { Switch } from '@hx/ui/ui/switch';
import { hubApi, type PublishPlan } from './hubApi';

/*
 * 发布到 static/music/<番>/<名字>.ass. 同名已存在时旧文件改名 .ass.bak-<时间> (不覆盖, 不删), 没有音频 / 封面时顺带复制,
 * 默认跑一次 make.sh 重新生成 playlist. 先 GET 预览计划, 名字改了重新预览, 确认后才 POST.
 */
export interface PublishTarget { anime: string; song: string; rel?: string; label?: string }

export default function PublishDialog({ target, onClose, onDone }: { target: PublishTarget | null; onClose: () => void; onDone?: () => void }) {
  const [plan, setPlan] = useState<PublishPlan | null>(null);
  const [name, setName] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [opt, setOpt] = useState({ copy_audio: true, copy_cover: true, playlist: true });
  useEffect(() => {
    if (!target) return;
    setPlan(null);
    setErr('');
    hubApi.publishPlan(target.anime, target.song, target.rel).then((p) => { setPlan(p); setName(p.name); }).catch((e: Error) => setErr(e.message));
  }, [target]);
  useEffect(() => {
    if (!target || !plan || name === plan.name || !name.trim()) return;
    const id = window.setTimeout(() => {
      hubApi.publishPlan(target.anime, target.song, target.rel, name).then((p) => { setPlan(p); setErr(''); }).catch((e: Error) => setErr(e.message));
    }, 350);
    return () => window.clearTimeout(id);
  }, [name, plan, target]);

  const go = async () => {
    if (!target || !plan) return;
    setBusy(true);
    try {
      const r = await hubApi.publish({ a: target.anime, s: target.song, rel: plan.src, name: plan.name, ...opt });
      if (r.ok) toast.success(`已发布 ${r.plan.target}`, { description: r.done.join(' · ') });
      else toast.error(r.error ?? '发布失败', { description: r.log });
      onDone?.();
      onClose();
    } catch (e) {
      toast.error('发布失败', { description: (e as Error).message });
    } finally {
      setBusy(false);
    }
  };

  return (
    <Dialog open={!!target} onOpenChange={(o) => !o && !busy && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2"><Send className="size-4" />发布到发布库</DialogTitle>
          <DialogDescription>{target ? `${target.anime} / ${target.song}` : ''}{target?.label ? ` · ${target.label}` : ''}</DialogDescription>
        </DialogHeader>
        {err && <p className="text-sm text-destructive">{err}</p>}
        {!plan && !err && <div className="flex justify-center py-6"><Spin /></div>}
        {plan && (
          <div className="flex flex-col gap-4">
            <div className="grid gap-1.5">
              <Label htmlFor="pub-name">发布名 (不含 .ass)</Label>
              <Input id="pub-name" value={name} onChange={(e) => setName(e.target.value)} list="pub-existing" autoComplete="off" />
              <datalist id="pub-existing">{plan.existing.map((x) => <option key={x} value={x} />)}</datalist>
              <p className="truncate text-xs text-muted-foreground" title={plan.target}>{plan.target}</p>
            </div>
            {plan.exists && (
              <Alert>
                <CircleAlert />
                <AlertTitle>同名文件已存在</AlertTitle>
                <AlertDescription>旧文件会改名为 .ass.bak-&lt;时间&gt; 留在原目录, 不会被覆盖.</AlertDescription>
              </Alert>
            )}
            <div className="grid gap-3 rounded-lg border p-3">
              <Toggle id="pub-audio" label={plan.audio ? `复制音频 ${plan.audio.split('/').pop()}` : '音频: 发布库已有'}
                on={opt.copy_audio && !!plan.audio} disabled={!plan.audio} set={(v) => setOpt({ ...opt, copy_audio: v })} />
              <Toggle id="pub-cover" label={plan.cover ? `复制封面 ${plan.cover.split('/').pop()}` : '封面: 发布库已有或找不到'}
                on={opt.copy_cover && !!plan.cover} disabled={!plan.cover} set={(v) => setOpt({ ...opt, copy_cover: v })} />
              <Toggle id="pub-pl" label="发布后运行 make.sh (重新生成 playlist)" on={opt.playlist} set={(v) => setOpt({ ...opt, playlist: v })} />
            </div>
            <p className="truncate text-xs text-muted-foreground" title={plan.src}>来源 {plan.src}</p>
          </div>
        )}
        <DialogFooter>
          <Button type="button" variant="ghost" onClick={onClose} disabled={busy}>取消</Button>
          <Button type="button" onClick={go} disabled={!plan || busy || !!err}>{busy ? <Spin /> : <Send />}发布</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function Toggle({ id, label, on, disabled, set }: { id: string; label: string; on: boolean; disabled?: boolean; set: (v: boolean) => void }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <Label htmlFor={id} className="min-w-0 truncate font-normal" title={label}>{label}</Label>
      <Switch id={id} checked={on} disabled={disabled} onCheckedChange={set} />
    </div>
  );
}
