// 服务层机制：统一 base URL、包络解析（code/message/data 三段，仅 code 判定成功）、超时与取消、
// 幂等键（Idempotency-Key：同一意图重试同键，成功后弃用）、错误码映射与兜底（未收录码保留原始码）、
// 分页参数签名承载（pageNumber/pageSize，前端不传排序字段）、竞态仅采纳最后结果。
// 判据真源：frontend-guide「数据获取与服务层」——第二套包络语义即设计错误。
export const SUCCESS_CODE = 100000;

export class ApiError extends Error {
  constructor(code, message, traceId) {
    super(message);
    this.name = 'ApiError';
    this.code = code;
    this.traceId = traceId;
  }
}

export class StaleResultError extends Error {
  constructor() {
    super('过期响应：已有更新一次的请求结果');
    this.name = 'StaleResultError';
  }
}

export function parseEnvelope(payload) {
  if (
    payload === null || typeof payload !== 'object' || Array.isArray(payload) ||
    typeof payload.code !== 'number' || typeof payload.message !== 'string'
  ) {
    return { envelope: false };
  }
  return { envelope: true, code: payload.code, message: payload.message, data: payload.data, traceId: payload.traceId };
}

export function createClient({ baseUrl, timeout = 10000, fetchImpl = globalThis.fetch, mapError } = {}) {
  if (!baseUrl || typeof baseUrl !== 'string') throw new TypeError('createClient: baseUrl 必填');
  const base = baseUrl.replace(/\/+$/, '');
  return async function request(path, {
    method = 'GET',
    query,
    body,
    headers = {},
    signal,
    timeout: timeoutMs = timeout,
    idempotencyKey,
  } = {}) {
    const search = query == null ? '' : `?${new URLSearchParams(query)}`;
    const signals = [AbortSignal.timeout(timeoutMs)];
    if (signal) signals.push(signal);
    const merged = AbortSignal.any(signals);
    const response = await fetchImpl(`${base}${path}${search}`, {
      method,
      headers: {
        ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
        ...(idempotencyKey ? { 'Idempotency-Key': idempotencyKey } : {}),
        ...headers,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: merged,
    });
    const payload = await response.json().catch(() => null);
    const parsed = parseEnvelope(payload);
    if (parsed.envelope && parsed.code === SUCCESS_CODE) return parsed.data;
    if (parsed.envelope) {
      throw mapError
        ? mapError(parsed.code, parsed.message, parsed)
        : new ApiError(parsed.code, parsed.message, parsed.traceId);
    }
    // 非包络响应（网关/安全层直出等）：统一兜底，保留原始 HTTP 状态码
    throw mapError
      ? mapError(response.status, response.statusText || '非包络响应', parsed)
      : new ApiError(response.status, response.statusText || '非包络响应');
  };
}

// 幂等键：UUID；键的生命周期归服务层意图——同一意图的重试携带同一键，成功后弃用，不入组件层。
export const newIdempotencyKey = () => globalThis.crypto.randomUUID();

// 分页参数由服务层函数签名承载：pageNumber/pageSize 必填（禁无界全表）；
// 排序由后端定序，前端不传排序字段；筛选条件按域透传（undefined/null/空串丢弃）。
export function buildPageQuery({ pageNumber, pageSize, ...filters } = {}) {
  if (!Number.isInteger(pageNumber) || pageNumber < 1) {
    throw new TypeError('buildPageQuery: pageNumber 必须为正整数');
  }
  if (!Number.isInteger(pageSize) || pageSize < 1) {
    throw new TypeError('buildPageQuery: pageSize 必须为正整数');
  }
  const query = new URLSearchParams();
  query.set('pageNumber', String(pageNumber));
  query.set('pageSize', String(pageSize));
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== null && value !== '') query.set(key, String(value));
  }
  return query;
}

// 竞态：仅采纳最后一次调用的结果，先前调用的结果判过期抛 StaleResultError，调用方按需静默。
export function latestOnly(fn) {
  let issued = 0;
  return async (...args) => {
    const mine = ++issued;
    const value = await fn(...args);
    if (mine !== issued) throw new StaleResultError();
    return value;
  };
}
