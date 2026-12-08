# HANDOFF — Nâng cấp đồ hoạ 2D Vẽ Mềm (Hướng A) — Khe Nứt Thủy Cung (XomCau)

Tài liệu bàn giao để tiếp tục phát triển ở máy nhà (cho cả người dùng lẫn AI agent đọc vào làm tiếp ngay không cần mò lại từ đầu).

- **Ngày cập nhật**: 2026-12-08
- **Nhánh đang làm việc**: `feat/huong-a-dot-1` (tách từ `origin/huyle2904/map-bien-mem`, **chưa gộp vào `main`** và chưa deploy lại Vercel)
- **Repo**: `https://github.com/huyle2904/XomCau`
- **Bản live hiện tại (pixel cũ trên `main`)**: `https://khetnuttc.vercel.app`

---

## 1. Cách kéo về & chạy thử ngay ở máy nhà

```bash
git clone https://github.com/huyle2904/XomCau.git
cd XomCau
git fetch origin
git checkout -b feat/huong-a-dot-1 origin/feat/huong-a-dot-1
```
*(Nếu đã có repo sẵn trên máy nhà: `git fetch origin && git checkout feat/huong-a-dot-1 && git pull`.)*

Chạy server cục bộ (Python 3.10+):
```bash
python -m http.server 8765 --bind 127.0.0.1
```

Các đường dẫn test nhanh trên trình duyệt:
- **Bản 2D mềm mặc định** (Bãi Biển mềm, Nam gile + mũ rơm, Mèo Mướp, Xe máy, 50.000 xu, mở sẵn tủ đồ mẫu): `http://127.0.0.1:8765/`
- **Thử nhanh phom Nữ váy yếm**: `http://127.0.0.1:8765/?bo=nu`
- **Thử nhanh phom Áo khoác gió + giày thể thao**: `http://127.0.0.1:8765/?bo=khoac`
- **Soi bảng đủ 4 hướng × 10 tư thế + biểu cảm của rig nhân vật**: `http://127.0.0.1:8765/nhan-vat/xem/mem.html?k=2`
- **So sánh trực tiếp với bản pixel cũ**: `http://127.0.0.1:8765/?mem=0`
- **Thử các map mềm khác đang có trong nhánh nền**: `http://127.0.0.1:8765/?map=lang-coi-xay`

---

## 2. Các quyết định đã chốt (KHÔNG đổi lại nếu người dùng không yêu cầu)

1. **Hướng đồ hoạ**: **Hướng A — 2D Vẽ Mềm (smooth cel-shaded chibi 2D)** đồng bộ với map Bãi Biển mới và luật trong `AGENTS.md`. Không làm pixel art nữa.
2. **KHÔNG dùng Spine 2D**: giữ kiến trúc rig 2D ghép mảnh nhẹ trong PixiJS 8 (`game/rig-mem.js`) — dễ mở rộng trang phục, chạy mượt trên điện thoại, không cần mua license hay tích hợp runtime Spine.
3. **Nguồn sinh ảnh mới**: dùng công cụ sinh ảnh tích hợp sẵn của agent (hoặc trình sinh ảnh tương đương) kèm chuẩn phong cách đồng bộ; không phụ thuộc OpenAI API key.
4. **Chuẩn mỹ thuật để nhân vật/vật phẩm "ăn rơ" 100% với map (tránh cảm giác dán đè)**:
   - Tỷ lệ chibi mập tròn ~1,7 đầu (`tiLeAnh = 94 / 360 ≈ 0.26111`, người cao ~94 đơn vị rig = 57 ô map, lưu trong atlas ~360 px để nét căng ở Retina / zoom 200%).
   - Viền nâu đậm ấm `#3F2E2B`, đồng đều độ dày (được gia cố tự động trong pipeline).
   - Bảng màu nắng ấm buổi sáng (LUT nắng ấm, tránh trắng tinh `#FFFFFF`), ánh sáng từ trên-trái xuống dưới-phải.
   - Bóng đất 2 lớp `multiply` (`game/canh.js`): bóng tiếp xúc (contact AO) đậm ngay dưới đế giày + bóng đổ chéo mềm cùng hướng bóng hải đăng/cây dừa trên Bãi Biển.
   - Không yếu tố đặc trưng quốc gia trên các asset mới theo `AGENTS.md`.
