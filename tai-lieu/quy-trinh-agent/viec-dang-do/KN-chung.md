# Khe nứt và Trời đổi: luật chung cho mọi việc KN*

Repo D:/XomCau. Thiết kế đã được người dùng duyệt: tai-lieu/thiet-ke/khe-nut.md (đọc hết trước khi làm). Đọc AGENTS.md, game/README.md, README của phần mình sửa. Comment code ngắn, chỉ cho AI đọc. Không commit.

## Các terminal đang chạy song song (KHÔNG sửa file của họ)
- PB2 (pixel đồ người): nhan-vat/**, game/rig-nhan-vat.js, phần do/trangPhuc của vat-pham/du-lieu.json, Tủ đồ trong game/gui-man.js.
- PB3 (pixel xe, thú): game/xe*.js, game/thu-cung*.js, vat-pham/cong-cu/**, vat-pham/anh/xe*, thu-cung*, phần xe/thuCung của vat-pham/du-lieu.json.
- KN1 Trời đổi, KN2 Sinh vật khe nứt, KN3 Màn mở đầu và ăn mừng (xem dưới).
File dùng chung (game/choi.js, game/canh.js, game/gui-man.js, game/cau-ca.js, choi-chung/du-lieu.json, npc/du-lieu.json): đọc lại ngay trước mỗi lần sửa, sửa từng chỗ nhỏ, không định dạng lại, không đổi tên hàm người khác dùng. Nếu cần đổi chỗ thuộc terminal khác thì nhắn main.

## Chưa làm đợt này (đừng đụng)
Đổi tên Bến Ông Ba thành Bến Cây Gạo (khe-nut.md 6.5: làm sau khi PB2, PB3 xong); kỷ vật dùng (Nâng ngọc, skin cần, phao, đồ nhà, Cần Khương Tử Nha: mục 5.2) làm đợt sau. Trong chữ mới tạm viết "Bến Ông Ba".

## Hợp đồng giữa KN1, KN2, KN3
- Dữ liệu sinh vật (KN2 viết, KN1 đọc) trong sinh-vat/du-lieu.json: `nhom`: "that" | "khe-nut" (con Tếu không có khoá); `troiDoi`: "chi" (chỉ ra lúc Trời đổi) hoặc { "gap": N } (lúc Trời đổi tỉ lệ gấp N), tuỳ chọn `"kieu": ["xoay","giong",...]`; `kyVat`: id kỷ vật (chuỗi).
- Module game/troi-doi.js (KN1 viết) export: `troiDoiMap(mapId, bayGioMs)` -> null | { kieu: "sam"|"mua"|"xoay"|"suong"|"giong", batDau, ketThuc, baoTruoc (ms mốc báo), xoay: {x,y,r} | null }; `laTrongXoay(x, y, td)`; sự kiện `troi-doi` phát trên window khi đổi trạng thái (detail như trên). KN3 dùng cho xem trước ở màn mở đầu: `xemTruocTroiDoi(kieu, giay)` (KN1 export, chỉ hiệu ứng, không đổi tỉ lệ).
- Lọc loài theo Trời đổi trong chonCa (choi.js) do KN1 làm, đọc `nhom`/`troiDoi`.
- Màn kết quả sinh vật khe nứt (ruy băng ngọc "SINH VẬT KHE NỨT!", phao ngọc khi cắn, cột ngọc người khác thấy, dòng "Bán sẽ được thêm 1 <kỷ vật>") và cộng kỷ vật khi bán: KN3. Kỷ vật lưu ở S.vatLieu[id] (cạnh vảy cá, cùng cách lưu); danh sách kỷ vật (id, tên, icon) KN2 thêm vào vat-pham/du-lieu.json mục vatLieu (chỉ nối thêm mục mới, không sửa mục khác).
- Thử: `?troiDoi=<kieu>:<giây>` ép Trời đổi (KN1).

## Nghiệm thu chung
Chạy thật 1536x776 DPR1.25 và 844x390 DPR3 (http://127.0.0.1:8765/?mang=0&xu=99999999, Ctrl+F5), không lỗi JS, ảnh chụp gửi main, cập nhật README phần đã sửa. Báo worker_done kèm danh sách file đã sửa.
