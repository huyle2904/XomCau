# Bộ khởi động OMP + Orca cho Xóm Câu

Thư mục này giúp tiếp tục làm Xóm Câu trên máy khác với đúng cách làm cũ.
Một terminal omp chính (main) nhận yêu cầu của bạn, chia việc cho các terminal omp con trong Orca, kiểm kết quả rồi báo lại.

| File | Dùng để làm gì |
| --- | --- |
| `README.md` | Cài đặt máy mới và mở phiên làm việc (file này). |
| `prompt-main.md` | Prompt dán vào terminal omp chính ở đầu mỗi phiên. |
| `vai-tro-terminal-con.md` | Vai trò, phạm vi file của 3 terminal con; main gửi cho từng terminal khi tạo. |
| `mau-giao-viec.md` | Mẫu đặc tả giao việc và bộ lệnh Orca đã dùng, kèm các lỗi đã gặp. |
| `trang-thai.md` | Đã làm gì, đang chờ bạn chốt gì, bước tiếp theo. Main cập nhật cuối mỗi phiên. |
| `omp-global/` | Bản sao cấu hình omp dùng chung của máy cũ (luật chung, agent designer). |

## 1. Cài đặt máy mới (một lần)

1. Cài Git, Python 3.12 trở lên, Node.js (cho `npx`).
2. Cài thư viện Python cho các script trong `src/` (perfect-pixel, unfake: bắt đúng lưới cho ảnh AI vẽ thẳng pixel, đang thử):
   ```
   pip install pillow numpy scipy "perfect-pixel[opencv]" unfake
   ```
3. Cài omp (máy cũ dùng omp 18.4.6) và Orca (máy cũ dùng Orca 1.4.216), đăng nhập các nhà cung cấp model như máy cũ.
4. Chép luật chung và agent designer vào thư mục cấu hình omp của người dùng:
   - `omp-global/luat-chung-omp.md` thành `~/.omp/agent/AGENTS.md` (Windows: `C:\Users\<tên>\.omp\agent\AGENTS.md`).
   - `omp-global/agent-designer.md` thành `~/.omp/agent/agents/designer.md`.
5. Cài skill điều phối của Orca cho omp:
   ```
   npx skills add stablyai/orca
   ```
   Chọn ít nhất `orca-cli` và `orchestration` (máy cũ còn có `computer-use`).
   Skill nằm ở `~/.agents/skills/`.
6. Bật sinh ảnh trong omp (các terminal vẽ cần để sinh sheet AI): trong `~/.omp/agent/config.yml` có
   ```
   generate_image:
     enabled: true
   modelRoles:
     image: openai-codex/gpt-image-2
   ```
   Máy cũ còn đặt `browser.headless: true` để main kiểm trang bằng trình duyệt ẩn.
   Model cho các vai trò khác đặt theo tài khoản của bạn trên máy mới.
7. Orca tự cài extension báo trạng thái agent (`~/.omp/agent/extensions/orca-agent-status.ts`) khi chạy omp trong Orca, không cần chép tay.
8. Cài skill Meowa (vẽ pixel bằng API của meowa.ai, đang thử để làm ảnh pixel đẹp hơn):
   ```
   git clone --depth 1 https://github.com/Meowa-AI/meowa-skills.git
   ```
   Chép cả thư mục `meowa-skills/skills/game-assets/` thành `~/.agents/skills/game-assets/`, rồi `pip install requests`.
   Tạo key ở https://meowa.ai/#/api-keys, ghi một dòng `MEOWART_API_KEY="ma_live_..."` vào file `~/.agents/skills/game-assets/.env` (runner đọc file này dù chạy ở thư mục nào; không dán key vào chat, không để key trong repo).
   Kiểm: `python ~/.agents/skills/game-assets/meowart_api.py credits-balance` trả về số dư là xong.

## 2. Lấy mã nguồn

```
git clone https://github.com/huyle2904/XomCau.git xom-cau-demo
```

Mở thư mục `xom-cau-demo` trong Orca (hoặc thư mục cha của nó, như máy cũ dùng `D:\Folder2`).

## 3. Mở một phiên làm việc

1. Chạy server tĩnh từ gốc repo (giữ chạy suốt phiên):
   ```
   python -m http.server 8765 --bind 127.0.0.1
   ```
2. Trang xem thử:
   - `http://127.0.0.1:8765/src/man-hinh/16-nhan-vat-ghep-manh.html`: nhân vật, tủ đồ, câu thử.
   - `http://127.0.0.1:8765/src/man-hinh/21-gui-xem-truoc.html` (thêm `?man=<màn>`): GUI.
   - `http://127.0.0.1:8765/src/man-hinh/22-map-chay-thu.html` (thêm `?fps=1`, `?map=`, `?tay=1`, phím G bật lớp gỡ lỗi): map chạy thử.
   - `http://127.0.0.1:8765/src/man-hinh/23-sinh-vat-xem.html`: duyệt sinh vật mới theo đợt (độ hiếm, map, giá đề xuất).
   - `http://127.0.0.1:8765/index.html`: trang tổng hợp.
3. Trong Orca mở một terminal, chạy `omp`, dán toàn bộ khối prompt trong `prompt-main.md`.
4. Main tự đọc `trang-thai.md`, tạo Run điều phối, tạo 3 terminal con, rồi báo bạn đang ở bước nào và hỏi việc tiếp theo.

## 4. Kết thúc phiên

- Bảo main cập nhật `07-quy-trinh-agent/trang-thai.md`.
- Main chỉ commit, push khi bạn bảo; commit không ghi tên agent làm đồng tác giả.
