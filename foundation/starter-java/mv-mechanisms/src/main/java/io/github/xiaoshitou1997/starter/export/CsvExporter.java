package io.github.xiaoshitou1997.starter.export;

import java.io.IOException;
import java.io.OutputStream;
import java.io.OutputStreamWriter;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.function.Function;

import io.github.xiaoshitou1997.starter.i18n.Localizable;
import org.springframework.context.support.MessageSourceAccessor;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.servlet.mvc.method.annotation.StreamingResponseBody;
import org.springframework.web.util.UriUtils;

public final class CsvExporter {

    private static final char UTF8_BOM = '﻿';
    private static final Set<Character> FORMULA_PREFIXES = Set.of('=', '+', '-', '@', '\t', '\r');

    private CsvExporter() {
    }

    public record ExportColumn<T>(Localizable header, Function<T, Object> extractor) {
    }

    public static <T> ResponseEntity<StreamingResponseBody> response(String filename, MessageSourceAccessor messages,
                                                                     List<ExportColumn<T>> columns,
                                                                     Function<Integer, List<T>> pageFetcher) {
        Locale locale = LocaleContextHolder.getLocale();
        StreamingResponseBody body = out -> writeCsv(out, messages, columns, pageFetcher, locale);
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION,
                "attachment; filename*=UTF-8''" + UriUtils.encode(filename, StandardCharsets.UTF_8))
            .contentType(MediaType.parseMediaType("text/csv;charset=UTF-8"))
            .body(body);
    }

    private static <T> void writeCsv(OutputStream out, MessageSourceAccessor messages,
        List<ExportColumn<T>> columns, Function<Integer, List<T>> pageFetcher, Locale locale) throws IOException {
        Writer writer = new OutputStreamWriter(out, StandardCharsets.UTF_8);
        writer.write(UTF8_BOM);
        writeRow(writer, columns.stream()
            .map(c -> escape(messages.getMessage(c.header().getLocaleKey(), locale))).toList());
        int page = 0;
        List<T> batch;
        while (!(batch = pageFetcher.apply(page++)).isEmpty()) {
            for (T row : batch) {
                writeRow(writer, columns.stream().map(c -> escape(c.extractor().apply(row))).toList());
            }
        }
        writer.flush();
    }

    private static void writeRow(Writer out, List<String> cells) throws IOException {
        for (int i = 0; i < cells.size(); i++) {
            if (i > 0) {
                out.write(',');
            }
            out.write(cells.get(i));
        }
        out.write('\n');
    }

    private static String escape(Object value) {
        String cell = value == null ? "" : String.valueOf(value);
        StringBuilder sb = new StringBuilder("\"");
        if (!cell.isEmpty() && FORMULA_PREFIXES.contains(cell.charAt(0))) {
            sb.append('\'');
        }
        return sb.append(cell.replace("\"", "\"\"")).append('"').toString();
    }
}