5. **Quy ước Git & QA (`AGENTS.md` mục 1 & 10)**:
   - Không thêm dòng `Co-authored-by` của AI trong commit message.
   - Không commit ảnh chụp kiểm tra tạm vào repo (lưu ảnh chụp QA ra thư mục ngoài repo, chỉ giữ ảnh duyệt chuẩn trong `*/xem/`).
   - Mọi thay đổi giao diện/đồ hoạ đều kiểm tra bằng trình duyệt thật (Chrome CDP với `Emulation.setDeviceMetricsOverride`) cả PC lẫn điện thoại ngang (`844x390 DPR 3`).

---

## 3. Những gì ĐÃ XONG & ĐÃ NGHIỆM THU trong Đợt 1 (`feat/huong-a-dot-1`)

### 3.1. Pipeline xử lý ảnh mềm chuẩn
- `cong-cu-chung/xu_ly_mem.py`: bộ hàm dùng chung cho mọi asset 2D vẽ mềm (`tach_nen_trang`, `khử_quang_vien`, `bo_cham_vun`, `lam_muot_mep`, `gia_co_vien`, `ap_lut_nang_am`, `thu_premul`, `cat_sat`, `kiem_tra_manh`).
- Đảm bảo mọi mảnh đưa vào atlas đều: không viền răng cưa, không quầng trắng, không chấm rác vụn, có premultiplied alpha khi thu nhỏ.

### 3.2. Nhân vật 2D mềm + Rig chuyển động + Bóng đất
- **Ảnh nguồn vẽ mới** (`nhan-vat/nguon/mem/`):
  - `nam-chuan-3-huong.jpg` (3 hướng: nam tóc ngắn, gile đỏ san hô, áo kem, quần jean lật gấu, dép da)
  - `nu-chuan-3-huong.jpg` (3 hướng: nữ tóc đuôi ngựa dây buộc san hô, váy yếm xanh trời, dép da)
  - `ao-khoac-3-huong.jpg` (3 hướng: tóc bob, áo khoác gió xanh ngọc kem, short kaki, giày thể thao)
  - `bieu-cam-6.jpg` (6 biểu cảm mắt có tròng nâu vàng + chấm sáng: `binh-thuong`, `vui`, `tap-trung`, `ngac-nhien`, `keo`, `buon`)
  - `non-4-mau.jpg` (4 nón tách rời 3 hướng: mũ rơm dải đỏ, mũ tai bèo rêu, mũ lưỡi trai xanh, mũ len mù tạt)
- **Script dựng rig**: `nhan-vat/cong-cu/dung_mem.py`
  - Xuất ra `nhan-vat/anh/mem/rig-mem.json`, `atlas-0.png`, `atlas-1.png` (tổng **392 mảnh**, **0 cảnh báo vụn**).
  - Xuất ảnh soát trực quan `nhan-vat/xem/soat-rig-mem.png` (5 bộ đồ × 3 hướng + 7 biểu cảm gồm cả `chop-mat`).
  - Hỗ trợ: 8 kiểu tóc, 22 áo/váy/khoác (3 phom + biến thể màu sạch), 9 quần (2 phom + biến thể), 8 dép/giày, 6 nón (có mặt nạ `tocHien` cắt gọn tóc lòi trên vành), 7 biểu cảm.
- **Runtime PixiJS 8 & Canvas2D GUI**:
  - `game/rig-mem.js`: lọc tuyến tính có mipmap (`scaleMode = 'linear'`, `autoGenerateMipmaps = true`), nhịp thở + nhún/co giãn khi đi + nghiêng đầu + lệch chân xa 3/4 hướng ngang + tư thế ngồi xe + 7 biểu cảm tự động theo pha câu (`cho` → `tap-trung`, `can` → `ngac-nhien`, `keo` → `keo`/`tap-trung`, `gioCa` → `vui`), hàm `anhMem()` vẽ chân dung/Tủ đồ/thẻ share sắc nét ở DPR 3.
  - `game/canh.js`: bóng đất 2 lớp `multiply` (`texBongMem`) và lộ `rigMem` ra `taoCanh()`.
  - `game/gui-man.js`: nối `anhMem()` cho avatar góc trái, Tủ đồ, thẻ share; lọc Tủ đồ theo các món đã có bản mềm khi `R.rigMem` bật; thêm đủ 7 biểu cảm.
  - `game/choi.js`: bật mặc định `MEM = true` (`body.mem-ui`) và hạ cánh vào `bai-bien` (`?mem=0` giữ bản pixel cũ); người câu giả mặc ngẫu nhiên các bộ mềm; mở sẵn bộ đồ mẫu + 2 thú cưng + 2 xe + 50k xu cho bản lưu mềm mới.

