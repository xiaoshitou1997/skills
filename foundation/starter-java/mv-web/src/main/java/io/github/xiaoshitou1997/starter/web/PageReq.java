package io.github.xiaoshitou1997.starter.web;

import lombok.Data;

@Data
public class PageReq {

    public static final int DEFAULT_PAGE_NUMBER = 1;
    public static final int DEFAULT_PAGE_SIZE = 20;
    public static final int MAX_PAGE_SIZE = 100;

    private Integer pageNumber;
    private Integer pageSize;

    public void setPageNumber(Integer pageNumber) {
        this.pageNumber = normalizePageNumber(pageNumber);
    }

    public void setPageSize(Integer pageSize) {
        this.pageSize = normalizePageSize(pageSize);
    }

    public int safePageNumber() {
        return normalizePageNumber(pageNumber);
    }

    public int safePageSize() {
        return normalizePageSize(pageSize);
    }

    private static int normalizePageNumber(Integer value) {
        return (value == null || value < 1) ? DEFAULT_PAGE_NUMBER : value;
    }

    private static int normalizePageSize(Integer value) {
        return (value == null || value < 1) ? DEFAULT_PAGE_SIZE : Math.min(value, MAX_PAGE_SIZE);
    }
}
