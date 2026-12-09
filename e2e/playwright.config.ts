import { defineConfig, devices } from '@playwright/test';

/**
 * CampusOverflow 端到端测试配置。
 *
 * 前置：前端 http://localhost:5173 与后端 http://localhost:8080 已启动，
 * 且后端以 demo profile 运行（提供演示账号与种子数据）。
 *
 * 环境变量：
 *   E2E_BASE_URL  前端地址，默认 http://localhost:5173
 *   E2E_CHANNEL   浏览器通道，默认 msedge（Windows 自带，无需下载 Chromium）
 *                 可设为 chromium（需先 npx playwright install chromium）或 chrome
 */
export default defineConfig({
  testDir: './tests',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list'], ['html', { outputFolder: 'playwright-report', open: 'never' }]],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? 'http://localhost:5173',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'off',
  },
  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        browserName: 'chromium',
        channel: process.env.E2E_CHANNEL ?? 'msedge',
        viewport: { width: 1440, height: 900 },
      },
    },
  ],
});
