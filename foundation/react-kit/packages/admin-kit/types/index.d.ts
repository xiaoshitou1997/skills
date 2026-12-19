// @xiaoshitou1997/admin-kit 类型声明；运行时真源 src/index.mjs。
import type { ReactNode, CSSProperties } from 'react';
import type { SxProps, Theme } from '@mui/material/styles';
import type { ButtonProps } from '@mui/material/Button';
import type { Dayjs } from 'dayjs';

export type AdminKitLocale = 'zh-CN' | 'en-US';
export type AdminKitTone = 'neutral' | 'info' | 'success' | 'warning' | 'danger';

export declare const ADMIN_KIT_VERSION: string;
export declare const ADMIN_KIT_MESSAGES: Record<AdminKitLocale, Record<string, string>>;
export declare function adminKitMessages(locale?: AdminKitLocale): Record<string, string>;
export declare const TOAST_DURATIONS: Readonly<Record<'success' | 'info' | 'warning' | 'error', number>>;
export declare function resolveToastDuration(tone?: string): number;

export interface ActionButtonProps extends Omit<ButtonProps, 'variant' | 'size' | 'color'> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md';
  loading?: boolean;
}

export interface PermissionButtonProps extends ActionButtonProps {
  permission?: string;
  permissions?: string[];
  fallback?: ReactNode;
  deniedMode?: 'hide' | 'disable';
}

export interface PageContainerProps {
  children?: ReactNode;
  maxWidth?: number | string;
  sx?: SxProps<Theme>;
  [key: string]: unknown;
}

export interface PageBreadcrumb { label: ReactNode; href?: string; }
export interface PageHeaderProps {
  title: ReactNode;
  subtitle?: ReactNode;
  breadcrumbs?: PageBreadcrumb[];
  actions?: ReactNode;
  sx?: SxProps<Theme>;
}

export interface StatusBadgeProps {
  children?: ReactNode;
  label?: ReactNode;
  tone?: AdminKitTone;
  size?: 'small' | 'medium';
  sx?: SxProps<Theme>;
  [key: string]: unknown;
}

