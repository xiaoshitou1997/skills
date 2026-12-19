package io.github.xiaoshitou1997.starter.otp;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

public interface OtpCodeRepository extends JpaRepository<OtpEntity, Long> {

    Optional<OtpEntity> findTopByTargetAndPurposeOrderByCreatedAtDesc(String target, String purpose);
}
