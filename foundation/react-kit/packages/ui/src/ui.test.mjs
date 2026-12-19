import { test } from 'node:test';
import assert from 'node:assert/strict';
import React from 'react';
import { renderMarkup } from '../../test-support/src/index.mjs';
import {
  Button, Field, Input, PageHeader, Card, DataTable, Pagination, Dialog, Alert,
  StatusBadge, LoadingState, EmptyState, ErrorState, ForbiddenState, FilterBar, Toolbar, Select, Textarea,
} from './index.mjs';

const h = React.createElement;

test('Button：loading 时禁用并带 aria-busy，variant 样式类可组合', () => {
  const html = renderMarkup(h(Button, { variant: 'secondary', size: 'sm', loading: true }, '保存'));
  assert.match(html, /mv-btn--secondary/);
  assert.match(html, /mv-btn--sm/);
  assert.match(html, /disabled=""/);
  assert.match(html, /aria-busy="true"/);
  assert.match(html, /保存/);
});

test('Field/Input：错误提示与 aria-invalid', () => {
  const html = renderMarkup(h(Field, { label: '资产名称', htmlFor: 'name', error: '名称为必填项', required: true }, h(Input, { id: 'name', invalid: true })));
  assert.match(html, /资产名称/);
  assert.match(html, /role="alert"/);
  assert.match(html, /aria-invalid="true"/);
});

test('PageHeader/Card/Toolbar/FilterBar/Select/Textarea：基础结构与输入控件可渲染', () => {
  const html = renderMarkup(h('div', null,
    h(PageHeader, { title: '资产列表', subtitle: '查询与维护', actions: h(Button, null, '新增') }),
    h(Card, { title: '筛选' }, h(FilterBar, { actions: h(Button, { type: 'submit' }, '查询') }, h(Select, { 'aria-label': '状态' }, h('option', { value: 'IDLE' }, '空闲')), h(Textarea, { 'aria-label': '备注' }))),
    h(Toolbar, null, h('span', null, '工具')),
  ));
  assert.match(html, /mv-page-header/);
  assert.match(html, /mv-card/);
  assert.match(html, /mv-filter-bar/);
  assert.match(html, /<textarea/);
});

test('DataTable：列定义、行渲染与空行可渲染', () => {
  const columns = [{ key: 'code', title: '编号' }, { key: 'name', title: '名称' }, { key: 'status', title: '状态', render: (row) => h(StatusBadge, { tone: 'success' }, row.status) }];
  const html = renderMarkup(h(DataTable, { columns, rows: [{ id: 1, code: 'A-001', name: '笔记本电脑', status: 'IDLE' }] }));
  assert.match(html, /编号/);
  assert.match(html, /A-001/);
  assert.match(html, /mv-badge--success/);
  const emptyHtml = renderMarkup(h(DataTable, { columns, rows: [] }));
  assert.match(emptyHtml, /<tbody><\/tbody>/);
});

test('Pagination：摘要与首页/末页按钮禁用态', () => {
  const html = renderMarkup(h(Pagination, { pageNumber: 1, pageSize: 10, total: 0, onChange: () => {} }));
  assert.match(html, /共 0 条，第 1 \/ 1 页/);
  assert.match(html, /上一页/);
  assert.match(html, /disabled=""/);
});

test('Dialog/Alert：打开时渲染 role=dialog，关闭时不渲染；Alert tone 生效', () => {
  assert.equal(renderMarkup(h(Dialog, { open: false, title: 'x' }, 'body')), '');
  const dialog = renderMarkup(h(Dialog, { open: true, title: '编辑资产', footer: h(Button, null, '保存') }, '内容'));
  assert.match(dialog, /role="dialog"/);
  assert.match(dialog, /aria-modal="true"/);
  const alert = renderMarkup(h(Alert, { tone: 'danger', title: '操作失败' }, '请重试'));
  assert.match(alert, /mv-alert--danger/);
  assert.match(alert, /role="alert"/);
});

test('状态反馈组件：loading/empty/error/forbidden 可区分', () => {
  assert.match(renderMarkup(h(LoadingState, { text: '正在加载资产' })), /正在加载资产/);
  assert.match(renderMarkup(h(EmptyState, { title: '暂无资产', description: '点击新增创建第一条资产' })), /暂无资产/);
  assert.match(renderMarkup(h(ErrorState, { title: '加载失败', description: '网络异常', onRetry: () => {} })), /重试/);
  assert.match(renderMarkup(h(ForbiddenState, null)), /无访问权限/);
});
