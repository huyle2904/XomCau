# Mẫu giao việc và lệnh Orca

Tài liệu cho terminal chính (main).
Mọi lệnh `orca` chạy bằng công cụ shell của omp (bash), không chạy từ kernel Python.

## 1. Mẫu đặc tả

Viết đặc tả ra file tạm (ngoài repo), rồi đưa vào `--spec "$(cat <file>)"`; xoá file tạm sau khi giao.

```text
<Một câu: việc gì, cho map/trang/sinh vật nào>. Làm nhanh.

BỐI CẢNH
- Người dùng muốn gì (ghi gần nguyên văn), vì sao phải sửa, đã thử gì và bị chê gì.
- Tài liệu cần đọc (đường dẫn, mục).

TARGET
- File, thư mục sẽ tạo hoặc sửa.

CHANGE
1. Từng bước cụ thể, số đo cụ thể (px, màu hex, cỡ), cách làm đã chốt.

CONSTRAINTS
- Không đụng gì; không commit, không push; không chụp ảnh tổng, không quay video (khi làm nhanh); không dùng em dash.

OWNERSHIP
- Danh sách file, thư mục được sửa.

OBSERVABLE ACCEPTANCE
- Kết quả đo được (ví dụ: chạy không lỗi JS ở 1920x970, 844x390 DPR 3; ảnh duyệt ở đâu).
- Gửi worker_done --outcome succeeded kèm --report-path tới <báo cáo>, 3 câu tóm tắt.
```

## 2. Khởi động điều phối (đầu phiên)

```bash
# Tạo Run và gắn terminal main làm điều phối
orca orchestration run-create --objective "Xóm Câu: điều phối vẽ sinh vật, map, GUI, code" --json

# Tạo 4 terminal con chạy omp (ghi lại handle term_... trong kết quả JSON)
orca terminal create --worktree active --title "Research" --command "omp" --json
orca terminal create --worktree active --title "Vẽ sinh vật" --command "omp" --json
orca terminal create --worktree active --title "Vẽ map" --command "omp" --json
orca terminal create --worktree active --title "Lập trình" --command "omp" --json
```

Chờ khoảng 15 giây cho omp khởi động xong (xem bằng `orca terminal read --terminal <handle>`), rồi giao việc "Nhận vai" cho từng terminal như mục 3, với spec là khối luật chung cộng khối vai trò trong `vai-tro-terminal-con.md`.

## 3. Giao một việc

```bash
F=<file đặc tả tạm>
T=$(orca orchestration task-create --task-title "<tiêu đề ngắn>" --display-name "<tên terminal>" --spec "$(cat $F)" --json | grep -m1 -o '"id": "task_[a-z0-9]*' | cut -d'"' -f4)
orca orchestration dispatch --task $T --to <handle term_...> --inject --json   # ghi lại id ctx_...
rm -f $F
```

## 4. Chờ kết quả, trả lời, khép việc

```bash
# Chờ (chạy nền, có thể lâu 5-30 phút); trả về khi có worker_done, question hoặc escalation
orca orchestration check --wait --types "worker_done,escalation,question" --timeout-ms 1800000 --json

# Terminal con hỏi (type question): trả lời theo id tin nhắn
orca orchestration reply --id <msg_...> --body "<trả lời>" --json

# Việc xong (type worker_done): giữ terminal sống cho việc sau
orca orchestration worker-retain --dispatch <ctx_...> --json

# Gửi thêm chỉ dẫn cho một việc đang chạy
orca orchestration send --to dispatch:<ctx_...> --type status --priority high --subject "<tiêu đề>" --body "<nội dung>"
```

Mỗi lần nhận một lô tin phải xác nhận (ack) lô đó, nếu không lần chờ sau trả lại đúng lô cũ.
Cách gọn và không bị đua: gộp ack vào lần chờ kế tiếp:

```bash
orca orchestration check --ack <delivery_...> --wait --types "worker_done,escalation,question" --timeout-ms 1800000 --json
```

Đừng chạy ack và chờ thành hai lệnh song song: lệnh chờ có thể chạy trước và trả lại lô cũ (`"replayed": true`).

## 5. Lỗi đã gặp

| Lỗi | Cách xử lý |
| --- | --- |
| `orca orchestration worker-start --agent omp` luôn hỏng ở `agent_readiness` (Orca không thấy omp rảnh) | Không dùng worker-start; tạo terminal bằng `orca terminal create --command "omp"` rồi `dispatch --inject` như mục 3. |
| Chạy `orca` từ kernel Python báo `consumer_fenced` | Kernel không có biến môi trường `ORCA_*`; luôn chạy `orca` bằng shell. |
| Lần chờ trả lại tin cũ (`"replayed": true`) | Chưa ack lô trước; dùng `check --ack <delivery> --wait ...`. |
| Terminal con làm dở thì terminal bị đóng | Tạo terminal mới, giao lại việc với đặc tả đầy đủ (terminal mới không nhớ gì). |
| Trang xem thử lỗi tải rig vài giây | Script dựng nhân vật đang xoá rồi tạo lại `nhan-vat/anh/`; tải lại trang sau khi script chạy xong. |

## 6. Main kiểm nhanh trước khi báo

- Mở trang bằng trình duyệt ẩn của omp ở đúng cỡ khung người dùng hay dùng (ví dụ 1568x712 khi có thanh bookmark, 1920x970, điện thoại ngang 844x390 DPR 3), đo bằng số, chụp một ảnh soi chỗ đã sửa.
- Xem ảnh duyệt, ảnh phóng to từng sprite; soi viền, màu lệch, nét vỡ.
- Báo người dùng: kết quả, link `http://127.0.0.1:8765/...`, chỗ còn yếu, câu cần chốt.
