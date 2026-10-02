# Chơi chung

Chơi nhiều người thật qua Supabase Realtime: mỗi map nhiều phòng, vào phòng còn chỗ, link mời vào đúng phòng, thấy nhau đi lại, câu, giơ cá, chat, biểu cảm, bấm vào người khác xem thẻ.
Mất mạng hoặc Supabase lỗi thì game chơi một mình như cũ (chip "Ngoại tuyến") và tự nối lại.
Thiết kế chơi nhiều người: `tai-lieu/thiet-ke/thiet-ke-game.md` mục 5; nghiên cứu giới hạn, giá, an toàn chat: `tai-lieu/tham-khao/choi-nhieu-nguoi/bao-cao.md`.

## Có gì ở đâu

| Đường | Việc |
| --- | --- |
| `choi-chung/du-lieu.json` | Mọi số của chơi chung: máy chủ (url, khoá publishable), phòng, ngân sách tin, chat, 6 biểu cảm, danh sách từ cấm. |
| `game/mang.js` | Đường truyền và giao thức: đăng nhập ẩn danh, xếp phòng, kênh Realtime, presence, gửi theo ngân sách, nối lại. Không đụng tới cảnh hay GUI. |
| `game/choi-chung.js` | Nối mạng vào game: người chơi khác trên cảnh, diễn lại bước câu và cá giơ tay, chat, biểu cảm, thẻ người, chip phòng, các phòng trong Bản đồ, bớt người câu giả. |
| `game/loc-chat.js` | Lọc từ tục tiếng Việt, chặn link, số điện thoại, lời rủ ra ngoài (dùng cho chat và tên người khác). |
| `game/choi-chung.css` | Chip phòng, nút và bảng biểu cảm, bóng biểu cảm trên cảnh, thẻ người khác, danh sách phòng trong Bản đồ. |
| `game/vendor/supabase-js-2.117.2.min.js` | supabase-js 2.117.2 một file ES module (cách dựng ở mục Máy chủ). |
| `gui/anh/icon-px/bc-*.png` | 6 icon biểu cảm pixel (nguồn `gui/nguon/sheet-bieu-cam.webp`, dựng bằng `gui/cong-cu/lam_icon_px.py`). |
| `supabase/migrations/` | Bảng chỗ ngồi, hàm xếp phòng, quyền vào kênh (RLS), việc dọn định kỳ. |

## Kiến trúc và vì sao

- Đường truyền: Supabase Realtime, mỗi phòng một kênh private `phong:<khu>:<map>:<số>`.
  Supabase đã có sẵn (project `xom-cau`, Singapore), game vẫn là file tĩnh trên Vercel, không thêm máy chủ phải vận hành.
  Nghiên cứu khuyên Cloudflare Durable Objects khi lớn (Supabase tính tiền từng tin nhận); main chốt đợt này chỉ dùng Supabase, nên `mang.js` tách riêng đường truyền để sau này đổi chỉ sửa một file.
- Xác thực: đăng nhập ẩn danh của Supabase Auth (phiên lưu `localStorage`, khoá `xom-cau:phien-mang`) cộng Realtime Authorization (RLS trên `realtime.messages`), project tắt kênh công khai (`private_only`).
  Lý do: với kênh công khai, ai có khoá publishable cũng vào và gửi tin vào mọi phòng; với kênh private, chỉ người đang giữ chỗ trong đúng phòng đó mới vào, nhận, gửi được, và sức chứa giữ ở máy chủ.
  Giá phải trả: một lần gọi Auth lúc vào lần đầu; mỗi IP tạo tối đa 100 người dùng ẩn danh mới mỗi giờ (đã nâng từ 30 vì mạng 4G Việt Nam dùng chung IP); `auth.users` tăng dần (dọn sau 30 ngày không dùng).
  Chưa có CAPTCHA (Turnstile cần tài khoản Cloudflare): người xấu vẫn tạo được người dùng ẩn danh và xả tin trong phòng mình đang ngồi (RLS chỉ kiểm lúc vào kênh, không kiểm từng tin).
- Chỗ ngồi: bảng `cho_ngoi` (một dòng mỗi tab đang chơi), hàm `vao_phong` xếp phòng trong khoá của map nên hai người cùng vào không vượt sức chứa; tab gọi `giu_cho` mỗi 45 giây, chỗ không được giữ thì hết hạn sau 150 giây.
  Danh sách phòng trong Bản đồ đọc từ `ds_phong` (một lần gọi), không phải vào thử từng kênh.
