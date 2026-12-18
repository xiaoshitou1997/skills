# 前端交付说明模板

适用范围：前端与跨端编写、修改、重构或审查任务交付说明的填写格式；条目判据真源为 [frontend-guide.md](frontend-guide.md) 与对应栈指南（[vite-spa-guide.md](vite-spa-guide.md)、[taro-guide.md](taro-guide.md)、[uni-app-guide.md](uni-app-guide.md)），本文只给可直接填写的结构。优先级：用户任务约定 → 本模板 → 默认。占位符按任务实际替换；不适用项写「不适用」并写明依据。边界：本模板不新增判据，视觉与设计体系判据真源在 mv-design-system，测试写法归 mv-testing-engineering。

## 1. 变更范围与基线
- 目标栈与脚手架（企业 Admin 模板 / 过渡基线 / Vite SPA / Taro / uni-app）：
- 页面、组件、hooks、服务层、类型与文案资源清单：
- 公共前端资产与精确版本（引用 mv-engineering-governance references/enterprise-assets.md，标注候选/正式状态）：
- 设计体系交底（适用时）：令牌键清单 / 组件契约名 / 偏离项与原因：

## 2. 联调与契约
- 联调信息固定入口路径与环境：
- 接口契约来源与类型同步方式：
- 幂等键生命周期实现位置（调用方生成与持有；传输层只转发显式 idempotencyKey；登录不发送）：
- CSRF 与会话凭据载体：

## 3. 验证证据
| 检查 | 命令 | 显式退出码 | 结果标记行或摘要 | 范围 |
| --- | --- | --- | --- | --- |
| 前端机检 check_frontend.py | | | | |
| 设计消费检查 check_design_usage.py（适用时） | | | | |
| lint | | | | |
| typecheck | | | | |
| 单元或组件测试 | | | | |
| 构建 | | | | |
| 联调验证（如适用） | | | | |

## 4. 风险与待验证
- 发现或无法排除的风险点、影响与对应优化方案：
- 已完成验证项与待验证项分列：

## 5. 未执行与阻断
- 未执行检查与原因：
- BLOCKED 项、影响范围与解除条件：
- 偏离规范项与原因：

## 6. 结论
- 完成 / 失败已修复 / BLOCKED（警告与跳过不计为通过）

边界：本模板只记录前端交付说明结构；质量判据见 SKILL.md「质量验收与阻断」与条款真源。
