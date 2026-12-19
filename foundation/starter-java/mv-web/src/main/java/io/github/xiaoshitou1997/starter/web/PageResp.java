package io.github.xiaoshitou1997.starter.web;

import java.util.List;
import java.util.function.Function;

import lombok.Data;
import org.springframework.data.domain.Page;

@Data
public class PageResp<E> {

    private Integer pageNumber;
    private Integer pageSize;
    private Long total;
    private List<E> items = List.of();

    public static <E> PageResp<E> of(Integer pageNumber, Integer pageSize, long total, List<E> items) {
        PageResp<E> resp = new PageResp<>();
        resp.pageNumber = pageNumber;
        resp.pageSize = pageSize;
        resp.total = total;
        resp.items = items == null ? List.of() : List.copyOf(items);
        return resp;
    }

    public static <T, E> PageResp<E> of(Page<T> page, Function<T, E> mapper) {
        return of(page.getNumber() + 1, page.getSize(), page.getTotalElements(),
            page.getContent().stream().map(mapper).toList());
    }

    public static <E> PageResp<E> singlePage(List<E> items) {
        int size = items == null ? 0 : items.size();
        return of(1, size, size, items);
    }
}
