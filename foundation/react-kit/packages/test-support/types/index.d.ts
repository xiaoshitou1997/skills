import type { ReactElement } from 'react';

export declare const SUCCESS_CODE: number;
export declare function envelope<T = unknown>(data?: T, extra?: Record<string, unknown>): { code: number; message: string; data: T } & Record<string, unknown>;
export declare function errorEnvelope(code: number, message: string, data?: unknown): { code: number; message: string; data: unknown };
export interface MockResponse { status?: number; body?: unknown; headers?: Record<string, string> }
export type MockHandler = (url: string, init?: RequestInit) => MockResponse | Promise<MockResponse>;
export interface MockCallInit extends Omit<RequestInit, 'headers' | 'body'> {
  headers?: Record<string, string>;
  body?: string | null;
}
export interface MockCall { url: string; init: MockCallInit; }
export declare function createMockFetch(handler: MockHandler | Record<string, MockResponse>): {
  fetchImpl: typeof fetch;
  calls: MockCall[];
};
export declare function renderMarkup(element: ReactElement): string;
export declare function flushPromises(): Promise<void>;
export { React };
