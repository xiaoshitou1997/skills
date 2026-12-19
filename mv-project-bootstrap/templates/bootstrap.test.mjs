import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const BOOTSTRAP = path.join(HERE, 'bootstrap.mjs');

function run(args) {
  return spawnSync(process.execPath, [BOOTSTRAP, ...args], { encoding: 'utf8' });
}

function tempDir(prefix) {
  return mkdtempSync(path.join(os.tmpdir(), prefix));
}

function cleanup(dir) {
  try {
    rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
  } catch (error) {
    // Windows 临时目录可能被系统/安全策略短暂占用；清理失败不掩盖已完成的断言结果
    console.warn('cleanup skipped: ' + dir + ' (' + error.code + ')');
  }
}

function baseArgs(target, extra = []) {
  return [
    '--template', 'admin-fullstack',
    '--name', 'asset-demo',
    '--app-name', 'asset-api',
    '--title', '资产 "A" <B> & $& $1',
    '--group', 'com.example',
    '--package', 'com.example.assetdemo',
    '--target', target,
    ...extra,
  ];
}

test('admin-fullstack 生成：改名映射、转义、Dockerfile 基线、版本一致', () => {
  const dir = tempDir('mv-bootstrap-gen-');
  try {
    const target = path.join(dir, 'asset-demo');
    const result = run(baseArgs(target));
    assert.equal(result.status, 0, result.stderr + result.stdout);
    const output = JSON.parse(result.stdout);
    assert.ok(output.written.length > 0);

    const dockerfile = readFileSync(path.join(target, 'asset-api-service', 'Dockerfile.delivery'), 'utf8');
    assert.equal(dockerfile, readFileSync(path.join(HERE, 'java-service/app-service/Dockerfile.delivery'), 'utf8'));
    assert.match(dockerfile, /COPY app\.jar app\.jar/);

    const compose = readFileSync(path.join(target, 'deploy/compose.delivery.yml'), 'utf8');
    assert.match(compose, /POSTGRES_DB: asset_demo/);
    assert.match(compose, /pg_isready -U \$\{POSTGRES_USER\} -d asset_demo/);
    assert.match(compose, /SPRING_DATASOURCE_URL: jdbc:postgresql:\/\/postgres:5432\/asset_demo/);
    assert.doesNotMatch(compose, /-d app"/);

    const ci = readFileSync(path.join(target, '.github/workflows/ci.yml'), 'utf8');
    assert.match(ci, /SPRING_DATASOURCE_URL: jdbc:postgresql:\/\/127\.0\.0\.1:5432\/asset_demo/);
    assert.match(ci, /asset-api-service\/scripts\/backend-checks\/run_checks\.py/);
    assert.match(ci, /not installed .*warning|::warning::/);

    const appTsx = readFileSync(path.join(target, 'app-web/src/App.tsx'), 'utf8');
    assert.ok(appTsx.includes('brand={"资产 \\"A\\" <B> & $& $1"}'), appTsx.split('\n').find((l) => l.includes('brand')));
    const html = readFileSync(path.join(target, 'app-web/index.html'), 'utf8');
    assert.ok(html.includes('<title>资产 &quot;A&quot; &lt;B&gt; &amp; $&amp; $1</title>'));

    const manifest = JSON.parse(readFileSync(path.join(HERE, 'admin-fullstack/manifest.json'), 'utf8'));
    const webPkg = JSON.parse(readFileSync(path.join(target, 'app-web/package.json'), 'utf8'));
    for (const [name, version] of Object.entries(manifest.assets.npm)) {
      assert.equal(webPkg.dependencies[name] ?? webPkg.devDependencies[name], version, name);
    }
    const webPkgText = readFileSync(path.join(target, 'app-web/package.json'), 'utf8');
    assert.doesNotMatch(webPkgText, /skills-tmp/);
    const baseline = JSON.parse(readFileSync(path.join(target, 'baseline.lock.json'), 'utf8'));
    assert.deepEqual(baseline.assets, manifest.assets);
    assert.equal(baseline.template.revision, manifest.revision);
    const rootPom = readFileSync(path.join(target, 'pom.xml'), 'utf8');
    assert.ok(rootPom.includes('<mv-starter.version>' + manifest.assets.java['io.github.xiaoshitou1997:mv-boot-starter'] + '</mv-starter.version>'));
    assert.ok(rootPom.includes('<snapshots><enabled>false</enabled></snapshots>'));
    assert.ok(rootPom.includes('<artifactId>asset-demo</artifactId>'));
    requireFile(path.join(target, 'asset-api-service/pom.xml'));
  } finally {
    cleanup(dir);
  }
});

function requireFile(p) {
  assert.ok(existsSync(p), 'expected file exists: ' + p);
}

test('模板生成幂等、覆盖保护、dry-run 冲突与业务文件不受影响', () => {
  const dir = tempDir('mv-bootstrap-idem-');
  try {
    const target = path.join(dir, 'asset-demo');
    assert.equal(run(baseArgs(target)).status, 0);
    const manifestBefore = readFileSync(path.join(target, '.mv-template.json'), 'utf8');

    const second = run(baseArgs(target));
    assert.equal(second.status, 0, second.stderr);
    const secondOut = JSON.parse(second.stdout);
    assert.deepEqual(secondOut.written, []);
    assert.ok(secondOut.skipped.length > 0);
    assert.equal(readFileSync(path.join(target, '.mv-template.json'), 'utf8'), manifestBefore);

    const businessFile = path.join(target, 'asset-api-service/src/main/java/com/example/assetdemo/Business.java');
    mkdirSync(path.dirname(businessFile), { recursive: true });
    writeFileSync(businessFile, '// business\n', 'utf8');

    const composePath = path.join(target, 'deploy/compose.delivery.yml');
    writeFileSync(composePath, readFileSync(composePath, 'utf8') + '# user edit\n', 'utf8');
    const modified = readFileSync(composePath, 'utf8');
    const conflict = run(baseArgs(target));
    assert.equal(conflict.status, 2, conflict.stderr);
    assert.match(conflict.stderr, /deploy\/compose\.delivery\.yml/);
    assert.equal(readFileSync(composePath, 'utf8'), modified, '冲突时不得覆盖');
    assert.equal(readFileSync(businessFile, 'utf8'), '// business\n');

    const dry = run(baseArgs(target, ['--dry-run']));
    assert.equal(dry.status, 2);
    const dryOut = JSON.parse(dry.stdout);
    assert.equal(dryOut.dryRun, true);
    assert.equal(dryOut.conflicts.length, 1);
    assert.equal(readFileSync(composePath, 'utf8'), modified);
  } finally {
    cleanup(dir);
  }
});

test('目标内符号链接目录被拒绝且不写出边界', (t) => {
  const dir = tempDir('mv-bootstrap-link-');
  try {
    const target = path.join(dir, 'asset-demo');
    const outside = path.join(dir, 'outside');
    mkdirSync(target, { recursive: true });
    mkdirSync(outside, { recursive: true });
    try {
      symlinkSync(outside, path.join(target, 'deploy'), 'junction');
    } catch (error) {
      t.skip('cannot create junction in this environment: ' + error.code);
      return;
    }
    const result = run(baseArgs(target));
    assert.equal(result.status, 2);
    assert.match(result.stderr, /符号链接|deploy\/compose/);
    assert.equal(existsSync(path.join(outside, 'compose.delivery.yml')), false);
  } finally {
    cleanup(dir);
  }
});

test('非法 name/title 被拒绝', () => {
  const dir = tempDir('mv-bootstrap-invalid-');
  try {
    for (const name of ['-bad', 'bad-', 'bad--name', 'A-Bad']) {
      const r = run(['--template', 'java-service', '--name', name, '--target', path.join(dir, name)]);
      assert.equal(r.status, 1, name);
      assert.match(r.stderr, /--name 不合法/);
    }
    const badTitle = run(baseArgs(path.join(dir, 'title'), ['--title', 'line1\nline2']));
    assert.equal(badTitle.status, 1);
    assert.match(badTitle.stderr, /--title 不合法/);
  } finally {
    cleanup(dir);
  }
});
