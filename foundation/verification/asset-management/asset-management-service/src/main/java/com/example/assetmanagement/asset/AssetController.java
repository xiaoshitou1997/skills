package com.example.assetmanagement.asset;

import com.example.assetmanagement.asset.dto.AssetCreateReq;
import com.example.assetmanagement.asset.dto.AssetResp;
import com.example.assetmanagement.asset.dto.AssetStatusChangeReq;
import com.example.assetmanagement.asset.dto.AssetUpdateReq;
import io.github.xiaoshitou1997.starter.web.PageReq;
import io.github.xiaoshitou1997.starter.web.PageResp;
import io.github.xiaoshitou1997.starter.web.Result;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/admin/assets")
public class AssetController {

    private final AssetService assetService;

    public AssetController(AssetService assetService) {
        this.assetService = assetService;
    }

    @GetMapping
    public Result<PageResp<AssetResp>> list(PageReq pageReq,
        @RequestParam(name = "keyword", required = false) String keyword,
        @RequestParam(name = "status", required = false) AssetStatus status) {
        return Result.success(assetService.list(pageReq, keyword, status));
    }

    @GetMapping("/{id}")
    public Result<AssetResp> get(@PathVariable("id") Long id) {
        return Result.success(assetService.get(id));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Result<AssetResp> create(@Valid @RequestBody AssetCreateReq req) {
        return Result.success(assetService.create(req));
    }

    @PutMapping("/{id}")
    public Result<AssetResp> update(@PathVariable("id") Long id, @Valid @RequestBody AssetUpdateReq req) {
        return Result.success(assetService.update(id, req));
    }

    @PostMapping("/{id}/status")
    public Result<AssetResp> changeStatus(@PathVariable("id") Long id,
        @Valid @RequestBody AssetStatusChangeReq req) {
        return Result.success(assetService.changeStatus(id, req));
    }
}
