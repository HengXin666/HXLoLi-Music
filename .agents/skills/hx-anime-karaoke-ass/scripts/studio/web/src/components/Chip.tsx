import type { ComponentProps } from 'react';
import { Badge } from '@hx/ui/ui/badge';
import { Button } from '@hx/ui/ui/button';
import { cn } from '@hx/ui/utils';

/*
 * 顶栏状态签: 只读的是 HX-UI Badge, 能点的是 HX-UI Button (ghost xs). 颜色按 data-state 走语义令牌
 * (ready = success, error = destructive, warn / busy = warning, 展开 = primary). data-testid / data-* 原样透传给 e2e.
 */
type State = string | undefined;
const tone = (st: State) =>
  st === 'ready' ? 'text-success' : st === 'error' ? 'text-destructive' : st === 'warn' || st === 'busy' ? 'text-warning' : 'text-muted-foreground';

export function Chip({ className, ...p }: ComponentProps<'span'> & { 'data-state'?: State }) {
  return <Badge variant="outline" className={cn('h-5 max-w-[260px] truncate px-2 text-[11px] font-normal', tone(p['data-state']), p['data-state'] === 'warn' && 'cursor-help', className)} {...p} />;
}

export function ChipButton({ className, ...p }: ComponentProps<'button'> & { 'data-state'?: State }) {
  return (
    <Button type="button" variant="ghost" size="xs"
      className={cn('h-5 rounded-full px-2 text-[11px] font-normal', tone(p['data-state']), p['aria-expanded'] === true && 'bg-accent text-primary', className)} {...p} />
  );
}
