# Bộ khởi động OMP + Orca cho Xóm Câu

Thư mục này giúp tiếp tục làm Xóm Câu trên máy khác với đúng cách làm cũ.
Một terminal omp chính (main) nhận yêu cầu của bạn, chia việc cho các terminal omp con trong Orca, kiểm kết quả rồi báo lại.

| File | Dùng để làm gì |
| --- | --- |
| `README.md` | Cài đặt máy mới và mở phiên làm việc (file này). |
| `prompt-main.md` | Prompt dán vào terminal omp chính ở đầu mỗi phiên. |
| `vai-tro-terminal-con.md` | Vai trò, phạm vi file của 4 terminal con; main gửi cho từng terminal khi tạo. |
| `mau-giao-viec.md` | Mẫu đặc tả giao việc và bộ lệnh Orca đã dùng, kèm các lỗi đã gặp. |
| `trang-thai.md` | Đã làm gì, đang chờ bạn chốt gì, bước tiếp theo. Main cập nhật cuối mỗi phiên. |
| `omp-global/` | Bản sao cấu hình omp dùng chung của máy cũ (luật chung, agent designer). |

## 1. Cài đặt máy mới (một lần)

1. Cài Git, Python 3.12 trở lên, Node.js (cho `npx`).
2. Cài thư viện Python cho các script dựng (perfect-pixel chỉ còn dùng cho script dựng bản pixel cũ đang chạy):
   ```
   pip install pillow numpy scipy "perfect-pixel[opencv]"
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
8. Tuỳ chọn, không cần cho kiểu vẽ mềm: skill Meowa (vẽ pixel bằng API của meowa.ai, từng thử cho bản pixel cũ):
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
2. Link chạy thử: bảng ở `README.md` gốc repo (game ở `http://127.0.0.1:8765/`).
3. Trong Orca mở một terminal, chạy `omp`, dán toàn bộ khối prompt trong `prompt-main.md`.
4. Main tự đọc `trang-thai.md`, tạo Run điều phối, tạo 4 terminal con, rồi báo bạn đang ở bước nào và hỏi việc tiếp theo.

## 4. Kết thúc phiên

- Bảo main cập nhật `tai-lieu/quy-trinh-agent/trang-thai.md`.
- Main chỉ commit, push khi bạn bảo; commit không ghi tên agent làm đồng tác giả.
