export declare const SUCCESS_CODE = 100000;

export declare class ApiError extends Error {
  readonly code: number;
  readonly traceId?: unknown;
  constructor(code: number, message: string, traceId?: unknown);
}

export declare class StaleResultError extends Error {
  constructor();
}

export interface Envelope<T = unknown> {
  code: number;
  message: string;
  data: T;
  traceId?: unknown;
}

export type ParsedEnvelope<T = unknown> =
  | { envelope: false }
  | { envelope: true; code: number; message: string; data: T; traceId?: unknown };

export declare function parseEnvelope<T = unknown>(payload: unknown): ParsedEnvelope<T>;

export interface RequestOptions {
  method?: string;
  query?: URLSearchParams | Record<string, string>;
  body?: unknown;
  headers?: Record<string, string>;
  signal?: AbortSignal;
  timeout?: number;
  idempotencyKey?: string;
}

export type RequestFn = <T = unknown>(path: string, options?: RequestOptions) => Promise<T>;

export interface CreateClientOptions {
  baseUrl: string;
  timeout?: number;
  fetchImpl?: typeof fetch;
  mapError?: (code: number, message: string, envelope: unknown) => Error;
}

export declare function createClient(options: CreateClientOptions): RequestFn;

export declare function newIdempotencyKey(): string;

export declare function buildPageQuery(
  params: { pageNumber: number; pageSize: number } & Record<string, unknown>,
): URLSearchParams;

export declare function latestOnly<TArgs extends unknown[], R>(
  fn: (...args: TArgs) => Promise<R>,
): (...args: TArgs) => Promise<R>;
