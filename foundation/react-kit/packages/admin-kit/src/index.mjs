// Admin 复合组件库：基于 MUI 与 MUI X Community 的页面级组合封装；基础组件唯一实现通道仍是 MUI。
// 契约真源：mv-design-system references/component-contract 与 profile-admin，交互规则见 ux-interaction-guide。
import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import {
  Alert,
  AlertTitle,
  Box,
  Breadcrumbs,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Link,
  List,
  ListItem,
  ListItemText,
  Skeleton,
  Stack,
  Typography,
} from '@mui/material';
import { DataGrid } from '@mui/x-data-grid';
import { zhCN as dataGridZhCN, enUS as dataGridEnUS } from '@mui/x-data-grid/locales';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import { SimpleTreeView } from '@mui/x-tree-view/SimpleTreeView';
import { TreeItem } from '@mui/x-tree-view/TreeItem';
import 'dayjs/locale/zh-cn.js';
import 'dayjs/locale/en.js';

const h = React.createElement;

export const ADMIN_KIT_VERSION = '0.1.0';

export const ADMIN_KIT_MESSAGES = {
  'zh-CN': {
    search: '查询',
    reset: '重置',
    submit: '确定',
    cancel: '取消',
    confirm: '确认',
    loading: '加载中…',
    empty: '暂无数据',
    errorTitle: '加载失败',
    retry: '重试',
    upload: '选择文件',
    uploadHint: '将文件拖入或点击选择',
    fileTooLarge: '文件超过大小限制',
    remove: '移除',
    close: '关闭通知',
    noRows: '暂无数据',
  },
  'en-US': {
    search: 'Search',
    reset: 'Reset',
    submit: 'Confirm',
    cancel: 'Cancel',
    confirm: 'Confirm',
    loading: 'Loading…',
    empty: 'No data',
    errorTitle: 'Failed to load',
    retry: 'Retry',
    upload: 'Choose files',
    uploadHint: 'Drop files here or click to choose',
    fileTooLarge: 'File exceeds the size limit',
    remove: 'Remove',
    close: 'Dismiss notification',
    noRows: 'No data',
  },
};

export function adminKitMessages(locale) {
  return ADMIN_KIT_MESSAGES[locale] || ADMIN_KIT_MESSAGES['zh-CN'];
}

export const TOAST_DURATIONS = Object.freeze({
  success: 3000,
  info: 3000,
  warning: 4000,
  error: 6000,
});

export function resolveToastDuration(tone = 'info') {
  return TOAST_DURATIONS[tone] || TOAST_DURATIONS.info;
}

function isPermissionAllowed(permission, permissions) {
  if (!permission) return true;
  if (!Array.isArray(permissions)) return false;
  return permissions.includes('*') || permissions.includes(permission);
}

export function ActionButton({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled,
  type = 'button',
  startIcon,
  children,
  ...rest
}) {
  const muiVariant = variant === 'primary' || variant === 'danger' ? 'contained' : variant === 'secondary' ? 'outlined' : 'text';
  const color = variant === 'danger' ? 'error' : 'primary';
  return h(
    Button,
    {
      ...rest,
      type,
      variant: muiVariant,
      color,
      size: size === 'sm' ? 'small' : 'medium',
      disabled: Boolean(disabled || loading),
      startIcon: loading ? h(CircularProgress, { size: 14, color: 'inherit' }) : startIcon,
    },
    children,
  );
}

export function PermissionButton({
  permission,
  permissions,
  fallback = null,
  deniedMode = 'hide',
  disabled,
  ...rest
}) {
  if (isPermissionAllowed(permission, permissions)) {
    return h(ActionButton, { ...rest, disabled });
  }
  if (deniedMode === 'disable') {
    return h(ActionButton, { ...rest, disabled: true });
  }
  return fallback;
}

