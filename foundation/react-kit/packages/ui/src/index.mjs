// Admin 基础 UI 组件；不依赖外部商业 UI 产品，样式只消费 design-tokens 语义变量。
import React from 'react';

const h = React.createElement;
const cx = (...parts) => parts.filter(Boolean).join(' ');
const buttonTypes = new Set(['button', 'submit', 'reset']);

export function Button({ variant = 'primary', size = 'md', loading = false, disabled = false, type = 'button', className, children, ...rest }) {
  return h(
    'button',
    {
      type: buttonTypes.has(type) ? type : 'button',
      className: cx('mv-btn', `mv-btn--${variant}`, `mv-btn--${size}`, className),
      disabled: disabled || loading,
      'aria-busy': loading || undefined,
      ...rest,
    },
    loading ? h('span', { className: 'mv-spinner mv-spinner--sm', 'aria-hidden': 'true' }) : null,
    children,
  );
}

export function Field({ label, htmlFor, error, hint, required = false, children, className }) {
  return h(
    'div',
    { className: cx('mv-field', error && 'mv-field--invalid', className) },
    label
      ? h('label', { className: 'mv-field__label', htmlFor }, label, required ? h('span', { className: 'mv-field__required', 'aria-hidden': 'true' }, ' *') : null)
      : null,
    children,
    hint ? h('div', { className: 'mv-field__hint' }, hint) : null,
    error ? h('div', { className: 'mv-field__error', role: 'alert' }, error) : null,
  );
}

export function Input({ invalid = false, className, ...rest }) {
  return h('input', { className: cx('mv-input', invalid && 'is-invalid', className), 'aria-invalid': invalid || undefined, ...rest });
}

export function Textarea({ invalid = false, className, rows = 3, ...rest }) {
  return h('textarea', { rows, className: cx('mv-input mv-textarea', invalid && 'is-invalid', className), 'aria-invalid': invalid || undefined, ...rest });
}

export function Select({ invalid = false, className, children, ...rest }) {
  return h('select', { className: cx('mv-input mv-select', invalid && 'is-invalid', className), 'aria-invalid': invalid || undefined, ...rest }, children);
}

export function PageHeader({ title, subtitle, actions, className }) {
  return h(
    'header',
    { className: cx('mv-page-header', className) },
    h('div', { className: 'mv-page-header__text' },
      h('h1', { className: 'mv-page-header__title' }, title),
      subtitle ? h('p', { className: 'mv-page-header__subtitle' }, subtitle) : null,
    ),
    actions ? h('div', { className: 'mv-page-header__actions' }, actions) : null,
  );
}

export function Card({ title, extra, children, className }) {
  return h(
    'section',
    { className: cx('mv-card', className) },
    title || extra
      ? h('div', { className: 'mv-card__header' }, title ? h('h2', { className: 'mv-card__title' }, title) : null, extra ? h('div', { className: 'mv-card__extra' }, extra) : null)
      : null,
    h('div', { className: 'mv-card__body' }, children),
  );
}

export function Toolbar({ children, className }) {
  return h('div', { className: cx('mv-toolbar', className) }, children);
}

export function FilterBar({ children, actions, className }) {
  return h('form', { className: cx('mv-filter-bar', className), onSubmit: (event) => event.preventDefault() },
    h('div', { className: 'mv-filter-bar__fields' }, children),
    actions ? h('div', { className: 'mv-filter-bar__actions' }, actions) : null,
  );
}

export function DataTable({ columns, rows, rowKey = 'id', caption, className, onRowClick }) {
  return h(
    'div',
    { className: cx('mv-table-wrap', className) },
    h(
      'table',
      { className: 'mv-table' },
      caption ? h('caption', { className: 'mv-table__caption' }, caption) : null,
      h('thead', null,
        h('tr', null, columns.map((col) => h('th', { key: col.key, scope: 'col', style: col.width ? { width: col.width } : undefined }, col.title))),
      ),
      h('tbody', null,
        rows.map((row, index) => {
          const key = typeof rowKey === 'function' ? rowKey(row) : row[rowKey] ?? index;
          return h('tr', {
            key,
            className: onRowClick ? 'mv-table__row mv-table__row--clickable' : 'mv-table__row',
            onClick: onRowClick ? () => onRowClick(row) : undefined,
            tabIndex: onRowClick ? 0 : undefined,
            onKeyDown: onRowClick
              ? (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); onRowClick(row); } }
              : undefined,
          }, columns.map((col) => h('td', { key: col.key, 'data-label': col.title }, col.render ? col.render(row) : row[col.key])));
        }),
      ),
    ),
  );
}

