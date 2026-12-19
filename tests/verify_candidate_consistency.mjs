#!/usr/bin/env node
// 候选发行一致性核对：模板 manifest、模板/示例 pom 与 package.json、基线锁、react-kit 版本与锁文件、Dockerfile 基线。
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const violations = [];
const checks = [];

function check(name, condition, detail = '') {
  checks.push({ name, ok: Boolean(condition), detail });
  if (!condition) violations.push({ name, detail });
}

function read(rel) {
  return readFileSync(path.join(ROOT, rel), 'utf8');
}

function json(rel) {
  return JSON.parse(read(rel));
}

function walkPoms(dir, out = []) {
  for (const entry of readdirSync(path.join(ROOT, dir), { withFileTypes: true })) {
    if (['target', 'node_modules', '.git'].includes(entry.name)) continue;
    const rel = dir + '/' + entry.name;
    if (entry.isDirectory()) walkPoms(rel, out);
    else if (entry.name === 'pom.xml') out.push(rel);
  }
  return out;
}

const manifest = json('mv-project-bootstrap/templates/admin-fullstack/manifest.json');
const javaVersion = manifest.assets.java['io.github.xiaoshitou1997:mv-boot-starter'];
const npmAssets = manifest.assets.npm;
const expectedNpm = {
  '@xiaoshitou1997/design-tokens': '1.0.0',
  '@xiaoshitou1997/mui-theme': '0.1.0',
  '@xiaoshitou1997/admin-kit': '0.1.0',
  '@xiaoshitou1997/core': '0.2.0',
  '@xiaoshitou1997/app-shell': '0.3.0',
  '@xiaoshitou1997/test-support': '0.2.0',
  '@mui/material': '9.6.0',
  '@mui/icons-material': '9.6.0',
  '@mui/x-data-grid': '9.20.0',
  '@mui/x-date-pickers': '9.20.0',
  '@mui/x-tree-view': '9.19.0',
  '@emotion/react': '11.14.0',
  '@emotion/styled': '11.14.1',
  dayjs: '1.11.23',
};

check('候选版本为固定发行版（非 SNAPSHOT）', !/SNAPSHOT/i.test(javaVersion) && Object.values(npmAssets).every((v) => !/SNAPSHOT/i.test(v)),
  `java=${javaVersion}`);
check('manifest 资产集合与候选坐标一致', JSON.stringify(npmAssets) === JSON.stringify(expectedNpm), JSON.stringify(npmAssets));

for (const pom of walkPoms('foundation/starter-java')) {
  const text = read(pom);
  check(`${pom} 父/项目版本为 ${javaVersion}`, text.includes(`<version>${javaVersion}</version>`), '');
  check(`${pom} 不含 0.1.0-SNAPSHOT`, !text.includes('0.1.0-SNAPSHOT'), '');
}

const kitRoot = json('foundation/react-kit/package.json');
check('react-kit 根版本对齐候选', kitRoot.version === javaVersion, kitRoot.version);
for (const pkg of ['core', 'app-shell', 'mui-theme', 'admin-kit', 'test-support', 'design-tokens']) {
  const p = json(`foundation/react-kit/packages/${pkg}/package.json`);
  const expected = expectedNpm[p.name];
  check(`react-kit ${p.name} 版本 ${expected}`, p.version === expected, p.version || 'missing name');
  if (pkg !== 'design-tokens') {
    check(`${p.name} files 不含测试或宽泛 src/ 目录`, Array.isArray(p.files) && !p.files.includes('src/') && !p.files.some((f) => /test/i.test(f)), JSON.stringify(p.files));
  }
}

const lock = json('foundation/react-kit/package-lock.json');
check('react-kit 提交 package-lock.json 且 lockfileVersion>=3', lock.lockfileVersion >= 3, String(lock.lockfileVersion));
check('锁文件锁定 react 19.3.1', lock.packages?.['node_modules/react']?.version === '19.3.1', String(lock.packages?.['node_modules/react']?.version));
check('锁文件锁定 react-dom 19.3.1', lock.packages?.['node_modules/react-dom']?.version === '19.3.1', String(lock.packages?.['node_modules/react-dom']?.version));
check('锁文件记录公共依赖 resolved/integrity', Boolean(lock.packages?.['node_modules/react']?.resolved && lock.packages?.['node_modules/react']?.integrity), '');
for (const pkg of ['core', 'app-shell', 'mui-theme', 'admin-kit', 'test-support']) {
  check(`锁 workspace ${pkg} 版本一致`, lock.packages?.[`packages/${pkg}`]?.version === expectedNpm[`@xiaoshitou1997/${pkg}`], '');
}

