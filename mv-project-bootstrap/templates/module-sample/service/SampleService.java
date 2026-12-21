package app.service;

import app.entity.SampleEntity;
import app.repository.SampleRepository;
import app.request.SaveSampleReq;
import app.response.GetSampleResp;
import app.error.SampleErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.Asserts;
import io.github.xiaoshitou1997.starter.web.PageReq;
import io.github.xiaoshitou1997.starter.web.PageResp;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class SampleService {

    private final SampleRepository sampleRepository;

    public SampleService(SampleRepository sampleRepository) {
        this.sampleRepository = sampleRepository;
    }

    @Transactional(readOnly = true)
    public PageResp<GetSampleResp> list(PageReq req) {
        return PageResp.of(sampleRepository.findAll(PageRequest.of(req.safePageNumber() - 1, req.safePageSize(), Sort.by(Sort.Direction.DESC, "id"))), GetSampleResp::from);
    }

    @Transactional(readOnly = true)
    public GetSampleResp get(Long id) {
        return GetSampleResp.from(getSample(id));
    }

    @Transactional
    public GetSampleResp create(SaveSampleReq req) {
        String name = req.getName().trim();
        Asserts.isTrue(!sampleRepository.existsByName(name), SampleErrorCodeEnum.SAMPLE_DUPLICATE);
        SampleEntity sample = new SampleEntity();
        sample.setName(name);
        return GetSampleResp.from(sampleRepository.saveAndFlush(sample));
    }

    @Transactional
    public void update(Long id, SaveSampleReq req) {
        SampleEntity sample = getSample(id);
        String name = req.getName().trim();
        Asserts.isTrue(!sampleRepository.existsByNameAndIdNot(name, id), SampleErrorCodeEnum.SAMPLE_DUPLICATE);
        sample.setName(name);
        sampleRepository.saveAndFlush(sample);
    }

    @Transactional
    public void delete(Long id) {
        sampleRepository.delete(getSample(id));
    }

    private SampleEntity getSample(Long id) {
        return Asserts.notNull(sampleRepository.findById(id).orElse(null), SampleErrorCodeEnum.SAMPLE_NOT_FOUND);
    }
}