- Ai đang trong phòng: Presence của kênh (tên, danh hiệu, cấp, bộ đồ, cần, cá đẹp nhất, chỗ đứng gần nhất); track lại chỉ khi hồ sơ đổi, tối đa một lần mỗi 8 giây (Supabase cho 5 lần mỗi 30 giây).
- Đi lại, câu cá, chat, biểu cảm: Broadcast (`self: false`, `ack: false`), gửi ý định và trạng thái mới nhất, không gửi mỗi khung.
- `khu`: `that` cho game thật, `thu` cho máy làm game (127.0.0.1, localhost) để người thử không lẫn vào phòng người chơi thật; `?khu=that` ở máy làm game để vào phòng thật.

## Giao thức

Mọi tin kèm `i` là phiên của người gửi (10 đến 16 ký tự, khoá presence); toạ độ là đơn vị của map (ô trên map lưới ô), làm tròn.

| Tin | Khi nào | Nội dung |
| --- | --- | --- |
| presence | vào phòng; hồ sơ đổi (đồ, danh hiệu, cấp, cá đẹp nhất, chỗ đứng mới khi dừng 2 giây ở chỗ cách chỗ cũ trên 40 ô) | `ten`, `dh`, `cap`, `tp` (bộ đồ), `mat`, `can` (id cần hoặc skin), `ca` ([id, cm]), `x`, `y`, `h` (hướng), `v` |
| `tt` | trạng thái công khai đổi, khi tới lượt (gộp mọi lần đổi giữa hai lượt) | `x`, `y` (đích đi tới: điểm cuối đường A* khi bấm đất; đi bằng phím thì điểm đón trước 1 giây theo vận tốc), `h`, `b` (bước câu), `p` ([x, y] điểm phao), `c`, `cm`, `n` (con cá vừa câu và số thứ tự) |
| `chat` | gửi chat (đã lọc ở máy gửi) | `t` (tối đa 80 ký tự) |
| `bc` | bấm biểu cảm | `e` (id biểu cảm), `toi` (phiên người được vẫy tay, có thể không có) |

- Bước câu lấy từ móc đổi bước của vòng câu (`xomCau.ngheCau`, hợp đồng `moc.khiDoiBuoc`): `quang`, `cho`, `can`, `keo`, `len`, `khoe`, `dut`, `song`, `khong`.
- Phía nhận dùng lại code của game: tìm đường A* của map, đi đúng tốc độ người chơi (chậm hơn 1,2 giây thì đi nhanh 1,5 lần để đuổi kịp), cách xa quá thì đặt thẳng; phao bay, nhấp nhô, bị kéo vào bờ như người câu giả; số thứ tự cá tăng thì cá bay lên đầu, giơ khoe, chữ bay, bảng tin (loại `nguoiThat`), cá Quý trở lên đọc loa.
- Tin tới mất hay trễ không làm lệch: mỗi `tt` là trạng thái đầy đủ, tin sau sửa tin trước; người vào sau thấy đúng chỗ nhờ chỗ đứng trong presence.

## Ngân sách tin và giới hạn gói Free

Supabase đếm mỗi tin gửi trong phòng N người là N sự kiện (1 gửi + N - 1 nhận); gói Free cho 100 sự kiện mỗi giây cả project (trung bình trượt 1 phút), 20 lần presence mỗi giây, 200 kết nối, 2 triệu sự kiện mỗi tháng.

- Mỗi người gửi tối đa `nganSach.suKienMoiPhutMotPhong / N²` tin mỗi phút, kẹp trong 4 tới 30, dồn tối đa 3 tin (`mang.js`, token bucket); trạng thái chờ lượt, chỉ tin mới nhất được gửi.
- Chat, biểu cảm và lúc vừa câu được cá được nợ tối đa 3 tin để không bị chậm; chat còn bị giới hạn riêng 1 câu mỗi 2 giây, 3 câu mỗi 10 giây, không lặp câu trong 30 giây.
- Đo thật (2 phút 14 giây chơi dồn: 8 vòng câu, đi bằng phím liên tục, biểu cảm mỗi vòng, phòng 2 người): người chơi gửi 65 tin (54 `tt`, 8 `bc`, 3 lần presence), khoảng 28 tin mỗi phút, sát trần 30 (bộ đếm còn 1,85 tin); máy kia nhận đủ mọi `tt` và `bc`.