export function PageContainer({ children, maxWidth = 1440, sx, ...rest }) {
  return h(
    Box,
    {
      component: 'main',
      ...rest,
      sx: {
        width: '100%',
        maxWidth,
        mx: 'auto',
        p: { xs: 2, md: 3 },
        ...(sx || {}),
      },
    },
    children,
  );
}

export function PageHeader({ title, subtitle, breadcrumbs = [], actions, sx }) {
  return h(
    Stack,
    {
      direction: { xs: 'column', sm: 'row' },
      spacing: 2,
      sx: { mb: 3, justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'flex-start' }, ...(sx || {}) },
    },
    h(
      Box,
      null,
      breadcrumbs && breadcrumbs.length > 0
        ? h(
          Breadcrumbs,
          { sx: { mb: 1 } },
          breadcrumbs.map((item, index) => (
            item.href && index < breadcrumbs.length - 1
              ? h(Link, { key: `${item.label}-${index}`, href: item.href, color: 'inherit', underline: 'hover' }, item.label)
              : h(Typography, { key: `${item.label}-${index}`, variant: 'body2', color: 'text.secondary' }, item.label)
          )),
        )
        : null,
      h(Typography, { variant: 'h1', component: 'h1' }, title),
      subtitle ? h(Typography, { variant: 'body2', color: 'text.secondary', sx: { mt: 0.5 } }, subtitle) : null,
    ),
    actions ? h(Stack, { direction: 'row', spacing: 1, sx: { flexWrap: 'wrap' } }, actions) : null,
  );
}

export function StatusBadge({ children, label, tone = 'neutral', size = 'small', sx, ...rest }) {
  const color = tone === 'success' ? 'success'
    : tone === 'warning' ? 'warning'
      : tone === 'danger' ? 'error'
        : tone === 'info' ? 'info'
          : 'default';
  return h(Chip, { ...rest, size, variant: 'outlined', color, label: label ?? children ?? '', sx });
}

export function EmptyState({ title, description, action, icon, locale = 'zh-CN', sx }) {
  const t = adminKitMessages(locale);
  return h(
    Stack,
    { spacing: 1, sx: { p: 4, textAlign: 'center', alignItems: 'center', ...(sx || {}) } },
    icon ? h(Box, { sx: { color: 'text.secondary', display: 'flex' } }, icon) : null,
    h(Typography, { variant: 'subtitle1', component: 'div' }, title ?? t.empty),
    description ? h(Typography, { variant: 'body2', color: 'text.secondary' }, description) : null,
    action ? h(Box, { sx: { pt: 1 } }, action) : null,
  );
}

export function ErrorState({ title, description, onRetry, retryLabel, locale = 'zh-CN', sx }) {
  const t = adminKitMessages(locale);
  return h(
    Alert,
    { severity: 'error', sx: { mb: 2, ...(sx || {}) } },
    title ? h(AlertTitle, null, title ?? t.errorTitle) : null,
    h(
      Stack,
      { spacing: 1, sx: { alignItems: 'flex-start' } },
      description ? h(Box, { component: 'span' }, description) : null,
      onRetry ? h(ActionButton, { variant: 'secondary', size: 'sm', onClick: onRetry }, retryLabel ?? t.retry) : null,
    ),
  );
}

export function useDelayedVisible(active, delay = 200) {
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    if (!active) {
      setVisible(false);
      return undefined;
    }
    const timer = setTimeout(() => setVisible(true), delay);
    return () => clearTimeout(timer);
  }, [active, delay]);
  return visible;
}

export function LoadingState({ text, locale = 'zh-CN', minHeight = 120, sx }) {
  const t = adminKitMessages(locale);
  return h(
    Stack,
    {
      role: 'status',
      'aria-live': 'polite',
      direction: 'row',
      spacing: 1.5,
      sx: { p: 4, minHeight, color: 'text.secondary', alignItems: 'center', justifyContent: 'center', ...(sx || {}) },
    },
    h(CircularProgress, { size: 20 }),
    h(Typography, { variant: 'body2' }, text ?? t.loading),
  );
}

