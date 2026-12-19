package io.github.xiaoshitou1997.starter.i18n;

import java.util.List;

public record Dict(String type, String label, List<Option> items) {
}
