# 样本工程验收脚本

- `acceptance.mjs`：本地自动化验收入口（模板生成/幂等/冲突保护、候选版本一致性、示例前端构建与单测、示例后端嵌入式 PostgreSQL 集成测试）。示例前端依赖需先从本地候选制品或批准渠道安装到 `app-web/node_modules`；后端 0.2.0 资产需在本地 Maven 仓库或已授权制品渠道可用。

```bash
node foundation/verification/asset-management/scripts/acceptance.mjs --report <evidence.json>
```

- `e2e-assets.cjs`：浏览器 E2E（需先启动示例后端与前端 `npm run dev`，数据库为空/隔离）。管理员口令必须通过环境变量注入，脚本不读取源码凭据。

```bash
MV_E2E_ADMIN_PASSWORD=<口令> MV_LOCAL_ADMIN_PASSWORD=<同口令> \
PLAYWRIGHT_MODULE=<playwright-core 模块路径> CHROME_PATH=<chrome 路径> \
MV_E2E_EVIDENCE_DIR=<证据目录> node foundation/verification/asset-management/scripts/e2e-assets.cjs
```

不带 `MV_E2E_EVIDENCE_DIR` 时证据输出到系统临时目录下的 `mv-e2e-evidence`，不写入仓库。
