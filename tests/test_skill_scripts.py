# -*- coding: utf-8 -*-
"""新增专业 Skill 确定性脚本夹具：文档机检、需求规格机检、架构产物机检。"""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC_CHECK = os.path.join(ROOT, 'mv-technical-documentation', 'scripts', 'check_document.py')
REQ_CHECK = os.path.join(ROOT, 'mv-requirements-engineering', 'scripts', 'check_requirements_spec.py')
ARCH_CHECK = os.path.join(ROOT, 'mv-architecture-design', 'scripts', 'check_design_artifacts.py')


def write(root, rel, content):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(content)
    return path


def run(script, *args):
    return subprocess.run([sys.executable, script, *args], capture_output=True, text=True, encoding='utf-8')


MOP_GOOD = '''# 订单服务 1.1.0 升级 MOP

## 1. 变更概述

将订单服务从 1.0.0 升级到 1.1.0，窗口 2026-12-20 02:00-03:00 UTC。

## 2. 前置条件

备份数据库并核对备份可恢复性；确认当前版本与部署包 SHA-256。

## 3. 检查点

部署包替换后核对进程健康与数据库版本表。

## 4. 回滚触发条件

服务启动失败或关键接口错误率超过 5%。

## 5. 回滚步骤

恢复上一版本部署包与配置，再核对数据库迁移表。

## 6. 变更后验证

核对版本号、关键业务流程与监控指标。
'''

REQ_GOOD = '''# 需求规格：订单取消

## 范围与目标

业务问题：待处理订单无法取消。成功判据：用户可取消待处理订单。

## 角色与术语

| 角色/术语 | 定义 | 来源 | 确认状态 |
| --- | --- | --- | --- |
| 下单用户 | 订单所属客户 | 访谈 | CONFIRMED |

## 业务规则

| 规则编号 | 前置条件 | 判断 | 结果 | 来源/确认状态 |
| --- | --- | --- | --- | --- |
| RULE-001 | 已登录 | 归属正确且待处理 | 更新为已取消 | 访谈；CONFIRMED |

## 流程与状态机

| 当前状态 | 事件 | 触发角色 | 守卫条件 | 下一状态 | 副作用 | 失败结果 |
| --- | --- | --- | --- | --- | --- | --- |
| 待处理 | 取消订单 | 下单用户 | 归属校验通过 | 已取消 | 记录审计 | 状态冲突且不变 |

初始状态：待处理；终态：已取消，终态不可迁出。

## 需求条目

| 需求编号 | 需求陈述 | 优先级 | 来源/确认状态 | 关联规则/状态 |
| --- | --- | --- | --- | --- |
| REQ-001 | 仅有权限的用户可取消待处理订单 | 高 | 访谈；CONFIRMED | RULE-001 / 已取消 |

## 验收条件

| 验收编号 | 关联需求 | 前置条件 | 输入与动作 | 预期结果 | 证据/验收方式 | 边界/失败路径 |
| --- | --- | --- | --- | --- | --- | --- |
| AC-001 | REQ-001 | 订单待处理且属于用户 | 提交取消请求 | 状态变为已取消并返回成功 | 集成测试核对响应与数据库 | 非本人订单被拒绝；已取消返回冲突 |

## 未决项与假设

| 编号 | 类型 | 问题/假设 | 影响范围 | 待确认角色 | 解除条件 |
| --- | --- | --- | --- | --- | --- |
| OPEN-001 | OPEN | 取消后是否允许恢复 | REQ-001 / 状态机 | 产品负责人 | 产品确认并更新状态表 |

## 追溯映射

| 需求编号 | 规则/状态 | 验收编号 | 测试/人工证据（实现后补） |
| --- | --- | --- | --- |
| REQ-001 | RULE-001 / 待处理→已取消 | AC-001 | 实现后补集成测试编号 |
'''