export function Pagination({ pageNumber, pageSize, total, onChange, className }) {
  const totalPages = Math.max(1, Math.ceil((total || 0) / Math.max(1, pageSize || 1)));
  const go = (next) => { if (next >= 1 && next <= totalPages && next !== pageNumber && onChange) onChange({ pageNumber: next, pageSize }); };
  return h(
    'nav',
    { className: cx('mv-pagination', className), 'aria-label': '分页导航' },
    h('span', { className: 'mv-pagination__summary' }, `共 ${total || 0} 条，第 ${pageNumber} / ${totalPages} 页`),
    h('div', { className: 'mv-pagination__actions' },
      h(Button, { variant: 'secondary', size: 'sm', disabled: pageNumber <= 1, onClick: () => go(pageNumber - 1), 'aria-label': '上一页' }, '上一页'),
      h(Button, { variant: 'secondary', size: 'sm', disabled: pageNumber >= totalPages, onClick: () => go(pageNumber + 1), 'aria-label': '下一页' }, '下一页'),
    ),
  );
}

export function Dialog({ open, title, onClose, children, footer, className }) {
  if (!open) return null;
  return h(
    'div',
    { className: 'mv-dialog-overlay', role: 'presentation', onMouseDown: (event) => { if (event.target === event.currentTarget && onClose) onClose(); } },
    h(
      'div',
      { className: cx('mv-dialog', className), role: 'dialog', 'aria-modal': 'true', 'aria-label': title || '对话框' },
      h('div', { className: 'mv-dialog__header' },
        h('h2', { className: 'mv-dialog__title' }, title),
        h('button', { type: 'button', className: 'mv-dialog__close', 'aria-label': '关闭', onClick: onClose }, '×'),
      ),
      h('div', { className: 'mv-dialog__body' }, children),
      footer ? h('div', { className: 'mv-dialog__footer' }, footer) : null,
    ),
  );
}

export function Alert({ tone = 'info', title, children, onClose, className }) {
  return h(
    'div',
    { className: cx('mv-alert', `mv-alert--${tone}`, className), role: tone === 'danger' ? 'alert' : 'status' },
    title ? h('div', { className: 'mv-alert__title' }, title) : null,
    children ? h('div', { className: 'mv-alert__content' }, children) : null,
    onClose ? h('button', { type: 'button', className: 'mv-alert__close', 'aria-label': '关闭提示', onClick: onClose }, '×') : null,
  );
}

export function StatusBadge({ tone = 'neutral', children, className }) {
  return h('span', { className: cx('mv-badge', `mv-badge--${tone}`, className), 'data-tone': tone }, children);
}

export function LoadingState({ text = '加载中…' }) {
  return h('div', { className: 'mv-state mv-state--loading', role: 'status', 'aria-live': 'polite' },
    h('span', { className: 'mv-spinner', 'aria-hidden': 'true' }),
    h('span', null, text),
  );
}

export function EmptyState({ title = '暂无数据', description, action }) {
  return h('div', { className: 'mv-state mv-state--empty' },
    h('div', { className: 'mv-state__title' }, title),
    description ? h('div', { className: 'mv-state__description' }, description) : null,
    action ? h('div', { className: 'mv-state__action' }, action) : null,
  );
}

export function ErrorState({ title = '加载失败', description, onRetry, retryText = '重试' }) {
  return h('div', { className: 'mv-state mv-state--error', role: 'alert' },
    h('div', { className: 'mv-state__title' }, title),
    description ? h('div', { className: 'mv-state__description' }, description) : null,
    onRetry ? h('div', { className: 'mv-state__action' }, h(Button, { variant: 'secondary', size: 'sm', onClick: onRetry }, retryText)) : null,
  );
}

export function ForbiddenState({ title = '无访问权限', description = '当前账号没有访问此资源的权限。' }) {
  return h('div', { className: 'mv-state mv-state--forbidden', role: 'alert' },
    h('div', { className: 'mv-state__title' }, title),
    h('div', { className: 'mv-state__description' }, description),
  );
}

export const UI_VERSION = '0.1.0';