export interface EmptyStateProps {
  title?: ReactNode;
  description?: ReactNode;
  action?: ReactNode;
  icon?: ReactNode;
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export interface ErrorStateProps {
  title?: ReactNode;
  description?: ReactNode;
  onRetry?: () => void;
  retryLabel?: ReactNode;
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export declare function useDelayedVisible(active: boolean, delay?: number): boolean;
export interface LoadingStateProps {
  text?: ReactNode;
  locale?: AdminKitLocale;
  minHeight?: number | string;
  sx?: SxProps<Theme>;
}
export interface TableSkeletonProps { rows?: number; columns?: number; sx?: SxProps<Theme>; }

export type ToastTone = AdminKitTone | 'error';
export interface ToastOptions { tone?: ToastTone; duration?: number; }
export interface ToastApi {
  show(message: ReactNode, options?: ToastOptions): number;
  success(message: ReactNode, options?: Omit<ToastOptions, 'tone'>): number;
  info(message: ReactNode, options?: Omit<ToastOptions, 'tone'>): number;
  warning(message: ReactNode, options?: Omit<ToastOptions, 'tone'>): number;
  error(message: ReactNode, options?: Omit<ToastOptions, 'tone'>): number;
  dismiss(id: number): void;
}
export declare function ToastProvider(props: { children?: ReactNode; locale?: AdminKitLocale }): ReactNode;
export declare function useToast(): ToastApi;

export interface PageSectionProps { title?: ReactNode; extra?: ReactNode; children?: ReactNode; sx?: SxProps<Theme>; }

export interface SearchFormProps {
  children?: ReactNode;
  onSubmit?: (event: unknown) => void;
  onReset?: () => void;
  loading?: boolean;
  actions?: ReactNode;
  submitLabel?: ReactNode;
  resetLabel?: ReactNode;
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export interface ProColumn<T = Record<string, unknown>> {
  field?: string;
  key?: string;
  title: ReactNode;
  width?: number;
  flex?: number;
  sortable?: boolean;
  hide?: boolean;
  align?: 'left' | 'center' | 'right';
  render?: (row: T, params: { row: T; value: unknown }) => ReactNode;
  renderCell?: (params: { row: T; value: unknown }) => ReactNode;
  valueGetter?: (value: unknown, row: T) => unknown;
}
export interface ProTablePagination { page: number; pageSize: number; rowCount: number; }
export interface ProTableSort { field: string; direction: 'asc' | 'desc'; }
export interface ProTableProps<T = Record<string, unknown>> {
  rows: T[];
  columns: ProColumn<T>[];
  loading?: boolean;
  rowKey?: keyof T | string;
  getRowId?: (row: T) => string | number;
  pagination?: ProTablePagination;
  onPaginationChange?: (model: { page: number; pageSize: number }) => void;
  sort?: ProTableSort | null;
  onSortChange?: (sort: ProTableSort | null) => void;
  checkboxSelection?: boolean;
  onRowClick?: (row: T) => void;
  toolbar?: ReactNode;
  emptyText?: string;
  height?: number | string;
  density?: 'compact' | 'standard' | 'comfortable';
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export interface FormDialogProps {
  open: boolean;
  title?: ReactNode;
  children?: ReactNode;
  onClose?: () => void;
  onSubmit?: (event: unknown) => void;
  submitLabel?: ReactNode;
  cancelLabel?: ReactNode;
  loading?: boolean;
  error?: ReactNode;
  maxWidth?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | false;
  fullWidth?: boolean;
  locale?: AdminKitLocale;
}

export interface ConfirmDialogProps {
  open: boolean;
  title?: ReactNode;
  description?: ReactNode;
  confirmLabel?: ReactNode;
  cancelLabel?: ReactNode;
  tone?: 'danger' | 'primary';
  loading?: boolean;
  onConfirm?: () => void;
  onCancel?: () => void;
  locale?: AdminKitLocale;
}

export interface DetailItem { key?: string; label: ReactNode; value?: ReactNode; span?: number; }
export interface DetailSectionProps {
  title?: ReactNode;
  actions?: ReactNode;
  items?: DetailItem[];
  columns?: number;
  children?: ReactNode;
  sx?: SxProps<Theme>;
}

export interface StatCardProps {
  title: ReactNode;
  value: ReactNode;
  description?: ReactNode;
  delta?: ReactNode;
  trend?: 'up' | 'down' | 'flat';
  icon?: ReactNode;
  sx?: SxProps<Theme>;
}

export interface FileUploaderProps {
  accept?: string;
  multiple?: boolean;
  maxSizeMB?: number;
  disabled?: boolean;
  files?: File[];
  onFilesChange?: (files: File[]) => void;
  onReject?: (files: File[]) => void;
  label?: ReactNode;
  hint?: ReactNode;
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export interface DateFieldProps {
  label?: ReactNode;
  value: Dayjs | null;
  onChange: (value: Dayjs | null) => void;
  disabled?: boolean;
  minDate?: Dayjs;
  maxDate?: Dayjs;
  locale?: AdminKitLocale;
  sx?: SxProps<Theme>;
}

export interface TreeNode { id: string; label: ReactNode; children?: TreeNode[]; }
export interface TreePanelProps {
  nodes: TreeNode[];
  defaultExpandedItems?: string[];
  defaultSelectedItems?: string | string[];
  onSelectedItemsChange?: (event: unknown, itemIds: string | string[]) => void;
  onExpandedItemsChange?: (event: unknown, itemIds: string[]) => void;
  title?: ReactNode;
  actions?: ReactNode;
  sx?: SxProps<Theme>;
}

export declare function toDataGridColumns<T = Record<string, unknown>>(columns?: ProColumn<T>[]): Record<string, unknown>[];
export declare function ActionButton(props: ActionButtonProps): ReactNode;
export declare function PermissionButton(props: PermissionButtonProps): ReactNode;
export declare function PageContainer(props: PageContainerProps): ReactNode;
export declare function PageHeader(props: PageHeaderProps): ReactNode;
export declare function StatusBadge(props: StatusBadgeProps): ReactNode;
export declare function EmptyState(props: EmptyStateProps): ReactNode;
export declare function ErrorState(props: ErrorStateProps): ReactNode;
export declare function LoadingState(props: LoadingStateProps): ReactNode;
export declare function TableSkeleton(props: TableSkeletonProps): ReactNode;
export declare function PageSection(props: PageSectionProps): ReactNode;
export declare function SearchForm(props: SearchFormProps): ReactNode;
export declare function ProTable<T = Record<string, unknown>>(props: ProTableProps<T>): ReactNode;
export declare function FormDialog(props: FormDialogProps): ReactNode;
export declare function ConfirmDialog(props: ConfirmDialogProps): ReactNode;
export declare function DetailSection(props: DetailSectionProps): ReactNode;
export declare function StatCard(props: StatCardProps): ReactNode;
export declare function FileUploader(props: FileUploaderProps): ReactNode;
export declare function DateField(props: DateFieldProps): ReactNode;
export declare function TreePanel(props: TreePanelProps): ReactNode;
