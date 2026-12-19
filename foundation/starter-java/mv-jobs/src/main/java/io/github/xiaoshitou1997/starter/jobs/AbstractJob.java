package io.github.xiaoshitou1997.starter.jobs;

import java.util.UUID;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;

public abstract class AbstractJob {

    private static final Logger log = LoggerFactory.getLogger(AbstractJob.class);

    public void run() {
        MDC.put("requestId", UUID.randomUUID().toString());
        try {
            doRun();
        } catch (Exception e) {
            log.error("job failed: {}", getClass().getSimpleName(), e);
            markFailure(e);
        } finally {
            MDC.remove("requestId");
        }
    }

    protected abstract void doRun();

    protected abstract void markFailure(Exception e);
}