| Phòng | Tin gửi mỗi người mỗi phút (trần) | Sự kiện mỗi phút cả phòng khi mọi người chơi dồn | Phòng đầy chạy song song trên Free (100 sự kiện/giây) |
| --- | --- | --- | --- |
| 8 người (đang dùng) | 23,4 trạng thái + chat, presence | khoảng 1.500 trạng thái + 64 chat + 128 presence, khoảng 1.700 (28/giây) | 3 phòng (24 người) còn dư; 4 phòng chạm trần |
| 4 người | 30 | 480 trạng thái, khoảng 560 tất cả (9/giây) | khoảng 10 phòng |
| 25 người (nếu nâng `sucChua`) | 4 (sàn) | 2.500 trạng thái (42/giây) | 2 phòng; mỗi người chỉ cập nhật 15 giây một lần, đi lại giật |

- Quota 2 triệu sự kiện mỗi tháng: khoảng 19 giờ một phòng 8 người chơi dồn liên tục, hoặc khoảng 160 giờ một phòng 3 người chơi bình thường (khoảng 20 tin mỗi người mỗi phút).
- Vượt 100 sự kiện mỗi giây thì Supabase đóng kênh (`tenant_events`), supabase-js tự vào lại khi lưu lượng hạ; game coi như rớt mạng rồi nối lại.
- Muốn phòng to hơn hoặc nhiều người hơn: gói Pro (500 sự kiện/giây, 5 triệu tin mỗi tháng rồi 2,5 đô mỗi triệu) và nâng `suKienMoiPhutMotPhong`; lớn hơn nữa thì chuyển đường truyền sang Durable Objects (báo cáo nghiên cứu mục 2).

## Phòng

- Sức chứa `phong.sucChua` (8), chỗ mềm `phong.choMem` (2, chỉ cho link mời của bạn), tỉ lệ trống tối thiểu `phong.trongToiThieu` (0,25).
- Xếp phòng khi vào map (luật thiết kế mục 5, hàm `vao_phong`): phòng trong link mời nếu còn chỗ (tính cả chỗ mềm); giữ số phòng ở map trước nếu còn chỗ; phòng đông nhất còn ít nhất 25% chỗ trống; không có thì mở phòng mới (số nhỏ nhất chưa có ai).
- Link mời `?phong=<map>-<số>` (ví dụ `?phong=ben-ong-ba-2`) mở thẳng map đó và vào đúng phòng; phòng đầy thì vào phòng khác và báo.
- Chip "Phòng 2 · 3/8" cạnh chip map (bấm mở Bản đồ); "Đang nối..." khi đang vào phòng; "Ngoại tuyến" khi không nối được.
- Bản đồ: thẻ map đang đứng có danh sách phòng (số người, đầy), nút "Phòng N mới" và "Chép link mời bạn vào phòng này"; bấm phòng khác là đổi phòng ngay, không tải lại map.
- Tab ẩn quá `phong.roiKhiAnPhut` (5 phút) thì nhả chỗ; hiện lại thì vào lại đúng phòng cũ nếu còn chỗ.
- Đóng tab: nhả chỗ bằng `fetch` keepalive; người khác thấy rời phòng sau khoảng 2 giây.

## Người chơi khác, người câu giả

- Vẽ như người câu giả: rig mềm, bộ đồ (`canh.tenTrangPhuc` lọc id lạ về đồ mặc định), cần hoặc skin (`kieuCanHopLe`), tên kiểu người thật luôn hiện (người câu giả chỉ hiện tên khi lại gần), hiện dần và mờ dần 0,4 giây khi vào, rời.
- Không chặn đường (đi lại như người đi dạo); chỗ người khác đứng bị người câu giả của máy mình chặn thì đi thẳng tới.
- Bấm vào người khác: thẻ nhỏ (đầu nhân vật, tên, danh hiệu, cấp, cá đẹp nhất theo bậc hiếm rồi cm) và nút "Vẫy tay chào" (người được vẫy thấy "X vẫy tay chào bạn!").
- Người câu giả không bao giờ chat; mỗi người thật trong phòng thay một người câu giả (ẩn người giả xa mình nhất trước, người ẩn không chặn đường: `M.datAn` dựng lại va chạm); người thật rời thì người giả hiện lại.

## Chat và biểu cảm

