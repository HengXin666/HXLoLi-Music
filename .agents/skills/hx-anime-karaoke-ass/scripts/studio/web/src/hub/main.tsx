import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { MotionProvider } from '@hx/ui/motion';
import { Toaster } from '@hx/ui/ui/sonner';
import { TooltipProvider } from '@hx/ui/ui/tooltip';
import { ThemeProvider } from '@hx/ui/theme';
import './hub.css';
import HubApp from './HubApp';

/*
 * 验收台首页入口 (hub.html): 工程 + 发布库. 全部建在 HX-UI 2 上.
 */
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider defaultMode="dark" storageKey="hx-studio-theme">
      <MotionProvider>
        <TooltipProvider>
          <HubApp />
          <Toaster richColors position="bottom-right" />
        </TooltipProvider>
      </MotionProvider>
    </ThemeProvider>
  </StrictMode>,
);