### 3.3. Thú cưng & Xe 2D mềm
- **Script dựng**: `vat-pham/cong-cu/dung_mem_vp.py` (trích từ lịch sử ảnh mềm `09b4d32~1`, xử lý qua `xu_ly_mem.py` ở chuẩn `K_MEM = 4 px/ô`).
- **Kết quả**:
  - 4 thú cưng mềm (`meo-muop`, `cho-vang`, `ga-con`, `vit-con` — 72 khung): `vat-pham/anh/thu-cung-mem/`
  - 8 xe mềm (`xe-dap`, `xe-cub`, `xe-dream`, `xe-may`, `xe-air-blade`, `xe-sh`, `vf3`, `sieu-xe` — 138 khung): `vat-pham/anh/xe-mem/`
  - Cập nhật 12 ảnh thẻ & bóng mượt trong `vat-pham/anh/the/` và `vat-pham/anh/the-bong/`, ảnh duyệt `vat-pham/xem/soat-thu-xe-mem.png`.
- **Runtime**: `game/thu-cung-canh.js` và `game/xe-ve.js` tự động nạp atlas mềm lọc tuyến tính có mipmap khi đang ở chế độ mềm.

### 3.4. Giao diện (GUI) & Icon 100% vẽ mềm
- **Script icon**: `gui/cong-cu/lam_icon.py` -> xuất đủ **57/57 icon 160×160 `.webp`** vào `gui/anh/icon/` + ảnh soát `gui/xem/xem-icon.png`.
- **CSS & cấu hình**:
  - `game/gui-mem.css` (bọc dưới `body.mem-ui`): thay 100% khung `border-image` pixel, `clip-path: var(--goc-px)`, `image-rendering: pixelated`, mũi tên `crispEdges` trên đầu người chơi, huy hiệu sao cấp độ sang khung gỗ/giấy kem bo tròn ấm, ruy băng đỏ mượt, nút tròn mượt, thanh lực mượt, cần đi cảm ứng mượt.
  - `game/du-lieu.js`: đưa đủ 57 icon vào `ICON_MIN`.
  - `game/gui-co.js`: dùng bóng viền chữ mượt khi `body.mem-ui`.
  - `index.html`: nạp `game/gui-mem.css` cuối cùng, đổi toàn bộ đường dẫn tĩnh `icon-px/*.png` sang `gui/anh/icon/*.webp`.

### 3.5. Kết quả nghiệm thu Chrome thật (CDP)
Đã kiểm tra toàn diện trên Chrome headless thật (cổng local đa luồng, `Emulation.setDeviceMetricsOverride`):
- PC `1568×712 DPR 1.25` (100% & zoom 200%), Tủ đồ, Xe máy mềm, Modal Cần câu, Pose giơ cá, Thẻ báo cá, Sổ cá, Rig Pose Matrix (`mem.html?k=2`) và Điện thoại ngang `844×390 DPR 3` (`?bo=nu`).
- **`xomCau.logLoi = []`**, không lỗi JS, không lỗi 4xx tài nguyên game.

---

## 4. Lệnh dựng lại từng phần khi chỉnh sửa asset

Yêu cầu Python 3.10+ có: `pillow`, `opencv-python`, `numpy`, `scipy` (và `websocket-client` nếu chạy script QA Chrome CDP).

```bash
# 1. Dựng lại atlas nhân vật mềm (392 mảnh + rig-mem.json + soat-rig-mem.png)
python nhan-vat/cong-cu/dung_mem.py

# 2. Dựng lại 4 thú cưng mềm + 8 xe mềm + 12 ảnh thẻ mượt
python vat-pham/cong-cu/dung_mem_vp.py

# 3. Dựng lại đủ 57 icon GUI 160x160 .webp
python gui/cong-cu/lam_icon.py

# 4. Kiểm tra cú pháp JS nhanh
node --check game/rig-mem.js game/canh.js game/choi.js game/gui-man.js game/gui-co.js game/du-lieu.js game/xe-ve.js game/thu-cung-canh.js
```

---

