import { fileURLToPath } from 'node:url';
import { defineConfig, devices } from '@playwright/test';

const root = fileURLToPath(new URL('../', import.meta.url));
const python = process.platform === 'win32' ? '.venv\\Scripts\\python.exe' : '.venv/bin/python';
const stage5 = process.env.LAMATHO_E2E_PACK15 === '1';
const port = Number(process.env.LAMATHO_E2E_PORT) || (stage5 ? 8018 : 8017);
const baseURL = `http://127.0.0.1:${port}`;
const extensionSpecs = stage5 ? ['*.extension.spec.js'] : [];
// Workers reload the config. Keep the test server's database path shared with its fixtures.
const testDatabase = process.env.LAMATHO_PLAYWRIGHT_DB ??= '.cache/e2e-' + process.pid + '.sqlite3';
if (!/^\.cache\/e2e-\d+\.sqlite3$/.test(testDatabase)) throw new Error('Invalid Playwright test database');

export default defineConfig({
  testDir: './e2e',
  timeout: 60_000,
  expect: { timeout: 8_000 },
  workers: 1,
  use: { baseURL, trace: 'retain-on-failure' },
  webServer: {
    cwd: root,
    command: `${python} -m uvicorn backend.app.main:app --host 127.0.0.1 --port ${port} --no-access-log`,
    env: { LAMATHO_DB: testDatabase, LAMATHO_MODE: 'local_demo',
      LAMATHO_ALLOW_GROQ: '0', LAMATHO_PACK3_DEMO: '1', LAMATHO_PACK15_DEMO: stage5 ? '1' : '0',
      LAMATHO_SECURE_COOKIE: '0', DATABASE_URL: '', LAMATHO_ORIGINS: baseURL },
    url: baseURL + '/api/v1/health', timeout: 30_000, reuseExistingServer: false,
  },
  projects: [
    { name: 'Chrome', testMatch: ['*.desktop.spec.js', '*.voice.spec.js', ...extensionSpecs], use: { ...devices['Desktop Chrome'], channel: 'chrome', viewport: { width: 1280, height: 720 } } },
    { name: 'Chrome mobile', testMatch: ['*.mobile.spec.js', ...extensionSpecs], use: { ...devices['Pixel 7'], channel: 'chrome' } },
    { name: 'Edge', testMatch: ['*.mobile.spec.js', '*.voice.spec.js', ...extensionSpecs], use: { ...devices['Desktop Edge'], channel: 'msedge', viewport: { width: 390, height: 844 }, hasTouch: true } },
  ],
});
