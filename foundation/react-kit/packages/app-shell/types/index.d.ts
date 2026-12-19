import type { ReactNode } from 'react';

export interface SessionUser { username: string; displayName?: string; permissions?: string[]; }
export interface RequestOptions { method?: string; query?: URLSearchParams | Record<string, string>; body?: unknown; headers?: Record<string, string>; signal?: AbortSignal; timeout?: number; idempotencyKey?: string; }
export interface AdminApi {
  request<T = unknown>(path: string, options?: RequestOptions): Promise<T>;
  get<T = unknown>(path: string, options?: Omit<RequestOptions, 'method' | 'body'>): Promise<T>;
  post<T = unknown>(path: string, body?: unknown, options?: Omit<RequestOptions, 'method' | 'body'>): Promise<T>;
  put<T = unknown>(path: string, body?: unknown, options?: Omit<RequestOptions, 'method' | 'body'>): Promise<T>;
  patch<T = unknown>(path: string, body?: unknown, options?: Omit<RequestOptions, 'method' | 'body'>): Promise<T>;
  delete<T = unknown>(path: string, options?: Omit<RequestOptions, 'method' | 'body'>): Promise<T>;
  login(username: string, password: string): Promise<unknown>;
  logout(): Promise<unknown>;
  currentSession(): Promise<SessionUser>;
}
export declare function createAdminApi(options?: { baseUrl?: string; fetchImpl?: typeof fetch }): AdminApi;
export declare function getCookie(name: string): string;
export declare function useHashRoute(defaultRoute?: string): [string, (target: string) => void];
export declare function hasPermission(user: SessionUser | null | undefined, permission?: string): boolean;
export interface AuthState { status: 'loading' | 'authenticated' | 'anonymous'; user: SessionUser | null; error: string | null; login(username: string, password: string): Promise<SessionUser>; logout(): Promise<void>; hasPermission(permission?: string): boolean; }
export declare function AuthProvider(props: { api: AdminApi; children?: ReactNode; loadSession?: boolean }): ReactNode;
export declare function useAuth(): AuthState;
export declare function formatApiError(error: unknown, fallback?: string): string;
export type AppShellLocale = 'zh-CN' | 'en-US';
export declare function LoginPage(props: { title?: string; subtitle?: string; onSuccess?: (user: SessionUser) => void; locale?: AppShellLocale }): ReactNode;
export interface NavItem { key: string; label: ReactNode; href?: string; children?: NavItem[]; }
export declare function AppShell(props: { brand?: ReactNode; navigation?: NavItem[]; activeKey?: string; user?: SessionUser | null; onNavigate?: (item: NavItem) => void; onLogout?: () => void; onToggleTheme?: () => void; locale?: AppShellLocale; onToggleLocale?: () => void; topbarActions?: ReactNode; children?: ReactNode }): ReactNode;
export declare function RequireAuth(props: { children?: ReactNode; fallback?: ReactNode; locale?: AppShellLocale }): ReactNode;
export declare function RequirePermission(props: { permission: string; children?: ReactNode; fallback?: ReactNode; locale?: AppShellLocale }): ReactNode;
export declare const APP_SHELL_VERSION: string;