- Ô chat sẵn có (Enter trên máy tính, nút chat trên điện thoại), tối đa 80 ký tự, ký tự lặp quá 4 lần thì gộp còn 4.
- Lọc (`loc-chat.js`, danh sách ở `tuCam`): so theo từ nguyên vẹn hoặc cụm liền nhau, không so chuỗi con (để "lon bia", "chim cu", "cá đù" không bị che); `coDau` so trên bản còn dấu, `khongDau` so trên bản bỏ dấu (đ thành d, chữ số giống chữ thành chữ), chữ cái lẻ liền nhau (đ.ị.t) được ghép; dính thì che bằng `***`.
- Link, tên miền, chuỗi 9 chữ số trở lên, từ rủ ra ngoài (`chanTu`: zalo, inbox...) thì không gửi và báo lý do.
- Máy nhận lọc lại (không tin máy gửi) rồi hiện bóng nói trên đầu và dòng ở bảng tin.
- 6 biểu cảm (`bieuCam`): vẫy tay, cười, thả tim, wow, buồn, khoe cá (hiện ảnh thẻ cá đẹp nhất của người đó); nút ô gỗ ở góc dưới trái (máy tính: dưới cùng, bảng tin dời sang phải; điện thoại: trên nút chat), bảng 6 ô (máy tính 6 cột có số phím, điện thoại 3 x 2), phím 1 tới 6; bóng pixel cạnh đầu 3 giây; tối đa một biểu cảm mỗi 1,5 giây.

## Dữ liệu (`du-lieu.json`)

| Khoá | Nghĩa |
| --- | --- |
| `mayChu.url`, `mayChu.khoa` | URL project và khoá publishable (được phép nằm trong code client); bí mật (mật khẩu CSDL, token quản trị) không bao giờ vào repo. |
| `phong` | `sucChua`, `choMem`, `trongToiThieu`, `giuChoGiay` (giữ chỗ mỗi bao lâu), `roiKhiAnPhut`. |
| `nganSach` | `suKienMoiPhutMotPhong`, `guiToiDaMoiPhut`, `guiToiThieuMoiPhut`, `donToiDa` (tin dồn và tin được nợ), `hoSoCachGiay` (presence). |
| `chat` | `dai`, `cachGiay`, `toiDaMuoiGiay`, `trungGiay`, `lapKyTuToiDa`. |
| `bieuCam`, `bieuCamCachGiay`, `bieuCamHienGiay` | Danh sách biểu cảm (id, tên, icon), thứ tự là phím 1 tới 6. |
| `tuCam` | `coDau`, `khongDau`, `chanTu` (mục Chat). |

## Máy chủ (`supabase/`)

- Migration: `supabase/migrations/20261002120000_phong_choi.sql` (bảng `cho_ngoi`, hàm `vao_phong`, `giu_cho`, `roi_phong`, `ds_phong`, `co_cho_trong_kenh`, hai policy trên `realtime.messages`), `20261002130000_don_dep_choi_chung.sql` (pg_cron mỗi ngày 03:17 giờ Việt Nam: xoá chỗ hết hạn, người dùng ẩn danh không dùng quá 30 ngày).
- Đẩy migration: `npx supabase@latest link --project-ref ydsochspzftcoofghezz` rồi `npx supabase@latest db push --linked` (mật khẩu CSDL qua biến `SUPABASE_DB_PASSWORD`, đọc từ file ngoài repo).
- Cấu hình project đặt qua Management API (`PATCH /v1/projects/<ref>/config/auth` và `/config/realtime`, token của Supabase CLI), không có trong migration:
  - Auth: `external_anonymous_users_enabled = true`, `rate_limit_anonymous_users = 100`.
  - Realtime: `private_only = true` (tắt "Allow public access").
- Thêm Turnstile sau: tạo site key ở Cloudflare, bật `security_captcha_enabled`, `security_captcha_provider = turnstile`, `security_captcha_secret`, rồi truyền `captchaToken` vào `signInAnonymously` ở `mang.js`.
- Dựng lại supabase-js: ngoài repo `npm i @supabase/supabase-js@2.117.2 esbuild`, tạo `vao.js` chứa `export { createClient } from '@supabase/supabase-js';`, chạy `npx esbuild vao.js --bundle --format=esm --minify --target=es2020 --platform=browser --legal-comments=none --outfile=out.js`, chép thành `game/vendor/supabase-js-<phiên bản>.min.js` kèm dòng chú thích đầu file, sửa tên file trong `mang.js`.
  Cỡ: 217 KB, 58 KB gzip; chỉ nạp (import động) khi người chơi vào game, không chặn màn chào.

## Tham số thử