HLD_GOOD = '''# HLD：订单系统

## 目标与约束

业务目标：支持订单创建与取消；规模与合规待确认项写 TBD。

## 模块与职责

| 模块 | 一句话职责 |
| --- | --- |
| order-service | 订单业务实现与数据所有者 |

## 依赖与边界

依赖方向：接入层到 Service 层到基础设施，无循环依赖。

## 集成与一致性

同步处理订单请求；一致性采用本地事务。

## 数据与安全

订单数据由 order-service 独占；租户模型默认关闭。

## 部署与演进

单进程部署；按 expand-contract 演进，关联 ADR-001。
'''

LLD_GOOD = '''# LLD：订单取消

## 1. 背景与范围

关联需求编号：REQ-001；关联 HLD 模块：order-service。

## 2. 模块与接口边界

| 模块 | 入口/出口 | 调用方 | 被调方 | 同步/异步 | 契约/版本指针 |
| --- | --- | --- | --- | --- | --- |
| order-service | 取消接口 | 用户端后端 | 数据库 | 同步 | api-order v1 |

## 3. 数据设计

订单表由 order-service 独占，状态字段含 CHECK 约束。

## 4. 流程与状态

主流程：校验归属与状态后条件更新；幂等键为请求 ID。

## 5. 权限与安全

入口权限点为 order:cancel；对象级校验订单归属。

## 6. 失败与观测

状态冲突返回业务错误；指标记录失败计数。

## 7. 测试与验收映射

| 需求/验收编号 | 设计流程或规则 | 单测/API/集成/E2E 场景 | 预期结果 | 待确认项 |
| --- | --- | --- | --- | --- |
| REQ-001 / AC-001 | 状态条件更新 | 集成测试并发取消 | 仅一次成功 | 无 |

## 8. 风险、回退与开放问题

回退方案为关闭新入口；就绪状态：就绪。
'''

ADR_GOOD = '''# ADR-001：订单模块边界

- 状态：已接受
- 日期：2026-12-18

## 背景

订单创建与支付共享事务边界，单进程部署满足当前规模。

## 决策

订单模块独占订单数据写入，支付通过接口协作。

## 备选方案

| 方案 | 优点 | 代价 | 放弃原因 |
| --- | --- | --- | --- |
| 拆分服务 | 独立伸缩 | 分布式事务成本 | 无独立运维能力 |

## 影响

影响订单与支付模块接口，无数据迁移与兼容性破坏。

## 回滚与失效条件

回退到共享事务实现；出现独立发布需求时重新评估。

## 开放问题

无。
'''