check('react-admin 模板含 .npmrc 消费凭据模板', read('mv-project-bootstrap/templates/react-admin/.npmrc').includes('_authToken=${NODE_AUTH_TOKEN}'), '');
const templateJavaPom = read('mv-project-bootstrap/templates/java-service/pom.xml');
check('java-service 模板 mv-starter.version 对齐 manifest', templateJavaPom.includes(`<mv-starter.version>${javaVersion}</mv-starter.version>`), '');
check('java-service 模板禁用 snapshots 仓库', templateJavaPom.includes('<snapshots><enabled>false</enabled></snapshots>'), '');

const templateWeb = json('mv-project-bootstrap/templates/react-admin/package.json');
for (const [name, version] of Object.entries(npmAssets)) {
  const actual = templateWeb.dependencies?.[name] ?? templateWeb.devDependencies?.[name];
  check(`react-admin 模板依赖 ${name}@${version}`, actual === version, String(actual));
}

const sampleWeb = json('foundation/verification/asset-management/app-web/package.json');
for (const [name, version] of Object.entries(npmAssets)) {
  const actual = sampleWeb.dependencies?.[name] ?? sampleWeb.devDependencies?.[name];
  check(`示例 app-web 依赖 ${name}@${version}`, actual === version, String(actual));
  check(`示例 app-web 依赖 ${name} 非本地 file 引用`, typeof actual === 'string' && !actual.startsWith('file:'), String(actual));
}
check('示例 app-web 不含 skills-tmp 路径', !read('foundation/verification/asset-management/app-web/package.json').includes('skills-tmp'), '');

const samplePom = read('foundation/verification/asset-management/pom.xml');
check('示例根 POM mv-starter.version 对齐 manifest', samplePom.includes(`<mv-starter.version>${javaVersion}</mv-starter.version>`), '');
check('示例根 POM 禁用 snapshots 仓库', samplePom.includes('<snapshots><enabled>false</enabled></snapshots>'), '');

const baseline = json('foundation/verification/asset-management/baseline.lock.json');
check('示例 baseline.lock 资产对齐 manifest', JSON.stringify(baseline.assets) === JSON.stringify(manifest.assets), '');
check('示例 baseline.lock 模板修订对齐 manifest', baseline.template?.revision === manifest.revision, String(baseline.template?.revision));
const sampleManifest = json('foundation/verification/asset-management/.mv-template.json');
check('示例 .mv-template.json revision 对齐 manifest', sampleManifest.revision === manifest.revision, String(sampleManifest.revision));

const dockerBaseline = read('mv-project-bootstrap/templates/java-service/app-service/Dockerfile.delivery');
check('模板 Dockerfile.delivery 使用固定 app.jar', dockerBaseline.includes('COPY app.jar app.jar') && dockerBaseline.includes('"-jar", "app.jar"'), '');
check('示例 Dockerfile.delivery 与基线逐字一致', read('foundation/verification/asset-management/asset-management-service/Dockerfile.delivery') === dockerBaseline, '');
check('示例 compose healthcheck 数据名对齐资产库名', read('foundation/verification/asset-management/deploy/compose.delivery.yml').includes('pg_isready -U ${POSTGRES_USER} -d asset_management'), '');
check('示例 CI 数据源 URL 对齐资产库名', read('foundation/verification/asset-management/.github/workflows/ci.yml').includes('jdbc:postgresql://127.0.0.1:5432/asset_management'), '');
check('模板 CI 对缺失 backend-checks 有显式守卫', read('mv-project-bootstrap/templates/java-service/.github/workflows/ci.yml').includes('if [ -f app-service/scripts/backend-checks/run_checks.py ]'), '');
check('示例 CI 对缺失 backend-checks 有显式守卫', read('foundation/verification/asset-management/.github/workflows/ci.yml').includes('if [ -f asset-management-service/scripts/backend-checks/run_checks.py ]'), '');
check('示例测试夹具无硬编码管理员口令', !read('foundation/verification/asset-management/asset-management-service/src/test/java/com/example/assetmanagement/LocalPostgresSupport.java').includes('static final String ADMIN_PASSWORD = "'), '');
check('示例测试夹具不含占位符密钥语法', !read('foundation/verification/asset-management/asset-management-service/src/test/java/com/example/assetmanagement/LocalPostgresSupport.java').includes('placeholder'), '');

const result = { ok: violations.length === 0, checked: checks.length, violations, checks };
console.log(JSON.stringify(result, null, 2));
process.exitCode = result.ok ? 0 : 1;