## 5. Kế hoạch làm tiếp ở máy nhà (Đợt 2 & Đợt 3)

### Đợt 2 — Nội dung & Đồ hoạ sống động cho Thế giới Mềm (Ưu tiên tiếp theo)
1. **Sinh vật & Cá 2D mềm cho Bãi Biển + Sổ cá**:
   - Hiện `sinh-vat/anh/bong/` (bóng cá chưa mở trong Sổ cá) vẫn là ảnh pixel độ phân giải thấp từ bản cũ, còn Bãi Biển chưa có bộ cá biển riêng (`tai-lieu/quy-trinh-agent/trang-thai.md`).
   - Sinh bộ cá biển 2D vẽ mềm (viền `#3F2E2B`, đồng bộ ánh sáng ấm, xuất ảnh thẻ mượt + ảnh giơ tay `sinh-vat/anh/canh/` + ảnh bóng mượt `sinh-vat/anh/bong/`) và gắn bảng loài cho `bai-bien`.
2. **NPC & Đời sống cho Bãi Biển (và Làng Cối Xay Nước)**:
   - Bãi Biển hiện có người câu giả + thú cưng nhưng chưa đặt NPC đứng quán/hải đăng/thu mua cá.
   - Thiết kế bộ NPC mềm dùng chính `rig-mem.js` (thêm vài món đồ/tóc/râu đặc trưng vào `dung_mem.py` như tóc bạc, áo ngư dân, tạp dề quán nước biển, mũ thuyền trưởng) và khai báo điểm đứng + thoại + shop trong `npc/du-lieu.json` & map `bai-bien`.
3. **Bổ sung thêm phom trang phục mềm còn thiếu trong Tủ đồ**:
   - Hiện Tủ đồ mềm đã lọc chỉ hiển thị các món đã có bản mềm (khoảng ~50 món từ 3 phom gốc + 6 nón + 8 tóc).
   - Có thể vẽ thêm 1–2 sheet 3 hướng nữa nếu muốn đa dạng thêm (ví dụ: đồ đi biển/áo sơ mi hoa mở cúc, váy dài/áo choàng, thêm 4 nón như mũ cao bồi/mũ bảo hiểm/vương miện/băng đô).
4. **Hiệu ứng mặt nước, phao, bọt sóng & màn tải mềm**:
   - Màn tải hiện tại (`gui/anh/man-tai/nen.png`, `logo.png`) vẫn dùng ảnh pixel của bản cũ -> vẽ lại nền màn tải + logo 2D vẽ mềm cho đồng bộ ngay từ giây đầu vào game.
   - Làm mượt bóng nước/gợn sóng lúc cá cắn & hiệu ứng bắt được cá Hiếm/Thần Thoại.

### Đợt 3 — Mở rộng Map, Chơi chung & Phát hành lên `main` / Vercel
1. Hoàn thiện chuỗi chuyển map giữa các map mềm (`bai-bien`, `lang-coi-xay`, mở rộng map tiếp theo) và màn xe buýt mềm.
2. Kiểm tra lại luồng người mới (`mo-dau.js`), tạo nhân vật (cả Nam/Nữ/Tủ đồ mềm), mua bán, nhiệm vụ ngày, nhà riêng (`?nha=1`), chơi chung (Supabase / Cloudflare Durable Objects theo ghi chú ở `tai-lieu/quy-trinh-agent/trang-thai.md`).
3. Khi người dùng duyệt xong toàn bộ trên nhánh mềm: gộp vào `main`, kiểm tra bản production và deploy lên `khetnuttc.vercel.app`.

---

## 6. Prompt mẫu để paste cho AI Agent ở máy nhà làm tiếp ngay

> Đọc `AGENTS.md`, `HANDOFF.md` và `tai-lieu/quy-trinh-agent/trang-thai.md` trên nhánh `feat/huong-a-dot-1`. Toàn bộ Đợt 1 Hướng A (2D Vẽ Mềm không Spine: nhân vật, thú cưng, xe, GUI và 57 icon) đã xong. Giờ hãy tiếp tục **Đợt 2** theo lộ trình trong `HANDOFF.md` (hoặc mục tao chỉ định: ...). Luôn giữ đúng chuẩn phong cách `#3F2E2B` / `xu_ly_mem.py`, không dùng Spine, không commit ảnh QA tạm vào repo, và tự kiểm chứng bằng Chrome thật trước khi báo xong.
