import test from 'node:test';
import assert from 'node:assert/strict';
import React from 'react';
import { ThemeProvider } from '@mui/material/styles';
import { renderMarkup } from '../../test-support/src/index.mjs';
import { createMvTheme } from '../../mui-theme/src/index.mjs';
import {
  ADMIN_KIT_VERSION,
  ActionButton,
  ConfirmDialog,
  DateField,
  DetailSection,
  EmptyState,
  ErrorState,
  FileUploader,
  FormDialog,
  LoadingState,
  PageContainer,
  PageHeader,
  PermissionButton,
  ProTable,
  SearchForm,
  StatCard,
  StatusBadge,
  TableSkeleton,
  ToastProvider,
  TreePanel,
  resolveToastDuration,
  toDataGridColumns,
  useToast,
} from './index.mjs';

const h = React.createElement;
const withTheme = (element, mode = 'light') => renderMarkup(
  h(ThemeProvider, { theme: createMvTheme(mode) }, element),
);

test('版本与轻提示时长契约', () => {
  assert.equal(ADMIN_KIT_VERSION, '0.1.0');
  assert.equal(resolveToastDuration('success'), 3000);
  assert.equal(resolveToastDuration('info'), 3000);
  assert.equal(resolveToastDuration('warning'), 4000);
  assert.equal(resolveToastDuration('error'), 6000);
  assert.equal(resolveToastDuration('unknown'), 3000);
});

test('ActionButton 与 PermissionButton 权限隐藏/禁用', () => {
  const loading = withTheme(h(ActionButton, { loading: true }, '保存'));
  assert.match(loading, /保存/);
  assert.match(loading, /disabled/);
  assert.match(loading, /aria-hidden|role="progressbar"/);
  assert.equal(withTheme(h(PermissionButton, { permissions: ['asset:read'], permission: 'asset:write' }, '删除')), '');
  const hiddenFallback = withTheme(h(PermissionButton, {
    permissions: ['asset:read'],
    permission: 'asset:write',
    fallback: h('span', null, '无权限'),
  }, '删除'));
  assert.match(hiddenFallback, /无权限/);
  const disabled = withTheme(h(PermissionButton, {
    permissions: ['asset:read'],
    permission: 'asset:write',
    deniedMode: 'disable',
  }, '删除'));
  assert.match(disabled, /删除/);
  assert.match(disabled, /disabled/);
  const wildcard = withTheme(h(PermissionButton, { permissions: ['*'], permission: 'asset:write' }, '删除'));
  assert.match(wildcard, /删除/);
  assert.ok(!/<button[^>]*\bdisabled\b/.test(wildcard));
});

test('PageContainer、PageHeader 与 SearchForm 结构与双语', () => {
  const page = withTheme(h(PageContainer, null, h(PageHeader, {
    title: '资产列表',
    subtitle: '管理全部资产',
    breadcrumbs: [{ label: '资产管理', href: '#/admin/assets' }, { label: '资产列表' }],
    actions: h(ActionButton, null, '新建资产'),
  })));
  assert.match(page, /<main/);
  assert.match(page, /资产列表/);
  assert.match(page, /管理全部资产/);
  assert.match(page, /href="#\/admin\/assets"/);
  assert.match(page, /新建资产/);

  const search = withTheme(h(SearchForm, {
    onSubmit: () => {},
    onReset: () => {},
    locale: 'en-US',
  }, h('label', null, 'keyword')));
  assert.match(search, /<form/);
  assert.match(search, /Search/);
  assert.match(search, /Reset/);
});

