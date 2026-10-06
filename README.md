# Khe Nứt Thủy Cung

Tên cũ: Xóm Câu (repo, tên miền `xom-cau.vercel.app`, khoá lưu `xom-cau:*`, project Supabase `xom-cau` vẫn giữ tên cũ).
Web game câu cá 2D chibi vẽ mềm, thế giới chung không mang yếu tố quốc gia nào, chơi được trên máy tính và điện thoại.
Đang chuyển từ bản pixel cũ (đang chạy ở `main`) sang kiểu vẽ mềm nét, vật chính diện (`AGENTS.md` mục 0).
Luật bắt buộc khi làm bất cứ phần nào: `AGENTS.md`.

## Chạy thử

Chạy server tĩnh ở gốc repo rồi mở trình duyệt:

```
python -m http.server 8765 --bind 127.0.0.1
```

| Link | Là gì |
| --- | --- |
| `http://127.0.0.1:8765/` | Game (thêm `?nguoi=25` để thử 25 người câu giả, `?dev=1` để hiện công cụ gỡ lỗi) |
| `http://127.0.0.1:8765/nhan-vat/xem/16-nhan-vat-ghep-manh.html` | Thử nhân vật, tủ đồ, câu thử |
| `http://127.0.0.1:8765/sinh-vat/xem/23-sinh-vat-xem.html` | Duyệt sinh vật theo đợt |
| `http://127.0.0.1:8765/gui/the-share/share-the-ca.html` | Mẫu thẻ share cá |
| `http://127.0.0.1:8765/gui/the-share/share-loa-phuong.html` | Mẫu thẻ share tin loa phường |
| `http://127.0.0.1:8765/quan-tri/` | Trang quản trị (đăng nhập tài khoản game có quyền quản trị) |

Bản chạy trên mạng (để thử bằng điện thoại): `https://xom-cau.vercel.app/`.
Đưa bản mới lên: `npx vercel deploy --prod` ở gốc repo (cần đăng nhập Vercel); `.vercelignore` bỏ nguồn AI, script dựng, tài liệu.

Sau khi đổi ảnh hoặc dữ liệu, bấm Ctrl+F5 một lần để bỏ bộ đệm.

## Cái gì ở đâu

| Thư mục | Có gì |
| --- | --- |
| `index.html` | Trang game |
| `game/` | Toàn bộ code chạy: cảnh, câu cá, GUI, bộ vẽ nhân vật rig, CSS, PixiJS |
| `nhan-vat/` | Nhân vật người chơi: mảnh rig và `rig.json`, trang phục, ảnh gốc, script dựng, trang thử |
| `npc/` | Dữ liệu NPC (tên, bộ đồ, vai, chợ, lời thoại) |
| `sinh-vat/` | Cá, sinh vật, rác: dữ liệu `du-lieu.json`, ảnh x1, bóng, trong cảnh, atlas, đột biến, sheet gốc AI, script dựng, trang duyệt |
| `vat-pham/` | Cần câu, skin, mồi, vật liệu, giá trang phục, thú cưng và xe (pixel B, 8 hướng), nội thất |
| `map/` | Map: Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc, thư viện vật chung `map/thu-vien/`, phác thảo layout, công cụ dựng; Ao Làng, Bờ Sông bản cũ đang ẩn |
| `gui/` | Khung, nút, icon, thẻ share, script dựng GUI |
| `choi-chung/` | Chơi nhiều người qua Supabase Realtime: số liệu phòng, chat, biểu cảm, báo lỗi, thống kê; script sao lưu, cấp quyền quản trị; migration máy chủ ở `supabase/migrations/` |
| `quan-tri/` | Trang quản trị `/quan-tri/`: người chơi, khoá, tặng quà, loa toàn server, công tắc sự kiện, lỗi JS, thống kê |
| `cong-cu-chung/` | Hàm Python dùng chung (đường dẫn, tách sprite, pixel hoá, bảng màu chung, gọi Management API của Supabase) |
| `tai-lieu/` | Ảnh chuẩn, thiết kế game, tham khảo, quy trình làm việc bằng omp và Orca |

Mỗi thư mục phần có `README.md` riêng: dữ liệu theo định dạng nào, dựng lại bằng lệnh gì, chỗ còn yếu.
Thư viện Python để chạy script dựng: `pip install pillow numpy scipy "perfect-pixel[opencv]"`; sao lưu máy chủ cần thêm `pip install "psycopg[binary]"`.

## Làm việc bằng omp và Orca

Cài máy mới, prompt cho terminal chính, vai trò các terminal con, trạng thái và bước tiếp theo: `tai-lieu/quy-trinh-agent/README.md`.
