// 资产管理参照应用浏览器 E2E（可重复执行，需先启动后端与前端 dev/preview 且数据库为空/隔离）。
// 环境变量：
//   MV_E2E_BASE_URL            前端地址，默认 http://127.0.0.1:5173/
//   MV_E2E_ADMIN_PASSWORD      管理员明文口令（或使用 MV_LOCAL_ADMIN_PASSWORD）
//   MV_E2E_EVIDENCE_DIR        证据输出目录，默认 <系统临时目录>/mv-e2e-evidence
//   PLAYWRIGHT_MODULE          playwright-core / playwright 模块路径，默认按模块名解析
//   CHROME_PATH                浏览器可执行文件路径，可选（缺省用 Playwright 自带浏览器）
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

function loadPlaywright() {
  const candidates = [process.env.PLAYWRIGHT_MODULE, 'playwright-core', 'playwright'].filter(Boolean);
  for (const candidate of candidates) {
    try {
      return require(candidate);
    } catch (error) {
      // 尝试下一个候选项
    }
  }
  throw new Error('Playwright not found: set PLAYWRIGHT_MODULE to playwright-core/playwright module path');
}

const { chromium } = loadPlaywright();
const EVIDENCE = process.env.MV_E2E_EVIDENCE_DIR || path.join(os.tmpdir(), 'mv-e2e-evidence');
fs.mkdirSync(EVIDENCE, { recursive: true });
const APP = process.env.MV_E2E_BASE_URL || 'http://127.0.0.1:5173/';
const password = process.env.MV_E2E_ADMIN_PASSWORD || process.env.MV_LOCAL_ADMIN_PASSWORD;
if (!password) {
  throw new Error('MV_E2E_ADMIN_PASSWORD (or MV_LOCAL_ADMIN_PASSWORD) is required');
}

function assert(condition, message) {
  if (!condition) throw new Error('ASSERT FAILED: ' + message);
}

