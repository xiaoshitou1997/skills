package io.github.xiaoshitou1997.starter.idempotency;

import java.time.Instant;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
@Table(name = "idempotency_keys")
@Entity
public class IdempotencyKeyEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "idem_key", nullable = false)
    private String idemKey;

    @Column(nullable = false)
    private String principal;

    @Column(name = "request_hash", nullable = false)
    private String requestHash;

    @Column(nullable = false)
    private String status;

    @Column(name = "response_body")
    private byte[] responseBody;

    @Column(name = "response_status")
    private Integer responseStatus;

    @Column(name = "response_content_type", length = 128)
    private String responseContentType;

    @Column(name = "expires_at", nullable = false)
    private Instant expiresAt;
}
