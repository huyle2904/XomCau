-- Kinh tế máy chủ: hàm nhỏ chỉ dùng hàm, toán tử có sẵn (gọi qua tên đủ schema) bỏ `set search_path` để Postgres gộp thẳng vào
-- câu gọi (hàm có SET không được gộp, mỗi lần gọi lưu và trả lại cấu hình: một lượt gieo gọi hàng nghìn lần, chậm khoảng 40 ms).
alter function rieng.kt_so(jsonb, double precision) reset search_path;
alter function rieng.kt_mang(jsonb) reset search_path;
alter function rieng.kt_doi(jsonb) reset search_path;
alter function rieng.kt_tron(double precision) reset search_path;
alter function rieng.kt_dat(jsonb, text, text, jsonb) reset search_path;
alter function rieng.kt_cong(jsonb, text, text, bigint) reset search_path;
alter function rieng.kt_them(jsonb, text, text) reset search_path;
alter function rieng.kt_w(jsonb, boolean, double precision) reset search_path;
alter function rieng.kt_ts_bac(text, jsonb, jsonb, boolean, jsonb, text[]) reset search_path;
alter function rieng.kt_sk_dang(jsonb, bigint) reset search_path;
alter function rieng.kt_ms() reset search_path;