(async () => {
  const launchOptions = { headless: true };
  if (process.env.CHROME_PATH) launchOptions.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(launchOptions);
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await context.newPage();
  const consoleMessages = [];
  const pageErrors = [];
  const apiRequests = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error' || msg.type() === 'warning') consoleMessages.push({ type: msg.type(), text: msg.text() });
  });
  page.on('pageerror', (err) => pageErrors.push(String(err)));
  page.on('request', (req) => {
    if (req.url().includes('/api/v1/')) {
      const headers = req.headers();
      apiRequests.push({
        method: req.method(),
        url: req.url().replace(APP.replace(/\/$/, ''), ''),
        xsrf: Boolean(headers['x-xsrf-token']),
        idempotencyKey: Boolean(headers['idempotency-key']),
      });
    }
  });
  const result = { steps: [], screenshots: [] };
  const step = (name, detail = {}) => { result.steps.push({ name, ...detail }); };

  await page.goto(APP, { waitUntil: 'networkidle' });
  await page.getByText('登录管理后台').waitFor();
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-01-login.png') });
  result.screenshots.push('e2e-01-login.png');
  step('login-page-rendered');

  // 登录失败反馈
  await page.getByLabel('用户名').fill('admin');
  await page.getByLabel('密码').fill('wrong-password');
  await page.getByRole('button', { name: '登录' }).click();
  await page.getByText('登录失败').first().waitFor();
  const loginErrorText = await page.locator('.mv-alert').first().innerText();
  assert(loginErrorText.includes('登录失败'), 'login error alert');
  step('login-failure-feedback', { hasAlert: true });

  // 正确登录 -> 空态
  await page.getByLabel('密码').fill(password);
  await page.getByRole('button', { name: '登录' }).click();
  await page.getByRole('heading', { name: '资产管理' }).waitFor();
  await page.getByText('暂无资产').first().waitFor();
  await page.getByText('当前用户：admin').waitFor();
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-02-empty-list.png') });
  result.screenshots.push('e2e-02-empty-list.png');
  step('login-success-and-empty-state');

  // 新建表单校验
  await page.getByRole('button', { name: '新建资产' }).first().click();
  await page.getByRole('heading', { name: '新建资产' }).waitFor();
  await page.getByRole('button', { name: '创建资产' }).click();
  await page.getByText('请输入资产编号').waitFor();
  await page.getByText('请输入资产名称').waitFor();
  await page.getByText('请输入资产分类').waitFor();
  step('create-form-validation');

  // 创建资产
  await page.getByLabel('资产编号').fill('AST-001');
  await page.getByLabel('资产名称').fill('ThinkPad X1');
  await page.getByLabel('资产分类').fill('Laptop');
  await page.getByLabel('存放位置').fill('HQ-3F');
  await page.getByLabel('责任人').fill('alice');
  await page.getByRole('button', { name: '创建资产' }).click();
  await page.getByRole('heading', { name: 'ThinkPad X1' }).waitFor();
  await page.getByText('资产编号：AST-001').waitFor();
  await page.getByText('v0').waitFor();
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-03-detail-created.png') });
  result.screenshots.push('e2e-03-detail-created.png');
  step('asset-created');

  // 幂等重放契约：同键同请求重放保留 201/Content-Type/响应体且不重执行；同键异请求 409
  const idemKey = 'e2e-idem-' + Date.now();
  const replayResult = await page.evaluate(async (key) => {
    const csrf = decodeURIComponent((document.cookie.split('; ').find((c) => c.startsWith('XSRF-TOKEN=')) || '').slice('XSRF-TOKEN='.length));
    const post = (body, k) => fetch('/api/v1/admin/assets', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json', 'X-XSRF-TOKEN': csrf, 'Idempotency-Key': k },
      body: JSON.stringify(body),
    }).then(async (r) => ({ status: r.status, contentType: r.headers.get('content-type'), body: await r.json() }));
    const payload = { code: 'E2E-IDEM-1', name: 'Idempotent Asset', category: 'Laptop' };
    const first = await post(payload, key);
    const second = await post(payload, key);
    const conflict = await post({ ...payload, name: 'Changed Intent' }, key);
    return { first, second, conflict };
  }, idemKey);
  assert(replayResult.first.status === 201, 'first idempotent create status 201, got ' + replayResult.first.status);
  assert(replayResult.second.status === 201, 'replay must keep 201, got ' + replayResult.second.status);
  assert((replayResult.second.contentType || '').includes('application/json'), 'replay keeps content type');
  assert(replayResult.first.body.data.id === replayResult.second.body.data.id, 'replay must return same asset id');
  assert(JSON.stringify(replayResult.first.body.data) === JSON.stringify(replayResult.second.body.data), 'replay returns identical body');
  assert(replayResult.conflict.status === 409, 'same key different request must be 409, got ' + replayResult.conflict.status);
  step('idempotency-replay-contract', {
    firstStatus: replayResult.first.status,
    replayStatus: replayResult.second.status,
    conflictStatus: replayResult.conflict.status,
    contentType: replayResult.second.contentType,
  });

  // 状态流转 IDLE -> IN_USE
  await page.getByLabel('目标状态').selectOption('IN_USE');
  await page.getByRole('button', { name: '更新状态' }).click();
  await page.getByText('状态已更新为「使用中」').waitFor();
  await page.getByText('v1').waitFor();
  const badgeText = await page.locator('.mv-badge').first().innerText();
  assert(badgeText.includes('使用中'), 'status badge updated to IN_USE, got ' + badgeText);
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-04-detail-status-changed.png') });
  result.screenshots.push('e2e-04-detail-status-changed.png');
  step('status-transition', { status: 'IN_USE' });

  // 编辑资产
  await page.getByRole('button', { name: '编辑资产' }).click();
  await page.getByRole('heading', { name: '编辑资产' }).waitFor();
  assert((await page.getByLabel('资产编号').inputValue()) === 'AST-001', 'edit prefilled code');
  assert((await page.getByLabel('资产名称').inputValue()) === 'ThinkPad X1', 'edit prefilled name');
  await page.getByLabel('资产名称').fill('ThinkPad X1 Carbon');
  await page.getByLabel('责任人').fill('bob');
  await page.getByRole('button', { name: '保存修改' }).click();
  await page.getByRole('heading', { name: 'ThinkPad X1 Carbon' }).waitFor();
  await page.getByText('v2').waitFor();
  await page.getByText('bob').waitFor();
  step('asset-edited');

  // 返回列表 + 查询筛选
  await page.getByRole('button', { name: '返回列表' }).click();
  await page.getByRole('heading', { name: '资产管理' }).waitFor();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  await page.getByRole('cell', { name: 'ThinkPad X1 Carbon' }).waitFor();
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-05-list.png') });
  result.screenshots.push('e2e-05-list.png');
  step('list-rendered');

  await page.getByLabel('关键字').fill('carbon');
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  step('keyword-search-hit');

  await page.getByLabel('关键字').fill('no-such-asset');
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByText('未找到匹配的资产').waitFor();
  await page.getByText('重置筛选').waitFor();
  step('keyword-search-empty');
  await page.getByRole('button', { name: '重置筛选' }).click();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  step('filter-reset');

  // 状态筛选空态
  await page.getByLabel('状态').selectOption('RETIRED');
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByText('未找到匹配的资产').waitFor();
  await page.getByRole('button', { name: '重置', exact: true }).click();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  step('status-filter-reset');

  // 加载态（延迟响应）
  await page.route('**/api/v1/admin/assets?**', async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 800));
    await route.continue();
  });
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByText('正在加载资产列表…').waitFor();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  await page.unroute('**/api/v1/admin/assets?**');
  step('loading-state');

  // 错误态（500 包络）
  await page.route('**/api/v1/admin/assets?**', (route) => route.fulfill({
    status: 500,
    contentType: 'application/json',
    body: JSON.stringify({ code: 100001, message: '系统内部错误', data: null }),
  }));
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByText('加载资产列表失败').waitFor();
  await page.getByText('系统内部错误').first().waitFor();
  await page.getByRole('button', { name: '重试' }).waitFor();
  step('error-state');
  await page.unroute('**/api/v1/admin/assets?**');
  await page.getByRole('button', { name: '重试' }).click();
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  step('error-retry-recovers');

  // 权限拒绝态（403 包络）
  await page.route('**/api/v1/admin/assets?**', (route) => route.fulfill({
    status: 403,
    contentType: 'application/json',
    body: JSON.stringify({ code: 100006, message: '无访问权限', data: null }),
  }));
  await page.getByRole('button', { name: '查询' }).click();
  await page.getByText('当前账号没有查看资产列表的权限').waitFor();
  step('forbidden-state');
  await page.unroute('**/api/v1/admin/assets?**');
  await page.reload({ waitUntil: 'networkidle' });
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  step('forbidden-reload-recovers');

  // 不存在详情
  await page.goto(APP + '#/assets/999999', { waitUntil: 'networkidle' });
  await page.getByText('资产不存在').waitFor();
  await page.screenshot({ path: path.join(EVIDENCE, 'e2e-06-not-found.png') });
  result.screenshots.push('e2e-06-not-found.png');
  step('detail-not-found');

  // 浏览器内 CSRF 负例：不携带 X-XSRF-TOKEN 的写请求被拒绝
  await page.goto(APP + '#/assets', { waitUntil: 'networkidle' });
  await page.getByRole('cell', { name: 'AST-001' }).waitFor();
  const csrfNegative = await page.evaluate(async () => {
    const response = await fetch('/api/v1/admin/assets', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json', 'Idempotency-Key': 'browser-csrf-negative' },
      body: JSON.stringify({ code: 'CSRF-BROWSER', name: 'No Token', category: 'Laptop' }),
    });
    return { status: response.status, body: await response.json() };
  });
  assert(csrfNegative.status === 403 && csrfNegative.body.code === 100006, 'browser csrf negative');
  step('browser-csrf-negative', { status: csrfNegative.status, code: csrfNegative.body.code });

  // 退出登录 -> 未认证负例
  await page.getByRole('button', { name: '退出登录' }).click();
  await page.getByText('登录管理后台').waitFor();
  const unauthenticated = await page.evaluate(async () => {
    const response = await fetch('/api/v1/admin/assets', { credentials: 'include' });
    return { status: response.status, body: await response.json() };
  });
  assert(unauthenticated.status === 401 && unauthenticated.body.code === 100003, 'unauthenticated negative');
  step('logout-and-unauthenticated-negative', { status: unauthenticated.status, code: unauthenticated.body.code });

  const writeRequests = apiRequests.filter((r) => r.method === 'POST' || r.method === 'PUT');
  const sessionPostsOk = writeRequests.filter((r) => r.url.endsWith('/admin/sessions')).every((r) => !r.idempotencyKey && r.xsrf);
  const assetPostsWithCsrfOk = writeRequests
    .filter((r) => r.url.includes('/admin/assets') && r.method === 'POST' && r.xsrf)
    .every((r) => r.idempotencyKey);
  const assetPutsOk = writeRequests
    .filter((r) => r.url.includes('/admin/assets') && r.method === 'PUT')
    .every((r) => r.xsrf);
  assert(sessionPostsOk && assetPostsWithCsrfOk && assetPutsOk, 'admin writes must carry CSRF, asset POSTs require Idempotency-Key, login is exempt from idempotency: ' + JSON.stringify(writeRequests));
  step('network-headers-verified', { writeRequestCount: writeRequests.length });

  result.consoleMessages = consoleMessages;
  result.pageErrors = pageErrors;
  result.apiRequestCount = apiRequests.length;
  result.writeRequests = writeRequests;
  result.ok = pageErrors.length === 0;
  fs.writeFileSync(path.join(EVIDENCE, 'e2e-result.json'), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ ok: result.ok, steps: result.steps.length, consoleMessages, pageErrors, apiRequestCount: result.apiRequestCount }, null, 2));
  await browser.close();
  if (pageErrors.length > 0) process.exitCode = 1;
})().catch((err) => {
  console.error(err.stack || String(err));
  process.exit(1);
});
