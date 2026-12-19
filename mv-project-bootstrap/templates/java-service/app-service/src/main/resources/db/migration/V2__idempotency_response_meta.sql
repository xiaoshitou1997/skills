-- 幂等重放响应元数据：持久化原始响应状态码与 Content-Type，重放保持原响应契约。
ALTER TABLE idempotency_keys ADD COLUMN response_status INT;
ALTER TABLE idempotency_keys ADD COLUMN response_content_type VARCHAR(128);
