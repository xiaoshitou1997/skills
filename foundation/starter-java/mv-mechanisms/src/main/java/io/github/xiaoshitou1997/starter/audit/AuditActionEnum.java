package io.github.xiaoshitou1997.starter.audit;

public enum AuditActionEnum {

    LOGIN("audit.login"), LOGOUT("audit.logout"), ACCESS_DENIED("audit.access");

    private final String detailKeyBase;

    AuditActionEnum(String detailKeyBase) {
        this.detailKeyBase = detailKeyBase;
    }

    public String detailKey(String result) {
        return detailKeyBase + "." + result.toLowerCase() + ".message";
    }
}
