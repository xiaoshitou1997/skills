package io.github.xiaoshitou1997.starter.otp;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.security.SecureRandom;

import io.github.xiaoshitou1997.starter.error.Asserts;
import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.transaction.annotation.Transactional;

public class OtpService {

    private static final Duration TTL = Duration.ofMinutes(5);
    private static final int MAX_ATTEMPTS = 5;
    private static final Duration RESEND_INTERVAL = Duration.ofSeconds(60);
    private static final SecureRandom RANDOM = new SecureRandom();

    private final OtpCodeRepository otpCodeRepository;
    private final PasswordEncoder otpEncoder;
    private final Clock clock;

    public OtpService(OtpCodeRepository otpCodeRepository, PasswordEncoder otpEncoder, Clock clock) {
        this.otpCodeRepository = otpCodeRepository;
        this.otpEncoder = otpEncoder;
        this.clock = clock;
    }

    @Transactional
    public String issue(String target, String purpose) {
        String normalized = target.trim().toLowerCase();
        otpCodeRepository.findTopByTargetAndPurposeOrderByCreatedAtDesc(normalized, purpose)
            .filter(otp -> otp.getCreatedAt().isAfter(Instant.now(clock).minus(RESEND_INTERVAL)))
            .ifPresent(otp -> {
                throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_RESEND_TOO_FREQUENT);
            });
        String code = String.format("%06d", RANDOM.nextInt(1_000_000));
        Instant now = Instant.now(clock);
        OtpEntity otp = new OtpEntity();
        otp.setTarget(normalized);
        otp.setPurpose(purpose);
        otp.setCodeHash(otpEncoder.encode(code));
        otp.setExpiresAt(now.plus(TTL));
        otp.setAttemptCount(0);
        otp.setCreatedAt(now);
        otp.setUpdatedAt(now);
        otpCodeRepository.save(otp);
        return code;
    }

    /** noRollbackFor：错码计数与过期/耗尽焚毁的写操作必须顶住 ServiceException 回滚（RuntimeException 缺省回滚会吃掉计数与焚毁 DELETE）。 */
    @Transactional(noRollbackFor = ServiceException.class)
    public void verify(String target, String purpose, String code) {
        OtpEntity otp = Asserts.notNull(
            otpCodeRepository.findTopByTargetAndPurposeOrderByCreatedAtDesc(target.trim().toLowerCase(), purpose)
                .orElse(null), CommonErrorCodeEnum.COMMON_OTP_INVALID);
        if (Instant.now(clock).isAfter(otp.getExpiresAt())) {
            otpCodeRepository.delete(otp);
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_EXPIRED);
        }
        if (otp.getAttemptCount() >= MAX_ATTEMPTS) {
            otpCodeRepository.delete(otp);
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_EXHAUSTED);
        }
        if (!otpEncoder.matches(code, otp.getCodeHash())) {
            otp.setAttemptCount(otp.getAttemptCount() + 1);
            otp.setUpdatedAt(Instant.now(clock));
            throw new ServiceException(CommonErrorCodeEnum.COMMON_OTP_INVALID);
        }
        otpCodeRepository.delete(otp);
    }
}
