import './lib/base';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { MotionProvider } from '@hx/ui/motion';
import { Toaster } from '@hx/ui/ui/sonner';
import { TooltipProvider } from '@hx/ui/ui/tooltip';
import { ThemeProvider } from '@hx/ui/theme';
import './global.css';
import App from './components/App';
import { clock } from './lib/clock';
import { useStore } from './lib/store';

// 调试/测试钩子 (Playwright 用来读状态, 不用来驱动操作: 操作一律走真实鼠标键盘)
/*
 * Agent Notes: studio 入口; __hx 只给 Playwright 读状态
 * .agents/notes/implemented/feature/2026-11-09-karaoke-studio.md
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
const hook = { store: useStore, clock };
(window as unknown as { __hx: unknown }).__hx = hook;

// 台子只有暗色 (画布配色按暗底调过), 主题固定 dark, 不跟首页的亮暗切换走
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider defaultMode="dark" storageKey="hx-studio-stage-theme">
      <MotionProvider>
        <TooltipProvider delayDuration={300}>
          <App />
          <Toaster richColors position="bottom-right" />
        </TooltipProvider>
      </MotionProvider>
    </ThemeProvider>
  </StrictMode>,
);