test('StatusBadge、EmptyState、ErrorState、LoadingState 与骨架屏', () => {
  assert.match(withTheme(h(StatusBadge, { tone: 'danger' }, '已停用')), /已停用/);
  assert.match(withTheme(h(EmptyState, { description: '请调整筛选条件' })), /暂无数据/);
  assert.match(withTheme(h(EmptyState, { locale: 'en-US', description: 'None' })), /No data/);
  const error = withTheme(h(ErrorState, { description: '网络异常', onRetry: () => {}, locale: 'en-US' }));
  assert.match(error, /网络异常/);
  assert.match(error, /Retry/);
  const loading = withTheme(h(LoadingState, { locale: 'en-US' }));
  assert.match(loading, /Loading…/);
  assert.match(loading, /role="status"/);
  const skeleton = withTheme(h(TableSkeleton, { rows: 3, columns: 4 }));
  assert.match(skeleton, /aria-hidden="true"/);
  assert.equal((skeleton.match(/class="MuiSkeleton-root/g) || []).length, 12);
});

test('ToastProvider 提供上下文并渲染子节点', () => {
  function Probe() {
    const toast = useToast();
    return h('span', null, typeof toast.success === 'function' ? 'toast-ready' : 'broken');
  }
  const html = withTheme(h(ToastProvider, { locale: 'en-US' }, h(Probe)));
  assert.match(html, /toast-ready/);
  assert.throws(() => withTheme(h(Probe)), /ToastProvider/);
});

test('ProTable 列映射与表格容器契约（DataGrid 在 SSR 下由 MUI X 主动跳过）', () => {
  const columns = [
    { field: 'code', title: '资产编号', width: 140 },
    { field: 'name', title: '名称', flex: 1, render: (row) => h('strong', null, row.name) },
  ];
  const mapped = toDataGridColumns(columns);
  assert.equal(mapped[0].field, 'code');
  assert.equal(mapped[0].headerName, '资产编号');
  assert.equal(mapped[0].sortable, true);
  assert.equal(mapped[1].flex, 1);
  const cell = mapped[1].renderCell({ row: { id: 1, name: 'ThinkPad X1' }, value: 'ThinkPad X1' });
  assert.equal(cell.props.children, 'ThinkPad X1');
  const alias = toDataGridColumns([{ key: 'status', title: '状态' }]);
  assert.equal(alias[0].field, 'status');

  const html = withTheme(h(ProTable, {
    rows: [{ id: 1, code: 'AST-001', name: 'ThinkPad X1' }],
    columns,
    toolbar: h('span', null, 'toolbar'),
    pagination: { page: 0, pageSize: 10, rowCount: 1 },
    locale: 'zh-CN',
  }));
  assert.match(html, /toolbar/);
  assert.match(html, /MuiBox-root/);
});

test('DateField、TreePanel 与详情/指标/上传组件可渲染', () => {
  const dateHtml = withTheme(h(DateField, { label: '启用日期', value: null, onChange: () => {}, locale: 'zh-CN' }));
  assert.match(dateHtml, /启用日期/);
  const treeHtml = withTheme(h(TreePanel, {
    title: '资产目录',
    nodes: [{ id: 'assets', label: '资产管理', children: [{ id: 'list', label: '资产列表' }] }],
    defaultExpandedItems: ['assets'],
  }));
  assert.match(treeHtml, /资产目录/);
  assert.match(treeHtml, /资产管理/);
  assert.match(treeHtml, /资产列表/);
  const detail = withTheme(h(DetailSection, {
    title: '基本信息',
    items: [{ label: '编号', value: 'AST-001' }, { label: '备注' }],
  }));
  assert.match(detail, /基本信息/);
  assert.match(detail, /AST-001/);
  assert.match(detail, /—/);
  const stat = withTheme(h(StatCard, { title: '资产总数', value: 128, delta: '+12', trend: 'up' }));
  assert.match(stat, /资产总数/);
  assert.match(stat, /128/);
  const upload = withTheme(h(FileUploader, { accept: '.csv', multiple: true, locale: 'zh-CN' }));
  assert.match(upload, /选择文件/);
  assert.match(upload, /type="file"/);
  assert.match(upload, /accept="\.csv"/);
});

test('FormDialog 与 ConfirmDialog 关闭态安全渲染', () => {
  const form = withTheme(h(FormDialog, { open: false, title: '编辑资产' }, h('div', null, 'field')));
  const confirm = withTheme(h(ConfirmDialog, { open: false, title: '确认删除' }));
  assert.equal(typeof form, 'string');
  assert.equal(typeof confirm, 'string');
});
