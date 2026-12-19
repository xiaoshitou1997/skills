import { ApiError, buildPageQuery } from '@xiaoshitou1997/core';
import type { AdminApi } from '@xiaoshitou1997/app-shell';

export type AssetStatus = 'IDLE' | 'IN_USE' | 'MAINTENANCE' | 'RETIRED';

export interface Asset {
  id: number;
  code: string;
  name: string;
  category: string;
  location: string | null;
  owner: string | null;
  status: AssetStatus;
  version: number;
  createdAt: string;
  updatedAt: string | null;
  createdBy: number | null;
  updatedBy: number | null;
}

export interface AssetPage {
  pageNumber: number;
  pageSize: number;
  total: number;
  items: Asset[];
}

export interface AssetListParams {
  pageNumber: number;
  pageSize: number;
  keyword?: string;
  status?: AssetStatus;
}

export interface AssetInput {
  code: string;
  name: string;
  category: string;
  location?: string;
  owner?: string;
}

export interface AssetUpdateInput extends AssetInput {
  version: number;
}

export const STATUS_META: Record<AssetStatus, { label: string; tone: 'neutral' | 'success' | 'warning' | 'danger' | 'info' }> = {
  IDLE: { label: '闲置', tone: 'neutral' },
  IN_USE: { label: '使用中', tone: 'success' },
  MAINTENANCE: { label: '维护中', tone: 'warning' },
  RETIRED: { label: '已退役', tone: 'danger' },
};

export const STATUS_OPTIONS: AssetStatus[] = ['IDLE', 'IN_USE', 'MAINTENANCE', 'RETIRED'];

export const NEXT_STATUSES: Record<AssetStatus, AssetStatus[]> = {
  IDLE: ['IN_USE', 'MAINTENANCE', 'RETIRED'],
  IN_USE: ['IDLE', 'MAINTENANCE', 'RETIRED'],
  MAINTENANCE: ['IDLE', 'RETIRED'],
  RETIRED: [],
};

export function isForbidden(error: unknown): boolean {
  return error instanceof ApiError && (error.code === 100006 || error.code === 403);
}

export function isNotFound(error: unknown): boolean {
  return error instanceof ApiError && (error.code === 300001 || error.code === 404);
}

export interface IdempotencyOptions {
  idempotencyKey: string;
}

function requireKey(options: IdempotencyOptions): string {
  const key = options?.idempotencyKey;
  if (!key || !key.trim()) throw new TypeError('idempotencyKey is required for POST mutations');
  return key;
}

export function createAssetApi(api: AdminApi) {
  const base = '/admin/assets';
  return {
    list(params: AssetListParams): Promise<AssetPage> {
      const query = buildPageQuery({
        pageNumber: params.pageNumber,
        pageSize: params.pageSize,
        keyword: params.keyword?.trim() || undefined,
        status: params.status || undefined,
      });
      return api.get<AssetPage>(base, { query });
    },
    get(id: number | string): Promise<Asset> {
      return api.get<Asset>(`${base}/${id}`);
    },
    create(input: AssetInput, options: IdempotencyOptions): Promise<Asset> {
      return api.post<Asset>(base, input, { idempotencyKey: requireKey(options) });
    },
    update(id: number | string, input: AssetUpdateInput): Promise<Asset> {
      return api.put<Asset>(`${base}/${id}`, input);
    },
    changeStatus(
      id: number | string,
      status: AssetStatus,
      version: number,
      options: IdempotencyOptions,
    ): Promise<Asset> {
      return api.post<Asset>(`${base}/${id}/status`, { status, version }, {
        idempotencyKey: requireKey(options),
      });
    },
  };
}

export type AssetApi = ReturnType<typeof createAssetApi>;
