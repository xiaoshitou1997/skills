---
name: mv-interaction-design
description: 设计或评审界面交互行为时使用：信息架构与导航行为（入口层次、深链接、列表与详情保状态、返回与退出提醒）、动作范式（CRUD、批量、确认撤销、导入导出的默认交互模式）、组件行为（键盘焦点、加载防重、校验反馈、禁用原因）、系统反馈（加载、失败、空态、无权限、过期冲突）、微文案与可访问性判据、多分辨率适配基线。用户说定交互规则、评审交互、定表单行为、无障碍验收即触发。视觉语言与组件视觉契约归 mv-design-system；React 代码实现归 mv-frontend-engineering；业务状态与验收标准归 mv-requirements-engineering。
---


# 交互设计

一致的交互语言能力域：让用户在不同业务系统中以相同方式理解、操作和恢复任务——同类操作同行为、同类页面同结构；合法差异受 Profile 约束。references 是判据真源，交付前按涉及主题读对应节作答，不以正文摘要替代全文。

## 边界

- 视觉语言、令牌、组件视觉契约与页面视觉骨架归 mv-design-system；本 skill 只管行为语义，视觉映射引用其令牌与组件契约。
- React/组件代码实现归 mv-frontend-engineering；本 skill 定交互判据，不写实现。
- 业务对象状态、角色与允许动作归 mv-requirements-engineering；本 skill 定业务状态如何映射到可用操作、提示与错误恢复，不发明对象生命周期。
- 交互测试用例编写与执行归 mv-testing-engineering；键盘/读屏验收清单由本 skill 定义，测试执行归其测试域。

规则冲突优先级：用户明确需求 → 本规范 → 工具默认行为。

## 参考

按需读取，不全文加载——参考文件是判据真源，交付前按涉及主题读对应节作答，不以正文摘要替代：

- [references/ux-interaction-guide.md](references/ux-interaction-guide.md) — 交互与体验基线：布局层级、即时反馈、表单容错、用词一致性、异常页面、多分辨率适配、可访问性与性能底线。
