import { defineConfig } from '@playwright/test';

/**
 * CampusOverflow 端到端测试配置。
 *
 * 本地：默认用系统 Edge（不下载浏览器，避免网络问题）；可通过 E2E_CHANNEL 覆盖（chrome / msedge / chromium）。
 * CI：用 Playwright 自带的 chromium（npx playwright install --with-deps chromium）。
 * 目标地址：本地 Vite 开发服务器 http://localhost:5173；编排栈用 http://localhost（co-web）。
 */
const channel = process.env.E2E_CHANNEL || (process.env.CI ? undefined : 'msedge');

export default defineConfig({
  testDir: './tests',
  timeout: 90_000,
  expect: { timeout: 15_000 },
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
    ['junit', { outputFile: 'test-results/junit.xml' }],
  ],
  use: {
    baseURL: process.env.E2E_BASE_URL || 'http://localhost:5173',
    channel,
    viewport: { width: 1440, height: 900 },
    locale: 'zh-CN',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'off',
  },
});
