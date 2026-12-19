package com.example.assetmanagement.asset;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Objects;

import com.example.assetmanagement.asset.dto.AssetCreateReq;
import com.example.assetmanagement.asset.dto.AssetResp;
import com.example.assetmanagement.asset.dto.AssetStatusChangeReq;
import com.example.assetmanagement.asset.dto.AssetUpdateReq;
import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import io.github.xiaoshitou1997.starter.web.PageReq;
import io.github.xiaoshitou1997.starter.web.PageResp;
import jakarta.persistence.criteria.Predicate;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class AssetService {

    private final AssetRepository assetRepository;

    public AssetService(AssetRepository assetRepository) {
        this.assetRepository = assetRepository;
    }

    @Transactional(readOnly = true)
    public PageResp<AssetResp> list(PageReq pageReq, String keyword, AssetStatus status) {
        String normalizedKeyword = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        Specification<Asset> specification = (root, query, cb) -> {
            List<Predicate> predicates = new ArrayList<>();
            if (!normalizedKeyword.isEmpty()) {
                String pattern = "%" + normalizedKeyword + "%";
                predicates.add(cb.or(
                    cb.like(cb.lower(root.get("code")), pattern),
                    cb.like(cb.lower(root.get("name")), pattern)));
            }
            if (status != null) {
                predicates.add(cb.equal(root.get("status"), status));
            }
            return cb.and(predicates.toArray(Predicate[]::new));
        };
        Pageable pageable = PageRequest.of(pageReq.safePageNumber() - 1, pageReq.safePageSize(),
            Sort.by(Sort.Direction.DESC, "id"));
        return PageResp.of(assetRepository.findAll(specification, pageable), AssetResp::from);
    }

    @Transactional(readOnly = true)
    public AssetResp get(Long id) {
        return AssetResp.from(find(id));
    }

    @Transactional
    public AssetResp create(AssetCreateReq req) {
        String code = normalize(req.code());
        if (assetRepository.existsByCode(code)) {
            throw new ServiceException(AssetErrorCodeEnum.ASSET_CODE_DUPLICATE, code);
        }
        Asset asset = Asset.create(code, normalize(req.name()), normalize(req.category()),
            blankToNull(req.location()), blankToNull(req.owner()));
        return AssetResp.from(saveUnique(asset, code));
    }

    @Transactional
    public AssetResp update(Long id, AssetUpdateReq req) {
        Asset asset = find(id);
        requireVersion(asset, req.version());
        String code = normalize(req.code());
        if (!asset.getCode().equals(code) && assetRepository.existsByCodeAndIdNot(code, id)) {
            throw new ServiceException(AssetErrorCodeEnum.ASSET_CODE_DUPLICATE, code);
        }
        asset.setCode(code);
        asset.setName(normalize(req.name()));
        asset.setCategory(normalize(req.category()));
        asset.setLocation(blankToNull(req.location()));
        asset.setOwner(blankToNull(req.owner()));
        return AssetResp.from(saveUnique(asset, code));
    }

    @Transactional
    public AssetResp changeStatus(Long id, AssetStatusChangeReq req) {
        Asset asset = find(id);
        requireVersion(asset, req.version());
        if (asset.getStatus() == req.status()) {
            return AssetResp.from(asset);
        }
        if (!asset.getStatus().canTransitionTo(req.status())) {
            throw new ServiceException(AssetErrorCodeEnum.ASSET_INVALID_TRANSITION,
                asset.getStatus().name(), req.status().name());
        }
        asset.setStatus(req.status());
        return AssetResp.from(assetRepository.saveAndFlush(asset));
    }

    private Asset find(Long id) {
        return assetRepository.findById(id)
            .orElseThrow(() -> new ServiceException(AssetErrorCodeEnum.ASSET_NOT_FOUND, id));
    }

    private void requireVersion(Asset asset, Integer version) {
        if (!Objects.equals(asset.getVersion(), version)) {
            throw new ServiceException(CommonErrorCodeEnum.COMMON_CONFLICT);
        }
    }

    private Asset saveUnique(Asset asset, String code) {
        try {
            return assetRepository.saveAndFlush(asset);
        } catch (DataIntegrityViolationException e) {
            // 并发创建/改码时唯一约束兜底：统一转为业务冲突，不暴露 500
            throw new ServiceException(AssetErrorCodeEnum.ASSET_CODE_DUPLICATE, code);
        }
    }

    private static String normalize(String value) {
        return value == null ? "" : value.trim();
    }

    private static String blankToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