class SkillScriptTests(unittest.TestCase):
    def test_document_checker_positive_and_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = write(tmp, 'mop-good.md', MOP_GOOD)
            self.assertEqual(run(DOC_CHECK, good).returncode, 0)
            # 默认章节可省略；仅含代码块的章节不算空章节
            omitted = write(tmp, 'mop-omitted.md', '# 订单服务 1.1.0 升级 MOP\n\n## 变更概述\n\n范围为本服务升级。\n\n## 示例\n\n```sh\necho ok\n```\n')
            self.assertEqual(run(DOC_CHECK, omitted).returncode, 0)
            # 无类型前缀文件走通用机械检查，不因无法推断类型失败
            generic = write(tmp, 'notes.md', '# 说明\n\n正文。\n')
            generic_result = run(DOC_CHECK, generic)
            self.assertEqual(generic_result.returncode, 0, generic_result.stdout + generic_result.stderr)
            self.assertIn('[generic]', generic_result.stdout)
            bad = write(tmp, 'mop-bad.md', '# 订单服务升级 MOP\n\n## 1. 变更概述\n\n本次升级实现高性能目标，TODO 补充步骤。\n\n## 2. 前置条件\n\n## 2.1 空节\n\n[链接](no-such-file.md)\n')
            result = run(DOC_CHECK, bad)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('禁用表述', result.stdout)
            self.assertIn('本地链接目标不存在', result.stdout)
            self.assertIn('空章节', result.stdout)
            self.assertEqual(run(DOC_CHECK, os.path.join(tmp, 'missing.md')).returncode, 2)
            self.assertEqual(run(DOC_CHECK, good, '--type', 'unknown').returncode, 2)

    def test_requirements_checker_positive_and_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = write(tmp, 'requirements-good.md', REQ_GOOD)
            result = run(REQ_CHECK, good)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            bad_text = REQ_GOOD.replace('| REQ-001 | 仅有权限的用户可取消待处理订单 | 高 | 访谈；CONFIRMED | RULE-001 / 已取消 |',
                                        '| REQ-001 | 仅有权限的用户可取消待处理订单 | 高 | 访谈；CONFIRMED | RULE-001 / 已取消 |\n| REQ-001 | 重复编号需求 | 中 | 访谈；CONFIRMED | RULE-001 |')
            bad_text = bad_text.replace('| AC-001 | REQ-001 | 订单待处理且属于用户 | 提交取消请求 | 状态变为已取消并返回成功 | 集成测试核对响应与数据库 | 非本人订单被拒绝；已取消返回冲突 |',
                                        '| AC-001 | REQ-001 | 订单待处理且属于用户 | 提交取消请求 | 状态变为已取消并返回成功 |  | 非本人订单被拒绝；已取消返回冲突 |')
            bad = write(tmp, 'requirements-bad.md', bad_text)
            result = run(REQ_CHECK, bad)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('AC-001', result.stdout);
            self.assertIn('需求编号重复: REQ-001', result.stdout)
            # 近名章节不能顶替必需章节（关键词须全部命中）
            bad_section = write(tmp, 'requirements-bad-section.md', REQ_GOOD.replace('## 流程与状态机', '## 流程概览'))
            result = run(REQ_CHECK, bad_section)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('流程与状态机', result.stdout)

    def test_design_artifact_checker_positive_and_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text, kind in [('hld-good.md', HLD_GOOD, 'hld'), ('lld-good.md', LLD_GOOD, 'lld'), ('adr-good.md', ADR_GOOD, 'adr')]:
                path = write(tmp, name, text)
                result = run(ARCH_CHECK, path, '--type', kind)
                self.assertEqual(result.returncode, 0, name + result.stdout + result.stderr)
            bad = write(tmp, 'lld-bad.md', LLD_GOOD.replace('关联需求编号：REQ-001；关联 HLD 模块：order-service。', '待补。').replace('## 6. 失败与观测\n\n状态冲突返回业务错误；指标记录失败计数。\n', ''))
            result = run(ARCH_CHECK, bad, '--type', 'lld')
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('FAIL', result.stdout)
            # 章节关键词出现在正文不能顶替必需标题；第 1/7 节必须真实关联需求与验收映射
            bypass = write(tmp, 'lld-bypass.md', LLD_GOOD.replace('## 6. 失败与观测\n\n状态冲突返回业务错误；指标记录失败计数。\n', '\n状态冲突返回业务错误；需要失败与观测设计。\n'))
            bypass_result = run(ARCH_CHECK, bypass, '--type', 'lld')
            self.assertEqual(bypass_result.returncode, 1, bypass_result.stdout)
            self.assertIn('6. 失败与观测', bypass_result.stdout)
            trace_bad = write(tmp, 'lld-trace-bad.md', LLD_GOOD.replace('关联需求编号：REQ-001；关联 HLD 模块：order-service。', '关联需求编号：TBD；关联 HLD 模块：order-service。').replace('| REQ-001 / AC-001 | 状态条件更新 | 集成测试并发取消 | 仅一次成功 | 无 |\n', ''))
            trace_result = run(ARCH_CHECK, trace_bad, '--type', 'lld')
            self.assertEqual(trace_result.returncode, 1, trace_result.stdout)
            self.assertIn('TRACE', trace_result.stdout)
            self.assertEqual(run(ARCH_CHECK, os.path.join(tmp, 'missing.md')).returncode, 2)


if __name__ == '__main__':
    unittest.main()
