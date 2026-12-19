#!/usr/bin/env node
// 薄模板实例化器：只复制模板并做改名映射；不复制公共运行时源码；冲突即停止、不覆盖；重复执行幂等。
import { createHash } from 'node:crypto';
import { existsSync, lstatSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SKIP_DIRS = new Set(['node_modules', 'target', '.git', 'dist', '.idea', '.vscode', '__pycache__']);
const SKIP_FILES = new Set(['.DS_Store']);
const TEMPLATE_REVISION = '0.4.0';
const DNS_LABEL = /^(?=.{2,40}$)[a-z](?:[a-z0-9]|-(?=[a-z0-9]))*$/;

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    const token = argv[i];
    if (!token.startsWith('--')) throw new Error(`未知参数: ${token}`);
    const key = token.slice(2);
    if (key === 'dry-run') { args.dryRun = true; continue; }
    const value = argv[++i];
    if (value === undefined) throw new Error(`缺少参数值: --${key}`);
    args[key] = value;
  }
  return args;
}

function validateName(value, label, regex) {
  if (!value || !regex.test(value)) throw new Error(`${label} 不合法: ${value}`);
  return value;
}

function sha256(value) {
  return createHash('sha256').update(value).digest('hex');
}

function replaceLiteral(text, token, value) {
  return text.split(token).join(value);
}

function escapeHtml(value) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function lstatOrNull(target) {
  try {
    return lstatSync(target);
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ENOTDIR') return null;
    throw error;
  }
}

function assertSafeRelative(rel) {
  const normalized = rel.replaceAll('\\', '/');
  if (normalized.startsWith('/') || normalized.split('/').some((seg) => seg === '' || seg === '.' || seg === '..')) {
    throw new Error(`非法相对路径: ${rel}`);
  }
  return normalized;
}

function ensurePathBoundary(targetDir, rel) {
  const root = path.resolve(targetDir);
  const dest = path.resolve(root, rel);
  if (dest !== root && !dest.startsWith(root + path.sep)) {
    throw new Error(`路径越界: ${rel}`);
  }
  const rootStat = lstatOrNull(root);
  if (rootStat && rootStat.isSymbolicLink()) throw new Error(`目标目录不能是符号链接: ${root}`);
  if (rootStat && !rootStat.isDirectory()) throw new Error(`目标路径不是目录: ${root}`);
  let current = root;
  for (const segment of rel.split('/')) {
    current = path.join(current, segment);
    const st = lstatOrNull(current);
    if (!st) break;
    if (st.isSymbolicLink()) throw new Error(`拒绝跟随符号链接: ${rel}`);
    if (current !== dest && !st.isDirectory()) throw new Error(`父路径不是目录: ${rel}`);
  }
  return dest;
}

function walkFiles(root, base = root, out = []) {
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (SKIP_DIRS.has(entry.name)) continue;
      walkFiles(path.join(root, entry.name), base, out);
    } else if (entry.isFile()) {
      if (SKIP_FILES.has(entry.name)) continue;
      out.push(path.relative(base, path.join(root, entry.name)).replaceAll(path.sep, '/'));
    }
  }
  return out.sort();
}

