import { useEffect, useRef, useState } from 'react';
import { CircleAlert, Download, Film } from 'lucide-react';
import { toast } from 'sonner';
import { Alert, AlertDescription } from '@hx/ui/ui/alert';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@hx/ui/ui/dialog';
import { Label } from '@hx/ui/ui/label';
import { Progress } from '@hx/ui/ui/progress';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@hx/ui/ui/select';
import { Spin } from '@hx/ui/ui/spin';
import { baseName } from './format';
import { hubApi, type AudioOpt, type ExportJob, type ExportOptions, type VideoOpt } from './hubApi';

/*
 * 内封导出: MV 视频流 + 音频流原样复制, ASS 作字幕轨, 用到的字体作附件, 封装成 mkv (dev/<番>/<歌>/export/).
 * 默认选台子的时间轴 (base.mp4 + 台子放的音频), 字幕就是对着它们调的; 换别的源会提示可能错位, 并标出画质 / 音质最好的一份.
 * 朴素导出: 不转码, 不拉伸画质; 没有 MV 时用黑底.
 */
export interface ExportTarget { anime: string; song: string; rel?: string; label?: string }
const NONE = '__none__';

const vLabel = (v: VideoOpt) => `${baseName(v.rel)} · ${v.w}x${v.h} ${v.codec} ${v.mbps} Mbps`;
const aLabel = (a: AudioOpt) => `${baseName(a.rel)} · ${a.codec}${a.lossless ? ' 无损' : ''} ${a.rate / 1000} kHz${a.kbps ? ` ${a.kbps} kbps` : ''}`;

export default function ExportDialog({ target, onClose }: { target: ExportTarget | null; onClose: () => void }) {
  const [opts, setOpts] = useState<ExportOptions | null>(null);
  const [err, setErr] = useState('');
  const [video, setVideo] = useState<string>(NONE);
  const [audio, setAudio] = useState<string>('');
  const [job, setJob] = useState<ExportJob | null>(null);
  const timer = useRef<number>(0);
  useEffect(() => {
    if (!target) return;
    setOpts(null);
    setErr('');
    setJob(null);
    hubApi.exportOptions(target.anime, target.song, target.rel).then((o) => {
      setOpts(o);
      setVideo(o.video ?? NONE);
      setAudio(o.audio ?? '');
    }).catch((e: Error) => setErr(e.message));
  }, [target]);
  useEffect(() => () => window.clearInterval(timer.current), []);

  const start = async () => {
    if (!target || !opts) return;
    try {
      const j = await hubApi.exportStart({ a: target.anime, s: target.song, rel: opts.ass, video: video === NONE ? null : video, audio });
      setJob(j);
      window.clearInterval(timer.current);
      timer.current = window.setInterval(async () => {
        const n = await hubApi.job(j.id).catch(() => null);
        if (!n) return;
        setJob(n);
        if (n.status !== 'running') {
          window.clearInterval(timer.current);
          if (n.status === 'done') toast.success(`导出完成 ${baseName(n.out)}`, { description: `${n.size_mb} MB` });
          else toast.error('导出失败', { description: n.error ?? '' });
        }
      }, 800);
    } catch (e) {
      setErr((e as Error).message);
    }
  };

  const v = opts?.videos.find((x) => x.rel === video);
  const a = opts?.audios.find((x) => x.rel === audio);
  const offTimeline = (v && !v.timeline) || (a && !a.timeline);
  const running = job?.status === 'running';
  return (
    <Dialog open={!!target} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2"><Film className="size-4" />导出内封视频 (mkv)</DialogTitle>
          <DialogDescription>{target ? `${target.anime} / ${target.song}` : ''}{target?.label ? ` · ${target.label}` : ''}</DialogDescription>
        </DialogHeader>
        {err && <p className="text-sm text-destructive">{err}</p>}
        {!opts && !err && <div className="flex justify-center py-6"><Spin /></div>}
        {opts && (
          <div className="flex flex-col gap-4">
            <div className="grid gap-1.5">
              <Label>视频</Label>
              <Select value={video} onValueChange={setVideo} disabled={running}>
                <SelectTrigger className="w-full"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {opts.videos.map((x) => (
                    <SelectItem key={x.rel} value={x.rel}>{vLabel(x)}{x.timeline ? ' · 时间轴' : ''}{x.rel === opts.best_video ? ' · 画质最高' : ''}</SelectItem>
                  ))}
                  <SelectItem value={NONE}>不用 MV (黑底 1080p)</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-1.5">
              <Label>音频</Label>
              <Select value={audio} onValueChange={setAudio} disabled={running}>
                <SelectTrigger className="w-full"><SelectValue placeholder="没有音频" /></SelectTrigger>
                <SelectContent>
                  {opts.audios.map((x) => (
                    <SelectItem key={x.rel} value={x.rel}>{aLabel(x)}{x.timeline ? ' · 时间轴' : ''}{x.rel === opts.best_audio ? ' · 音质最好' : ''}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            {offTimeline && (
              <Alert variant="warning">
                <CircleAlert />
                <AlertDescription>选了台子时间轴以外的源. 字幕是对着时间轴调的, 换源前先确认两者开头对齐, 否则整段会偏.</AlertDescription>
              </Alert>
            )}
            <div className="flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground">
              <Badge variant="secondary">字幕 {baseName(opts.ass)}</Badge>
              <Badge variant="secondary">字体附件 {opts.fonts.length}</Badge>
              <span className="truncate" title={opts.out}>{opts.out}</span>
            </div>
            {job && (
              <div className="grid gap-2 rounded-lg border p-3">
                <div className="flex items-center justify-between text-sm">
                  <span>{job.status === 'running' ? '封装中' : job.status === 'done' ? `完成 · ${job.size_mb} MB` : '失败'}</span>
                  <span className="text-xs text-muted-foreground">{Math.round(job.progress * 100)}%</span>
                </div>
                <Progress value={job.progress * 100} tone={job.status === 'error' ? 'destructive' : job.status === 'done' ? 'success' : 'default'} />
                {job.status === 'error' && <pre className="max-h-32 overflow-auto whitespace-pre-wrap text-xs text-destructive">{job.error}{'\n'}{job.log}</pre>}
              </div>
            )}
          </div>
        )}
        <DialogFooter>
          <Button type="button" variant="ghost" onClick={onClose}>关闭</Button>
          {job?.status === 'done' && job.url ? (
            <Button type="button" asChild><a href={job.url} download><Download />下载</a></Button>
          ) : (
            <Button type="button" onClick={start} disabled={!opts || !audio || running}>{running ? <Spin /> : <Film />}开始导出</Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
