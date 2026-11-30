package com.tdtu.order_service.service;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.UUID;

/**
 * Giờ lưu trong CSDL: giờ Việt Nam kèm múi giờ, đến giây (2026-10-05T10:00:00+07:00), cùng định dạng với 4 service còn
 * lại nên so sánh chuỗi trong SQL vẫn đúng thứ tự thời gian. Việt Nam không đổi giờ theo mùa nên dùng độ lệch cố định.
 * Kèm UUID mới.
 */
public final class Times {
    private Times() {}

    public static final ZoneOffset VN_OFFSET = ZoneOffset.ofHours(7);
    private static final DateTimeFormatter FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ssxxx");

    public static String iso(Instant t) {
        return t.truncatedTo(ChronoUnit.SECONDS).atOffset(VN_OFFSET).format(FORMAT);
    }

    public static String now() {
        return iso(Instant.now());
    }

    /** Đọc chuỗi giờ đã lưu: hiểu cả định dạng mới (+07:00) lẫn dữ liệu cũ dạng UTC (Z). */
    public static Instant parse(String s) {
        return OffsetDateTime.parse(s).toInstant();
    }

    public static String newId() {
        return UUID.randomUUID().toString();
    }
}