export function TableSkeleton({ rows = 5, columns = 4, sx }) {
  return h(
    Box,
    { 'aria-hidden': 'true', sx: { p: 2, ...(sx || {}) } },
    Array.from({ length: rows }, (_, rowIndex) => h(
      Box,
      {
        key: rowIndex,
        sx: { display: 'grid', gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`, gap: 2, py: 1.25 },
      },
      Array.from({ length: columns }, (_, columnIndex) => h(Skeleton, {
        key: columnIndex,
        variant: 'rounded',
        height: 24,
        width: columnIndex === 0 ? '60%' : '85%',
      })),
    )),
  );
}

const ToastContext = createContext(null);

function ToastItem({ item, onDismiss, closeLabel }) {
  useEffect(() => {
    const timer = setTimeout(() => onDismiss(item.id), item.duration);
    return () => clearTimeout(timer);
  }, [item, onDismiss]);
  return h(
    Alert,
    {
      severity: item.tone === 'danger' ? 'error' : item.tone,
      variant: 'filled',
      onClose: () => onDismiss(item.id),
      closeText: closeLabel,
      sx: { minWidth: 280, maxWidth: 420, boxShadow: 3 },
    },
    item.message,
  );
}

export function ToastProvider({ children, locale = 'zh-CN' }) {
  const [items, setItems] = useState([]);
  const nextId = useRef(0);
  const t = adminKitMessages(locale);
  const dismiss = useCallback((id) => {
    setItems((current) => current.filter((item) => item.id !== id));
  }, []);
  const show = useCallback((message, options = {}) => {
    const tone = options.tone || 'info';
    const duration = options.duration ?? resolveToastDuration(tone === 'danger' || tone === 'error' ? 'error' : tone);
    nextId.current += 1;
    const item = { id: nextId.current, message, tone, duration };
    setItems((current) => [...current, item].slice(-3));
    return item.id;
  }, []);
  const value = useMemo(() => ({
    show,
    success: (message, options) => show(message, { ...options, tone: 'success' }),
    info: (message, options) => show(message, { ...options, tone: 'info' }),
    warning: (message, options) => show(message, { ...options, tone: 'warning' }),
    error: (message, options) => show(message, { ...options, tone: 'error' }),
    dismiss,
  }), [show, dismiss]);
  return h(
    ToastContext.Provider,
    { value },
    children,
    h(
      Box,
      { sx: { position: 'fixed', top: 72, right: 24, zIndex: (theme) => theme.zIndex.snackbar, display: 'flex', flexDirection: 'column', gap: 1, pointerEvents: 'none' } },
      items.map((item) => h(Box, { key: item.id, sx: { pointerEvents: 'auto' } },
        h(ToastItem, { item, onDismiss: dismiss, closeLabel: t.close }))),
    ),
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) throw new Error('useToast 必须在 ToastProvider 内使用');
  return context;
}

export function PageSection({ title, extra, children, sx }) {
  return h(
    Card,
    { sx },
    h(
      CardContent,
      null,
      title || extra
        ? h(
          Stack,
          { direction: 'row', spacing: 2, sx: { mb: 2, justifyContent: 'space-between', alignItems: 'center' } },
          title ? h(Typography, { variant: 'h3', component: 'h2' }, title) : null,
          extra || null,
        )
        : null,
      children,
    ),
  );
}

export function SearchForm({
  children,
  onSubmit,
  onReset,
  loading = false,
  actions,
  submitLabel,
  resetLabel,
  locale = 'zh-CN',
  sx,
}) {
  const t = adminKitMessages(locale);
  return h(
    Box,
    {
      component: 'form',
      onSubmit: (event) => {
        event.preventDefault();
        if (onSubmit) onSubmit(event);
      },
      sx: {
        mb: 2,
        display: 'flex',
        flexDirection: { xs: 'column', md: 'row' },
        alignItems: { xs: 'stretch', md: 'flex-end' },
        gap: 1.5,
        flexWrap: 'wrap',
        ...(sx || {}),
      },
    },
    h(Box, { sx: { flex: 1, minWidth: 0, display: 'flex', flexDirection: { xs: 'column', md: 'row' }, gap: 1.5, flexWrap: 'wrap', alignItems: { md: 'center' } } }, children),
    h(
      Stack,
      { direction: 'row', spacing: 1, sx: { alignItems: 'center', flexWrap: 'wrap' } },
      actions || null,
      onSubmit ? h(ActionButton, { type: 'submit', loading }, submitLabel ?? t.search) : null,
      onReset ? h(ActionButton, { variant: 'secondary', onClick: onReset }, resetLabel ?? t.reset) : null,
    ),
  );
}

export function toDataGridColumns(columns = []) {
  return columns.map((column) => {
    const mapped = {
      field: column.field ?? column.key,
      headerName: typeof column.title === 'string' ? column.title : String(column.field ?? column.key ?? ''),
      width: column.width,
      flex: column.flex,
      sortable: column.sortable ?? true,
      hide: column.hide,
      align: column.align,
      headerAlign: column.align,
    };
    if (column.render) mapped.renderCell = (params) => column.render(params.row, params);
    if (column.renderCell) mapped.renderCell = column.renderCell;
    if (column.valueGetter) mapped.valueGetter = (value, row) => column.valueGetter(value, row);
    return mapped;
  });
}

export function ProTable({
  rows = [],
  columns = [],
  loading = false,
  rowKey = 'id',
  getRowId,
  pagination,
  onPaginationChange,
  sort,
  onSortChange,
  checkboxSelection = false,
  onRowClick,
  toolbar,
  emptyText,
  height = 520,
  density = 'standard',
  locale = 'zh-CN',
  sx,
}) {
  const t = adminKitMessages(locale);
  const gridLocaleText = (locale === 'en-US' ? dataGridEnUS : dataGridZhCN).components.MuiDataGrid.defaultProps.localeText;
  const gridColumns = useMemo(() => toDataGridColumns(columns), [columns]);
  const resolveRowId = useMemo(() => {
    if (getRowId) return (row) => String(getRowId(row));
    return (row) => String(row?.[rowKey] ?? '');
  }, [getRowId, rowKey]);
  const paginationProps = pagination
    ? {
      paginationMode: 'server',
      paginationModel: { page: pagination.page, pageSize: pagination.pageSize },
      rowCount: pagination.rowCount,
      onPaginationModelChange: (model) => {
        if (onPaginationChange) onPaginationChange({ page: model.page, pageSize: model.pageSize });
      },
    }
    : {};
  const sortProps = sort !== undefined
    ? {
      sortingMode: 'server',
      sortModel: sort ? [{ field: sort.field, sort: sort.direction }] : [],
      onSortModelChange: (model) => {
        if (onSortChange) onSortChange(model && model.length > 0 ? { field: model[0].field, direction: model[0].sort || 'asc' } : null);
      },
    }
    : {};
  return h(
    Box,
    { sx: { width: '100%', ...(sx || {}) } },
    toolbar ? h(Stack, { direction: 'row', spacing: 1, sx: { mb: 1.5, justifyContent: 'flex-end', flexWrap: 'wrap' } }, toolbar) : null,
    h(
      Box,
      { sx: { height, width: '100%' } },
      h(DataGrid, {
        rows,
        columns: gridColumns,
        loading,
        getRowId: resolveRowId,
        density,
        disableRowSelectionOnClick: true,
        checkboxSelection,
        onRowClick: onRowClick ? (params) => onRowClick(params.row) : undefined,
        localeText: { ...gridLocaleText, noRowsLabel: emptyText ?? t.noRows },
        ...paginationProps,
        ...sortProps,
      }),
    ),
  );
}

export function FormDialog({
  open,
  title,
  children,
  onClose,
  onSubmit,
  submitLabel,
  cancelLabel,
  loading = false,
  error,
  maxWidth = 'sm',
  fullWidth = true,
  locale = 'zh-CN',
}) {
  const t = adminKitMessages(locale);
  return h(
    Dialog,
    { open, onClose: loading ? undefined : onClose, maxWidth, fullWidth },
    h(
      Box,
      {
        component: 'form',
        onSubmit: (event) => {
          event.preventDefault();
          if (onSubmit) onSubmit(event);
        },
      },
      h(DialogTitle, null, title),
      h(
        DialogContent,
        null,
        error ? h(Alert, { severity: 'error', sx: { mb: 2 } }, error) : null,
        children,
      ),
      h(
        DialogActions,
        null,
        h(ActionButton, { variant: 'secondary', onClick: onClose, disabled: loading }, cancelLabel ?? t.cancel),
        h(ActionButton, { type: 'submit', loading }, submitLabel ?? t.submit),
      ),
    ),
  );
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  cancelLabel,
  tone = 'danger',
  loading = false,
  onConfirm,
  onCancel,
  locale = 'zh-CN',
}) {
  const t = adminKitMessages(locale);
  return h(
    Dialog,
    { open, onClose: loading ? undefined : onCancel, maxWidth: 'xs', fullWidth: true },
    h(DialogTitle, null, title),
    h(DialogContent, null, description ? h(Typography, { variant: 'body2', color: 'text.secondary' }, description) : null),
    h(
      DialogActions,
      null,
      h(ActionButton, { variant: 'secondary', onClick: onCancel, disabled: loading }, cancelLabel ?? t.cancel),
      h(ActionButton, { variant: tone === 'danger' ? 'danger' : 'primary', loading, onClick: onConfirm }, confirmLabel ?? t.confirm),
    ),
  );
}

export function DetailSection({ title, actions, items, columns = 2, children, sx }) {
  const gridColumns = { xs: '1fr', sm: `repeat(${Math.max(1, Math.min(columns, 3))}, minmax(0, 1fr))` };
  return h(
    Card,
    { sx },
    h(
      CardContent,
      null,
      title || actions
        ? h(
          Stack,
          { direction: 'row', spacing: 2, sx: { mb: 2, justifyContent: 'space-between', alignItems: 'center' } },
          title ? h(Typography, { variant: 'h3', component: 'h2' }, title) : null,
          actions || null,
        )
        : null,
      items && items.length > 0
        ? h(
          Box,
          { sx: { display: 'grid', gridTemplateColumns: gridColumns, gap: 2 } },
          items.map((item, index) => h(
            Box,
            { key: item.key ?? `${item.label}-${index}`, sx: { gridColumn: item.span ? `span ${item.span}` : undefined } },
            h(Typography, { variant: 'caption', color: 'text.secondary', component: 'div' }, item.label),
            h(Typography, { variant: 'body2', component: 'div', sx: { mt: 0.5 } }, item.value ?? '—'),
          )),
        )
        : null,
      children || null,
    ),
  );
}

export function StatCard({ title, value, description, delta, trend = 'flat', icon, sx }) {
  const deltaColor = trend === 'up' ? 'success.main' : trend === 'down' ? 'error.main' : 'text.secondary';
  return h(
    Card,
    { sx },
    h(
      CardContent,
      null,
      h(
        Stack,
        { direction: 'row', spacing: 2, sx: { justifyContent: 'space-between', alignItems: 'flex-start' } },
        h(
          Box,
          null,
          h(Typography, { variant: 'body2', color: 'text.secondary' }, title),
          h(Typography, { variant: 'h2', component: 'div', sx: { mt: 1 } }, value),
          delta ? h(Typography, { variant: 'body2', sx: { mt: 0.5, color: deltaColor } }, delta) : null,
          description ? h(Typography, { variant: 'caption', color: 'text.secondary', component: 'div', sx: { mt: 0.5 } }, description) : null,
        ),
        icon ? h(Box, { sx: { color: 'primary.main', display: 'flex' } }, icon) : null,
      ),
    ),
  );
}

export function FileUploader({
  accept,
  multiple = false,
  maxSizeMB,
  disabled = false,
  files,
  onFilesChange,
  onReject,
  label,
  hint,
  locale = 'zh-CN',
  sx,
}) {
  const t = adminKitMessages(locale);
  const [selected, setSelected] = useState(files || []);
  const current = files || selected;
  const update = (next) => {
    if (!files) setSelected(next);
    if (onFilesChange) onFilesChange(next);
  };
  const handleChange = (event) => {
    const incoming = Array.from(event.target.files || []);
    event.target.value = '';
    const limit = maxSizeMB ? maxSizeMB * 1024 * 1024 : null;
    const accepted = [];
    const rejected = [];
    for (const file of incoming) {
      if (limit && file.size > limit) rejected.push(file);
      else accepted.push(file);
    }
    if (rejected.length && onReject) onReject(rejected);
    const next = multiple ? [...current, ...accepted] : accepted.slice(0, 1);
    update(next);
  };
  return h(
    Stack,
    { spacing: 1, sx },
    h(
      Button,
      { component: 'label', variant: 'outlined', disabled, sx: { alignSelf: 'flex-start' } },
      label ?? t.upload,
      h('input', { type: 'file', hidden: true, accept, multiple, disabled, onChange: handleChange }),
    ),
    hint ? h(Typography, { variant: 'caption', color: 'text.secondary' }, hint) : null,
    current.length > 0
      ? h(
        List,
        { dense: true, sx: { border: 1, borderColor: 'divider', borderRadius: 1 } },
        current.map((file, index) => h(
          ListItem,
          {
            key: `${file.name}-${file.size}-${index}`,
            secondaryAction: h(ActionButton, {
              variant: 'ghost',
              size: 'sm',
              onClick: () => update(current.filter((_, itemIndex) => itemIndex !== index)),
              'aria-label': `${t.remove} ${file.name}`,
            }, t.remove),
          },
          h(ListItemText, { primary: file.name, secondary: `${Math.ceil(file.size / 1024)} KB` }),
        )),
      )
      : null,
  );
}

export function DateField({
  label,
  value,
  onChange,
  disabled = false,
  minDate,
  maxDate,
  locale = 'zh-CN',
  sx,
}) {
  return h(
    LocalizationProvider,
    { dateAdapter: AdapterDayjs, adapterLocale: locale === 'en-US' ? 'en' : 'zh-cn' },
    h(DatePicker, {
      label,
      value,
      onChange,
      disabled,
      minDate,
      maxDate,
      sx,
      slotProps: { textField: { size: 'small', fullWidth: true } },
    }),
  );
}

function renderTreeItems(nodes) {
  return (nodes || []).map((node) => h(
    TreeItem,
    { key: node.id, itemId: node.id, label: node.label },
    node.children && node.children.length > 0 ? renderTreeItems(node.children) : null,
  ));
}

export function TreePanel({ nodes = [], defaultExpandedItems, defaultSelectedItems, onSelectedItemsChange, onExpandedItemsChange, title, actions, sx }) {
  return h(
    Card,
    { sx },
    h(
      CardContent,
      null,
      title || actions
        ? h(
          Stack,
          { direction: 'row', spacing: 2, sx: { mb: 1.5, justifyContent: 'space-between', alignItems: 'center' } },
          title ? h(Typography, { variant: 'h3', component: 'h2' }, title) : null,
          actions || null,
        )
        : null,
      h(
        SimpleTreeView,
        {
          defaultExpandedItems,
          defaultSelectedItems,
          onSelectedItemsChange,
          onExpandedItemsChange,
          sx: { minHeight: 120 },
        },
        renderTreeItems(nodes),
      ),
    ),
  );
}
