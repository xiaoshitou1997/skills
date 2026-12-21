package app.controller.admin;

import app.request.SaveSampleReq;
import app.response.GetSampleResp;
import app.service.SampleService;
import io.github.xiaoshitou1997.starter.web.PageReq;
import io.github.xiaoshitou1997.starter.web.PageResp;
import io.github.xiaoshitou1997.starter.web.Result;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;

@RestController
@RequestMapping("/api/v1/admin/samples")
public class SampleController {

    private final SampleService sampleService;

    public SampleController(SampleService sampleService) {
        this.sampleService = sampleService;
    }

    @GetMapping
    public Result<PageResp<GetSampleResp>> list(PageReq req) {
        return Result.success(sampleService.list(req));
    }

    @GetMapping("/{id}")
    public Result<GetSampleResp> get(@PathVariable Long id) {
        return Result.success(sampleService.get(id));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Result<GetSampleResp> create(@Valid @RequestBody SaveSampleReq req) {
        return Result.success(sampleService.create(req));
    }

    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @Valid @RequestBody SaveSampleReq req) {
        sampleService.update(id, req);
        return Result.success();
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        sampleService.delete(id);
        return Result.success();
    }
}
