package io.github.xiaoshitou1997.starter.file;

import java.io.InputStream;
import java.io.OutputStream;

public interface FileStorage {

    String store(InputStream content, String contentType, long sizeBytes);

    InputStream open(String storageName);

    void stream(String storageName, OutputStream out);

    void delete(String storageName);
}