| Tham số | Tác dụng |
| --- | --- |
| `?mang=0` | Tắt chơi chung (chơi một mình, chip "Ngoại tuyến"). |
| `?phong=<map>-<số>` | Link mời. |
| `?sucChua=N` | Chỉ ở máy làm game: sức chứa phòng N để thử phòng đầy. |
| `?khu=that` | Chỉ ở máy làm game: vào phòng của game thật thay vì phòng thử. |

- `xomCau.choiChung`: `nguoiThat()` (người khác đang vẽ: phiên, tên, chỗ, bước câu, cá), `bieuCam(id)`, `doiPhong(số)`, `mang.thongKe()` (tin đã gửi, nhận, tốc độ đang được phép, token), `mang.phong`, `mang.ketNoi`.
- Thử nhiều người trên một máy: mỗi người một origin (mỗi origin một `localStorage`, một bản lưu và một phiên ẩn danh), ví dụ `http://127.0.0.1:8791`, `http://127.0.0.1:8792`, `http://localhost:8791` chạy `python -m http.server <cổng> --bind 127.0.0.1` ở gốc repo.
- Người mới chưa có cần (chuỗi người mới của Ông Ba), muốn thử câu ngay: `xomCau.S.canCo.add(xomCau.S.can)`.

## Cách đã thử (02/10, trình duyệt không giao diện, 2 tới 4 tab trên project thật)

- Hai người cùng phòng thấy nhau, đi bằng bấm đất (người nhận chậm khoảng 0,2 giây), câu đủ vòng (quăng, chờ có phao, kéo, cá rác bay lên đầu, giơ khoe), chat (bóng nói và bảng tin), biểu cảm, bấm xem thẻ, vẫy tay qua thẻ.
- Đổi phòng trong Bản đồ: người kia thấy rời, người câu giả hiện lại đủ 4; link mời `?phong=ben-ong-ba-2` vào đúng phòng 2 ("Vào Phòng 2 cùng bạn rồi đó!"); `?sucChua=2`: link mời dùng chỗ mềm, đổi tay sang phòng đầy thì ở lại và báo "Phòng 2 vừa đầy".
- Sang map Phố Cầu Son giữ số phòng 2, người ở Bến Ông Ba thấy rời.
- Rút mạng một tab (giả lập offline): tab đó chip "Ngoại tuyến" và báo một lần, vẫn chơi một mình; tab kia thấy người đó rời sau 64 giây (máy chủ chờ hết heartbeat); có mạng lại thì tự vào lại đúng phòng sau 10 giây. Đóng tab thì người kia thấy rời sau 2 giây.
- Chặn hẳn Supabase: chip "Ngoại tuyến", thử lại sau 5, 10, 20 giây, `xomCau.logLoi` rỗng; `?mang=0` chơi một mình, chat chỉ hiện ở máy mình.
- Điện thoại ngang 844x390 DPR 3: chip phòng cạnh chip map, nút biểu cảm trên nút chat, bảng biểu cảm 3 x 2, thẻ người, danh sách phòng trong Bản đồ.

## Chỗ còn yếu

- Rớt mạng không báo (tắt sóng, mất Wi-Fi): người khác vẫn thấy người đó đứng yên khoảng 60 giây rồi mới thấy rời (Supabase chỉ biết khi hết heartbeat).
- Không có giới hạn tốc độ ở máy chủ: RLS chỉ kiểm lúc vào kênh, client sửa code có thể xả tin trong phòng mình đang giữ chỗ (tới khi Supabase đóng kênh vì vượt 100 sự kiện mỗi giây của cả project); chưa có Turnstile, chưa có báo cáo, chặn, tắt tiếng (báo cáo nghiên cứu mục 4).
- Tên, danh hiệu, cá đẹp nhất do máy gửi tự khai, chưa kiểm ở máy chủ (cá có thể giả); tiến trình vẫn lưu `localStorage`, chưa theo tài khoản.
- Phòng 8 người vừa gói Free; phòng 25 người theo thiết kế cũ sẽ cập nhật thưa (mục Ngân sách).
- Người khác không né nhau và không né người chơi; chỗ đứng câu của họ có thể trùng chỗ người câu giả của máy mình (họ đứng chồng lên).
- Một trình duyệt mở nhiều tab là nhiều người cùng tên (mỗi tab một phiên); tối đa 4 chỗ mỗi người dùng ẩn danh.
- Thẻ người chưa có "kết bạn"; chưa có thi câu trong phòng, bảng xếp hạng ngày.
- Chưa thử trên điện thoại thật, mạng 4G thật.
