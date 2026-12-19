package io.github.xiaoshitou1997.starter.i18n;

import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import io.github.xiaoshitou1997.starter.error.CommonErrorCodeEnum;
import io.github.xiaoshitou1997.starter.error.ServiceException;
import org.springframework.context.support.MessageSourceAccessor;
import org.springframework.stereotype.Component;

@Component
public class DictService {

    private final Map<String, Localizable[]> enums = new ConcurrentHashMap<>();
    private final MessageSourceAccessor messageSourceAccessor;

    public DictService(MessageSourceAccessor messageSourceAccessor) {
        this.messageSourceAccessor = messageSourceAccessor;
    }

    public <T extends Enum<T> & Localizable> void register(Class<T> enumType) {
        enums.put(LocaleKeys.dictName(enumType), enumType.getEnumConstants());
    }

    public GetDictResp render(String name) {
        Localizable[] values = enums.get(name);
        if (values == null) {
            throw new ServiceException(CommonErrorCodeEnum.COMMON_PARAM_INVALID, name);
        }
        List<Option> options = Arrays.stream(values)
            .map(value -> new Option(((Enum<?>) value).name(),
                messageSourceAccessor.getMessage(value.getLocaleKey() + ".label")))
            .toList();
        return new GetDictResp(options);
    }
}
