import type { ReactNode, ButtonHTMLAttributes, InputHTMLAttributes, TextareaHTMLAttributes, SelectHTMLAttributes, HTMLAttributes } from 'react';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> { variant?: 'primary' | 'secondary' | 'danger' | 'ghost'; size?: 'md' | 'sm'; loading?: boolean; }
export function Button(props: ButtonProps): ReactNode;
export interface FieldProps { label?: ReactNode; htmlFor?: string; error?: ReactNode; hint?: ReactNode; required?: boolean; children?: ReactNode; className?: string; }
export function Field(props: FieldProps): ReactNode;
export interface InputProps extends InputHTMLAttributes<HTMLInputElement> { invalid?: boolean; }
export function Input(props: InputProps): ReactNode;
export interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> { invalid?: boolean; }
export function Textarea(props: TextareaProps): ReactNode;
export interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> { invalid?: boolean; children?: ReactNode; }
export function Select(props: SelectProps): ReactNode;
export interface PageHeaderProps { title: ReactNode; subtitle?: ReactNode; actions?: ReactNode; className?: string; }
export function PageHeader(props: PageHeaderProps): ReactNode;
export interface CardProps { title?: ReactNode; extra?: ReactNode; children?: ReactNode; className?: string; }
export function Card(props: CardProps): ReactNode;
export interface ToolbarProps { children?: ReactNode; className?: string; }
export function Toolbar(props: ToolbarProps): ReactNode;
export interface FilterBarProps { children?: ReactNode; actions?: ReactNode; className?: string; }
export function FilterBar(props: FilterBarProps): ReactNode;
export interface Column<T = Record<string, unknown>> { key: string; title: ReactNode; width?: string | number; render?: (row: T) => ReactNode; }
export interface DataTableProps<T = Record<string, unknown>> { columns: Column<T>[]; rows: T[]; rowKey?: string | ((row: T) => string | number); caption?: ReactNode; className?: string; onRowClick?: (row: T) => void; }
export function DataTable<T = Record<string, unknown>>(props: DataTableProps<T>): ReactNode;
export interface PaginationProps { pageNumber: number; pageSize: number; total: number; onChange?: (next: { pageNumber: number; pageSize: number }) => void; className?: string; }
export function Pagination(props: PaginationProps): ReactNode;
export interface DialogProps { open: boolean; title?: ReactNode; onClose?: () => void; children?: ReactNode; footer?: ReactNode; className?: string; }
export function Dialog(props: DialogProps): ReactNode;
export interface AlertProps { tone?: 'info' | 'success' | 'warning' | 'danger'; title?: ReactNode; children?: ReactNode; onClose?: () => void; className?: string; }
export function Alert(props: AlertProps): ReactNode;
export interface StatusBadgeProps { tone?: 'neutral' | 'success' | 'warning' | 'danger' | 'info'; children?: ReactNode; className?: string; }
export function StatusBadge(props: StatusBadgeProps): ReactNode;
export function LoadingState(props: { text?: string }): ReactNode;
export function EmptyState(props: { title?: ReactNode; description?: ReactNode; action?: ReactNode }): ReactNode;
export function ErrorState(props: { title?: ReactNode; description?: ReactNode; onRetry?: () => void; retryText?: string }): ReactNode;
export function ForbiddenState(props: { title?: ReactNode; description?: ReactNode }): ReactNode;
export const UI_VERSION: string;
