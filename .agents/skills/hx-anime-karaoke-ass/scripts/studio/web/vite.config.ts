import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';

// 开发: vite dev 把接口与资源代理到 python 服务 (scripts/studio/server/app.py, 默认 5199).
// 运行: python 服务直接发 dist/, 不需要 node. 两个入口: index.html = 单首歌的台子, hub.html = 首页 (工程 / 发布库).
/*
 * Agent Notes: studio 前端构建 (dist/ 由 python 服务直接发)
 * .agents/notes/implemented/feature/2026-11-09-karaoke-studio.md
 * Agent Notes: 验收台接入 HX-UI + 首页 (封面 / 版本 / 发布 / 内封导出)
 * .agents/notes/implemented/feature/2026-11-27-studio-hub-hxui.md
 */
const API = process.env.HX_STUDIO_API ?? 'http://127.0.0.1:5199';

// 展示版 (GitHub Pages): vite build --mode pages -> dist-pages/, 站点在仓库子路径 (HX_PAGES_BASE, 默认 /HXLoLi-Music/);
// 再由 server/pages_export.py 把发布库每首歌的接口存成文件. 见 base.ts 的 PAGES.
export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss()],
  base: mode === 'pages' ? (process.env.HX_PAGES_BASE ?? '/HXLoLi-Music/') : '/',
  server: {
    port: 5198,
    proxy: {
      '/api/watch': { target: API.replace(/^http/, 'ws'), ws: true },
      '/api': API,
      '/s/': API,
      '/media': API,
      '/octopus': API,
      '/fonts': API,
    },
  },
  build: {
    outDir: mode === 'pages' ? 'dist-pages' : 'dist',
    emptyOutDir: true,
    sourcemap: false,
    chunkSizeWarningLimit: 900,
    rollupOptions: { input: { main: resolve(__dirname, 'index.html'), hub: resolve(__dirname, 'hub.html') } },
  },
}));
