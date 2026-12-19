#!/usr/bin/env node
// 样本工程本地自动化验收入口：静态模板测试、候选一致性、示例前端构建测试、可选示例后端测试。
// 用法：node verification/asset-management/scripts/acceptance.mjs [--skip-backend] [--skip-frontend] [--report <file>]
import { spawnSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SAMPLE = path.resolve(HERE, '..');
const ROOT = path.resolve(SAMPLE, '..', '..');
const args = process.argv.slice(2);
const skipBackend = args.includes('--skip-backend');
const skipFrontend = args.includes('--skip-frontend');
const reportIndex = args.indexOf('--report');
const reportPath = reportIndex >= 0 ? args[reportIndex + 1] : null;

const results = [];

function run(name, command, commandArgs, options = {}) {
  const started = Date.now();
  const result = spawnSync(command, commandArgs, {
    cwd: options.cwd || ROOT,
    encoding: 'utf8',
    shell: options.shell || false,
    env: { ...process.env, ...(options.env || {}) },
  });
  const entry = {
    name,
    command: [command, ...commandArgs].join(' '),
    cwd: options.cwd || ROOT,
    exitCode: result.status,
    ok: result.status === 0,
    durationMs: Date.now() - started,
    outputTail: ((result.stdout || '') + (result.stderr || '')).trim().split(/\r?\n/).slice(-12).join('\n'),
  };
  results.push(entry);
  console.log(`${entry.ok ? 'PASS' : 'FAIL'} ${name} (exit ${entry.exitCode}, ${entry.durationMs}ms)`);
  return entry;
}

run('templates bootstrap generation/idempotence/conflict tests', process.execPath, ['--test', path.join(ROOT, '..', 'mv-project-bootstrap', 'templates', 'bootstrap.test.mjs')]);
run('candidate version/asset consistency', process.execPath, [path.join(ROOT, '..', '..', 'tests', 'verify_candidate_consistency.mjs')]);
if (!skipFrontend) {
  run('sample frontend build', 'npm', ['run', 'build'], { cwd: path.join(SAMPLE, 'app-web'), shell: process.platform === 'win32' });
  run('sample frontend unit tests', 'npm', ['test'], { cwd: path.join(SAMPLE, 'app-web'), shell: process.platform === 'win32' });
}
if (!skipBackend) {
  run('sample backend tests (embedded PostgreSQL)', 'mvn', ['-o', '-B', 'clean', 'test'], { cwd: SAMPLE, shell: process.platform === 'win32' });
}

const summary = { ok: results.every((r) => r.ok), results };
if (reportPath) writeFileSync(reportPath, JSON.stringify(summary, null, 2) + '\n', 'utf8');
console.log(JSON.stringify({ ok: summary.ok, total: results.length, failed: results.filter((r) => !r.ok).map((r) => r.name) }, null, 2));
process.exitCode = summary.ok ? 0 : 1;
