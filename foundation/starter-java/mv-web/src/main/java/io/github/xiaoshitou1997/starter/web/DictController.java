package io.github.xiaoshitou1997.starter.web;

import io.github.xiaoshitou1997.starter.i18n.DictService;
import io.github.xiaoshitou1997.starter.i18n.GetDictResp;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/dicts")
public class DictController {

    private final DictService dictService;

    public DictController(DictService dictService) {
        this.dictService = dictService;
    }

    @GetMapping("/{name}")
    public Result<GetDictResp> dict(@PathVariable String name) {
        return Result.success(dictService.render(name));
    }
}