function mapJavaPath(rel, options) {
  const serviceDir = `${options.appName}-service`;
  const pkgPath = options.packageName.replaceAll('.', '/');
  let out = rel;
  out = out.replace(/^app-service\/src\/main\/java\/app\//, `${serviceDir}/src/main/java/${pkgPath}/`);
  out = out.replace(/^app-service\/src\/test\/java\/app\//, `${serviceDir}/src/test/java/${pkgPath}/`);
  out = out.replace(/^app-service\//, `${serviceDir}/`);
  return out;
}

function transformJavaContent(rel, text, options) {
  if (rel === 'README.md') return null;
  const serviceDir = `${options.appName}-service`;
  const dbName = options.name.replaceAll('-', '_');
  let out = text;
  out = out.replaceAll('com.example', options.groupId);
  out = out.replaceAll('app-service', serviceDir);
  out = out.replaceAll('package app;', `package ${options.packageName};`);
  out = out.replaceAll('{"app", "io.github.xiaoshitou1997.starter"}', `{"${options.packageName}", "io.github.xiaoshitou1997.starter"}`);
  out = out.replaceAll('<artifactId>app</artifactId>', `<artifactId>${options.name}</artifactId>`);
  out = out.replaceAll('<name>app</name>', `<name>${options.name}</name>`);
  out = replaceLiteral(out, 'app-net', `${options.name}-net`);
  out = replaceLiteral(out, 'postgres-data', `${options.name}-postgres-data`);
  out = replaceLiteral(out, 'jdbc:postgresql://localhost:5432/app', `jdbc:postgresql://localhost:5432/${dbName}`);
  out = replaceLiteral(out, 'jdbc:postgresql://postgres:5432/app', `jdbc:postgresql://postgres:5432/${dbName}`);
  out = replaceLiteral(out, 'jdbc:postgresql://127.0.0.1:5432/app', `jdbc:postgresql://127.0.0.1:5432/${dbName}`);
  out = replaceLiteral(out, 'POSTGRES_DB: app', `POSTGRES_DB: ${dbName}`);
  out = replaceLiteral(out, 'pg_isready -U ${POSTGRES_USER} -d app', 'pg_isready -U ${POSTGRES_USER} -d ' + dbName);
  out = replaceLiteral(out, 'pg_isready -U app -d app', `pg_isready -U app -d ${dbName}`);
  // Dockerfile.delivery 构建契约要求产物体固定 app.jar，不随项目改名。
  out = out.replace(/^  app:$/gm, `  ${options.name}:`);
  return out;
}

function transformReactContent(rel, text, options) {
  if (rel === 'README.md') return null;
  let out = text;
  out = replaceLiteral(out, '__PROJECT_NAME__', options.name);
  out = replaceLiteral(out, '__PROJECT_TITLE_JSON__', JSON.stringify(options.title));
  out = replaceLiteral(out, '__PROJECT_TITLE__', escapeHtml(options.title));
  return out;
}

function collectJavaTemplate(sourceRoot, options) {
  const source = path.join(sourceRoot, 'java-service');
  const files = new Map();
  for (const rel of walkFiles(source)) {
    const raw = readFileSync(path.join(source, rel), 'utf8');
    const targetRel = mapJavaPath(rel, options);
    const transformed = transformJavaContent(rel, raw, options);
    if (transformed === null) continue;
    files.set(targetRel, transformed);
  }
  return files;
}

function collectReactTemplate(sourceRoot, options, prefix = '') {
  const source = path.join(sourceRoot, 'react-admin');
  const files = new Map();
  for (const rel of walkFiles(source)) {
    const raw = readFileSync(path.join(source, rel), 'utf8');
    const transformed = transformReactContent(rel, raw, options);
    if (transformed === null) continue;
    files.set(prefix ? `${prefix}/${rel}` : rel, transformed);
  }
  return files;
}

function buildFullstackExtras(options, manifest) {
  const files = new Map();
  const lock = {
    schemaVersion: 1,
    template: { id: manifest.templateId, revision: manifest.revision },
    project: { name: options.name, groupId: options.groupId, package: options.packageName },
    toolchain: manifest.toolchain,
    assets: manifest.assets,
  };
  files.set('baseline.lock.json', JSON.stringify(lock, null, 2) + '\n');
  files.set('README.md', [
    `# ${options.title}`,
    '',
    `Java + React Admin 最小工程，由 \`templates/admin-fullstack@${manifest.revision}\` 生成。`,
    '',
    '## 结构',
    '',
    `- 后端：\`pom.xml\`、\`${options.appName}-service/\`（依赖 \`io.github.xiaoshitou1997:mv-boot-starter\`）`,
    '- 前端：`app-web/`（依赖 MUI、MUI X Community、`@xiaoshitou1997/design-tokens`、`mui-theme`、`admin-kit`、`core`、`app-shell`、`test-support`）',
    '- 基线：`baseline.lock.json`；生成清单：`.mv-template.json`（勿手改）',
    '',
    '## 本地验证',
    '',
    '后端：配置 PostgreSQL 连接与管理员环境变量后执行 `mvn verify`（仅编译可执行 `mvn test-compile`）。',
    '前端：进入 `app-web/` 执行 `npm install && npm run build && npm test`。',
    '开发联调：后端监听 8080，前端 `npm run dev` 通过 Vite 代理 `/api` 到后端。',
    '',
    '## 边界',
    '',
    '业务菜单、业务实体、业务页面与业务迁移写在生成项目内；公共运行时只通过版本化依赖获得，不复制源码。',
    '',
  ].join('\n'));
  return files;
}

function finalizePlan(desired, targetDir) {
  const manifestPath = path.join(targetDir, '.mv-template.json');
  let prior = null;
  const manifestStat = lstatOrNull(manifestPath);
  if (manifestStat && manifestStat.isSymbolicLink()) throw new Error('拒绝跟随符号链接: .mv-template.json');
  if (manifestStat && !manifestStat.isFile()) throw new Error('生成清单路径不是普通文件: .mv-template.json');
  if (manifestStat) {
    prior = JSON.parse(readFileSync(manifestPath, 'utf8'));
  }
  const plan = { write: [], skip: [], conflicts: [] };
  for (const [rel, content] of [...desired.entries()].sort(([a], [b]) => a.localeCompare(b))) {
    let dest;
    try {
      const safeRel = assertSafeRelative(rel);
      dest = ensurePathBoundary(targetDir, safeRel);
    } catch (error) {
      plan.conflicts.push({ rel, reason: error.message });
      continue;
    }
    const desiredHash = sha256(content);
    const destStat = lstatOrNull(dest);
    if (!destStat) { plan.write.push({ rel, content }); continue; }
    if (!destStat.isFile()) {
      plan.conflicts.push({ rel, reason: 'target path exists and is not a regular file' });
      continue;
    }
    const existing = readFileSync(dest);
    if (sha256(existing) === desiredHash) { plan.skip.push({ rel }); continue; }
    const priorHash = prior?.files?.[rel];
    if (typeof priorHash === 'string' && sha256(existing) === priorHash) {
      plan.write.push({ rel, content });
    } else {
      plan.conflicts.push({ rel, reason: 'target file exists and is not an unmodified generated file' });
    }
  }
  return { plan, prior, manifestPath };
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  const template = args.template || 'admin-fullstack';
  if (!['java-service', 'react-admin', 'admin-fullstack'].includes(template)) throw new Error(`未知模板: ${template}`);
  const name = validateName(args.name, '--name', DNS_LABEL);
  const appName = validateName(args['app-name'] || name, '--app-name', DNS_LABEL);
  const groupId = validateName(args.group || 'com.example', '--group', /^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+$/);
  const packageName = validateName(args.package || `${groupId}.${name.replaceAll('-', '')}`, '--package', /^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+$/);
  const rawTitle = args.title === undefined ? name : args.title;
  if (typeof rawTitle !== 'string' || rawTitle.trim().length === 0 || rawTitle.length > 80
    || /[\u0000-\u001f\u007f]/.test(rawTitle)) {
    throw new Error(`--title 不合法: ${rawTitle}`);
  }
  const title = rawTitle.trim();
  const targetArg = args.target;
  if (!targetArg || !targetArg.trim()) throw new Error('缺少 --target');
  const targetDir = path.resolve(targetArg);
  const options = { name, appName, groupId, packageName, title };

  const desired = new Map();
  let fullstackManifest = null;
  if (template === 'java-service') {
    for (const [rel, content] of collectJavaTemplate(HERE, options)) desired.set(rel, content);
  } else if (template === 'react-admin') {
    for (const [rel, content] of collectReactTemplate(HERE, options)) desired.set(rel, content);
  } else {
    fullstackManifest = JSON.parse(readFileSync(path.join(HERE, 'admin-fullstack', 'manifest.json'), 'utf8'));
    for (const [rel, content] of collectJavaTemplate(HERE, options)) desired.set(rel, content);
    for (const [rel, content] of collectReactTemplate(HERE, options, 'app-web')) desired.set(rel, content);
    for (const [rel, content] of buildFullstackExtras(options, fullstackManifest)) desired.set(rel, content);
  }

  const { plan, prior, manifestPath } = finalizePlan(desired, targetDir);
  if (prior && prior.template !== template) {
    plan.conflicts.push({ rel: '.mv-template.json', reason: `target generated by different template: ${prior.template}` });
  }
  if (args.dryRun) {
    console.log(JSON.stringify({ template, target: targetDir, dryRun: true, write: plan.write.map((x) => x.rel), skip: plan.skip.map((x) => x.rel), conflicts: plan.conflicts }, null, 2));
    return plan.conflicts.length ? 2 : 0;
  }
  if (plan.conflicts.length) {
    console.error(JSON.stringify({ template, target: targetDir, conflicts: plan.conflicts, aborted: true }, null, 2));
    return 2;
  }

  mkdirSync(targetDir, { recursive: true });
  const files = {};
  for (const [rel, content] of desired.entries()) files[rel] = sha256(content);
  for (const item of plan.write) {
    const dest = ensurePathBoundary(targetDir, assertSafeRelative(item.rel));
    mkdirSync(path.dirname(dest), { recursive: true });
    ensurePathBoundary(targetDir, item.rel);
    writeFileSync(dest, item.content, 'utf8');
  }
  const manifest = {
    schemaVersion: 1,
    template,
    revision: template === 'admin-fullstack' ? fullstackManifest.revision : TEMPLATE_REVISION,
    project: options,
    files,
  };
  ensurePathBoundary(targetDir, assertSafeRelative('.mv-template.json'));
  writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n', 'utf8');
  console.log(JSON.stringify({ template, target: targetDir, written: plan.write.map((x) => x.rel), skipped: plan.skip.map((x) => x.rel), fileCount: Object.keys(files).length }, null, 2));
  return 0;
}

try {
  process.exitCode = main();
} catch (error) {
  console.error(`bootstrap 失败: ${error.message}`);
  process.exitCode = 1;
}
