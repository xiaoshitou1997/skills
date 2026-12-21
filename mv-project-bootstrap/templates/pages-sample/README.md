# pages-sample（管理端 CRUD 页样板）

`CrudAdmin.tsx` 是参数化的管理端 CRUD 页：列表、分页、新建/编辑弹窗、删除确认、幂等键，全部收在组件内；基于 admin-kit 复合组件（PageContainer/PageHeader/PageSection）与 app-shell 请求层。

## 用法

业务页 = 一个配置对象：

```tsx
<CrudAdmin
  locale={locale}
  title={t.samples}
  resource="samples"
  fields={[{ key: 'name', label: t.name, required: true, maxLength: 120 }]}
  page={(pageNumber, locale) => appApi.samples(pageNumber, locale)}
  save={(id, input, locale, key) => appApi.saveSample(id, input, locale, key)}
  remove={(id, locale) => appApi.remove(`samples/${id}`, locale)}
  messages={t}
/>
```

| 需求 | 改哪里 |
| --- | --- |
| 业务字段 | `fields` 数组（required/maxLength/multiline/type） |
| 列表展示 | `renderPrimary` / `renderSecondary` |
| 接口 | `page` / `save` / `remove` 三个函数（幂等键由组件经 `intentKey` 处理） |
| 双语文案 | 项目 messages 文件补键位 |

菜单挂载与路由：AppShell `navigation` 增加子项 + 路由分支渲染本组件（形态见项目 App.tsx 既有分支）。
