package io.github.xiaoshitou1997.starter.web;

import java.util.List;

public record GetSessionResp(String username, List<String> permissions) {

    public GetSessionResp(String username) {
        this(username, List.of());
    }
}
