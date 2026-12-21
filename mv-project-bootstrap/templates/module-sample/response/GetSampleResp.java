package app.response;

import app.entity.SampleEntity;

public record GetSampleResp(Long id, String name) {

    public static GetSampleResp from(SampleEntity sample) {
        return new GetSampleResp(sample.getId(), sample.getName());
    }
}
