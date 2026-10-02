# Chơi chung

Chơi nhiều người thật qua Supabase Realtime: mỗi map nhiều phòng, vào phòng còn chỗ, link mời vào đúng phòng, thấy nhau đi lại, câu, giơ cá, chat, biểu cảm, bấm vào người khác xem thẻ.
Trên đó có sự kiện theo map (lịch theo giờ thật, chung cho mọi người), Thi câu Hồ Son trong phòng và bảng cá to nhất hôm nay theo map.
Mất mạng hoặc Supabase lỗi thì game chơi một mình như cũ (chip "Ngoại tuyến") và tự nối lại; sự kiện vẫn chạy theo giờ máy, thi câu với người câu giả.
Thiết kế chơi nhiều người: `tai-lieu/thiet-ke/thiet-ke-game.md` mục 5; nghiên cứu giới hạn, giá, an toàn chat: `tai-lieu/tham-khao/choi-nhieu-nguoi/bao-cao.md`.

## Có gì ở đâu

| Đường | Việc |
| --- | --- |
| `choi-chung/du-lieu.json` | Mọi số của chơi chung: máy chủ (url, khoá publishable), phòng, ngân sách tin, chat, 6 biểu cảm, danh sách từ cấm, lịch và hiệu ứng sự kiện theo map (`suKien`). |
| `game/mang.js` | Đường truyền và giao thức: đăng nhập ẩn danh, xếp phòng, kênh Realtime, presence, gửi theo ngân sách, nối lại. Không đụng tới cảnh hay GUI. |
| `game/choi-chung.js` | Nối mạng vào game: người chơi khác trên cảnh, diễn lại bước câu và cá giơ tay, chat, biểu cảm, thẻ người, chip phòng, các phòng trong Bản đồ, bớt người câu giả. |
| `game/loc-chat.js` | Lọc từ tục tiếng Việt, chặn link, số điện thoại, lời rủ ra ngoài (dùng cho chat và tên người khác). |
| `game/choi-chung.css` | Chip phòng, nút và bảng biểu cảm, bóng biểu cảm trên cảnh, thẻ người khác, danh sách phòng trong Bản đồ, chip sự kiện, bảng thi câu, thẻ Cá to hôm nay. |
| `game/su-kien.js` | Sự kiện theo map: giờ chung (giờ máy chủ), lịch, hiệu ứng lên cá, chip đếm ngược, loa, Thi câu Hồ Son (điểm qua kênh phòng, chốt bảng, thưởng). |
| `game/ca-to.js` | Cá to nhất hôm nay: ghi kỷ lục của mình lên máy chủ, vẽ thẻ "Cá to hôm nay" trong Hồ sơ. |
| `choi-chung/cong-cu/dong_bo_loai_ca.py` | Chép loài và cỡ cm từ `sinh-vat/du-lieu.json` vào bảng `loai_ca` của máy chủ (bảng cá to dùng để kiểm cá). |
| `game/vendor/supabase-js-2.117.2.min.js` | supabase-js 2.117.2 một file ES module (cách dựng ở mục Máy chủ). |
| `gui/anh/icon-px/bc-*.png` | 6 icon biểu cảm pixel (nguồn `gui/nguon/sheet-bieu-cam.webp`, dựng bằng `gui/cong-cu/lam_icon_px.py`). |
| `supabase/migrations/` | Bảng chỗ ngồi, hàm xếp phòng, quyền vào kênh (RLS), việc dọn định kỳ; giờ máy chủ, bảng loài, bảng cá to nhất hôm nay. |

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
| `sk` | thi câu: con cá thi của mình nặng hơn con trước trong vòng | `k: 'tc'`, `v` (mốc bắt đầu vòng, ms), `g` (gam), `cm`, `t` (lúc câu, giờ chung) |

Presence còn có `tc` = `[v, g, cm, t]` (điểm thi của vòng đang chạy) để người vào phòng giữa vòng vẫn thấy đủ bảng.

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
- Link mời `?phong=<map>-<số>&moi=<tên>` (ví dụ `?phong=ben-ong-ba-2&moi=thuthu01`) mở thẳng map đó và vào đúng phòng; phòng đầy thì vào phòng khác và báo.
  `moi` là tên người mời (`taoLinkMoi`, `docLinkMoi` ở `choi-chung.js`): chỉ giữ chữ, số, khoảng trắng, `_ . -`, tối đa 16 ký tự, rồi lọc từ cấm như chat (có link, số điện thoại thì bỏ tên).
  Màn chào của người mở link lần đầu ghi "<tên> mời bạn câu ở <map> · Phòng N"; vào phòng xong, trong 20 giây đầu, người mời có trong phòng (so tên đã lọc) thì người được mời ra đứng cạnh ở chỗ đi được chưa có ai, quay mặt vào người mời.
  Link tạo lúc chưa có phòng (ngoại tuyến, `?mang=0`) là `?phong=<map>&moi=<tên>`: vào map, máy chủ tự xếp phòng.
  Link nằm trong mã QR của thẻ khoe (`game/the-share.js`, `game/README.md` mục 6, Khoe và link mời).
- Chip "Phòng 2 · 3/8" cạnh chip map (bấm mở Bản đồ); "Đang nối..." khi đang vào phòng; "Ngoại tuyến" khi không nối được.
- Bản đồ: thẻ map đang đứng có danh sách phòng (số người, đầy), nút "Phòng N mới" và "Chép link mời bạn vào phòng này" (link kèm tên mình); bấm phòng khác là đổi phòng ngay, không tải lại map.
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

## Sự kiện theo map

- Lịch nằm ở `suKien` của `du-lieu.json`: sự kiện bắt đầu ở mọi mốc `lechPhut + k x chuKyPhut` phút tính từ 1970, dài `keoDaiGiay`; giờ UTC và giờ Việt Nam lệch nguyên giờ nên mốc phút như nhau.
  Không cần máy chủ riêng: ai tính cũng ra cùng lịch.
- Giờ chung: lúc vào game `su-kien.js` gọi `gio_may_chu` 3 lần, lấy lần đi về nhanh nhất, lệch = giờ máy chủ + nửa thời gian đi về - giờ máy; đo lại mỗi 10 phút, lỗi thì thử lại sau 1 phút và tạm dùng giờ máy.
  Đã thử: tab có đồng hồ máy nhanh 7 phút vẫn tính giờ chung lệch 1 ms so với tab đúng giờ, cùng mốc vòng.
- Ba sự kiện (thiết kế: `tai-lieu/thiet-ke/thiet-ke-game.md` mục 3):

| Sự kiện | Map | Lịch | Hiệu ứng |
| --- | --- | --- | --- |
| Đò cập bến | Bến Ông Ba | mỗi 10 phút, dài 2 phút | Lòng tong ra gấp đôi và cắn nhanh gấp đôi khi phao ở bến đá hoặc cầu tre (`vung`); Ông Ba gõ kẻng (chữ "Keng! Keng!" trên kẻng), gợn nước ở hai chỗ đó. |
| Thi câu Hồ Son | Phố Cầu Son | mỗi 15 phút (lệch 5), dài 3 phút | Thi câu cá chép ở hồ, bảng 3 người dẫn đầu cả phòng, thưởng hạng 1 tới 3. |
| Cá hồi vượt thác | Đồi Thông Thác Bạc | mỗi 12 phút (lệch 3), dài 2 phút | Chạy khi map đó vào game: loài nào có `suKien` trỏ tới sự kiện này thì theo luật của loài (ví dụ Thần Thác Bạc `chi`). |

- Hiệu ứng lên cá đọc trường `suKien` của loài trong `sinh-vat/du-lieu.json` (`sinh-vat/README.md`): `chi` (chỉ ra trong sự kiện, ngoài giờ bị bỏ khỏi danh sách loài), `gap` (trọng số trong bậc nhân N, bậc cũng được nâng theo), `nhanh` (thời gian chờ cá cắn chia N).
  Sự kiện có `vung` (hộp `[x0, y0, x1, y1]` toạ độ map) thì chỉ tính khi điểm phao nằm trong một hộp; người câu giả cũng theo luật này.
  Đo (40.000 lần chọn loài ở sông Bến Ông Ba, Cần Tre): lòng tong 29,7% ngoài giờ, 39,9% (bến đá) và 40,2% (cầu tre) trong giờ, 30,1% ngoài hai chỗ đó; thời gian chờ x0,5.
- HUD: chip cạnh chip phòng "Đò cập bến · 3:12 nữa", vàng "còn m:ss" khi đang diễn ra (bấm xem mô tả); trước giờ `baoTruocGiay` (60 giây) bảng tin báo (`loa.baoTruoc`); đúng giờ loa phường đọc `loa.batDau` (vào map giữa sự kiện thì bảng tin báo còn bao lâu).
  Chip và hiệu ứng chỉ hiện ở map có sự kiện.

### Thi câu Hồ Son

- Trong vòng, mỗi người thi bằng con cá thi nặng nhất (`thi.loai` ở `thi.nuoc`, đúng map), cân nặng `thi.canNang`: gam = a x cm^b (cá chép 0,0158 x cm³: 20 cm 0,13 kg, 60 cm 3,41 kg).
- Con nặng hơn con trước thì gửi tin `sk` cho cả phòng và để trong presence; máy nhận kiểm đúng vòng và không quá cân nặng của cỡ lớn nhất của loài.
- Bảng ở HUD (máy tính: bên phải dưới chỗ báo cá; điện thoại: bên trái dưới khung việc, bỏ dòng gợi ý): 3 người dẫn đầu, dòng của mình viền vàng, ngoài top 3 thì dòng "Bạn: hạng N".
  Bằng cân nặng thì ai câu trước (giờ chung do máy người câu gửi) đứng trên, nên mọi máy xếp như nhau.
- Hết vòng `thi.chotGiay` (4 giây, chờ tin trễ) mỗi máy tự chốt bảng, loa đọc kết quả, bảng hiện "Kết quả" thêm `thi.hienKetQuaGiay` giây; mỗi máy chỉ trao thưởng cho chính mình (`thi.thuong` theo hạng: 500, 250, 120 xu), mỗi vòng một lần (`S.thiCau.daNhan`).
- `S.thiCau.thang` (số vòng hạng 1) mở danh hiệu "Vua Hồ Son" (`vat-pham/du-lieu.json` `danhHieu`, loại `thiCau`), `S.thiCau.top3` đếm số lần vào top 3.
- Người câu giả chỉ vào bảng khi phòng không có người thật khác (ngoại tuyến hoặc một mình), để chơi một mình vẫn có đối thủ.

## Cá to nhất hôm nay

- Bảng `ca_to_nhat` (Postgres): mỗi người một dòng mỗi map mỗi ngày (khoá `ngay, map, nguoi`), giữ con to nhất (cm) hôm nay ở map đó; ngày tính theo giờ Việt Nam (`ngay_vn()`).
- Ghi: `ca-to.js` gọi `ghi_ca_to(p_map, p_loai, p_cm, p_ten)` khi con vừa câu to hơn kỷ lục hôm nay của mình ở map đó (nhớ trong máy, không gọi thừa); hàm chỉ ghi đè khi to hơn.
- Chống gian lận ở máy chủ (trigger `kiem_ca_to`, chạy cho mọi đường ghi kể cả gọi thẳng REST):
  - RLS: ai cũng đọc; chỉ thêm, sửa dòng có `nguoi = auth.uid()`; không có quyền xoá; chỉ được ghi cột `map, ten, loai, cm, nguoi` (thêm) và `ten, loai, cm` (sửa), `ngay`, `luc` do máy chủ đặt.
  - Loài phải thuộc map và cm trong khoảng cỡ của loài (bảng `loai_ca`, chép từ `sinh-vat/du-lieu.json` bằng `dong_bo_loai_ca.py`); sai thì báo `ca khong hop le`.
  - Kỷ lục chỉ tăng (`ky luc chi tang`); một người ghi cách nhau ít nhất 3 giây (`ghi qua nhanh`, `ca-to.js` thử lại một lần); tên làm sạch, tối đa 24 ký tự.
- Đọc: `ca_to_hom_nay(p_map, p_so)` trả `ten, loai, cm, luc, la_toi` (không lộ id người chơi), xếp cm giảm dần rồi ai câu trước.
- Xem: Hồ sơ, thẻ "Cá to hôm nay": chip chọn map (map đang mở), 10 dòng (ảnh thẻ cá, tên, loài, giờ câu, cm), dòng của mình viền vàng.
- Ngày mới: pg_cron `xom-cau-ca-to-ngay-moi` lúc 0:05 giờ Việt Nam xoá dòng của các ngày trước (bảng chỉ đọc dòng hôm nay nên qua 0 giờ là bảng mới ngay).
- Sửa loài hoặc cỡ cm trong `sinh-vat/du-lieu.json` thì chạy lại `python choi-chung/cong-cu/dong_bo_loai_ca.py` (cần token quản trị Supabase: biến `SUPABASE_ACCESS_TOKEN` hoặc Windows Credential Manager "Supabase CLI:supabase"), không thì cá mới bị máy chủ từ chối.

## Dữ liệu (`du-lieu.json`)

| Khoá | Nghĩa |
| --- | --- |
| `mayChu.url`, `mayChu.khoa` | URL project và khoá publishable (được phép nằm trong code client); bí mật (mật khẩu CSDL, token quản trị) không bao giờ vào repo. |
| `phong` | `sucChua`, `choMem`, `trongToiThieu`, `giuChoGiay` (giữ chỗ mỗi bao lâu), `roiKhiAnPhut`. |
| `nganSach` | `suKienMoiPhutMotPhong`, `guiToiDaMoiPhut`, `guiToiThieuMoiPhut`, `donToiDa` (tin dồn và tin được nợ), `hoSoCachGiay` (presence). |
| `chat` | `dai`, `cachGiay`, `toiDaMuoiGiay`, `trungGiay`, `lapKyTuToiDa`. |
| `bieuCam`, `bieuCamCachGiay`, `bieuCamHienGiay` | Danh sách biểu cảm (id, tên, icon), thứ tự là phím 1 tới 6. |
| `tuCam` | `coDau`, `khongDau`, `chanTu` (mục Chat). |
| `suKien` | Danh sách sự kiện: `id`, `map`, `ten`, `chuKyPhut`, `lechPhut`, `keoDaiGiay`, `baoTruocGiay`, `moTa` (chip, bấm chip), `loa.baoTruoc`, `loa.batDau`; tuỳ chọn `vat` và `tieng` (chữ bay trên vật của map lúc bắt đầu), `vung` (hộp tính hiệu ứng), `thi` (`loai`, `nuoc`, `canNang` {a, b}, `chotGiay`, `hienKetQuaGiay`, `goiY`, `thuong` theo hạng). |

## Máy chủ (`supabase/`)

- Migration: `supabase/migrations/20261002120000_phong_choi.sql` (bảng `cho_ngoi`, hàm `vao_phong`, `giu_cho`, `roi_phong`, `ds_phong`, `co_cho_trong_kenh`, hai policy trên `realtime.messages`), `20261002130000_don_dep_choi_chung.sql` (pg_cron mỗi ngày 03:17 giờ Việt Nam: xoá chỗ hết hạn, người dùng ẩn danh không dùng quá 30 ngày), `20261002150000_su_kien_ca_to.sql` (hàm `gio_may_chu`, `ngay_vn`, bảng `loai_ca`, `ca_to_nhat`, trigger `kiem_ca_to`, hàm `ghi_ca_to`, `ca_to_hom_nay`, pg_cron ngày mới).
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
| `?phong=<map>-<số>&moi=<tên>` | Link mời (`?phong=<map>`: chỉ map). |
| `?sucChua=N` | Chỉ ở máy làm game: sức chứa phòng N để thử phòng đầy. |
| `?khu=that` | Chỉ ở máy làm game: vào phòng của game thật thay vì phòng thử. |
| `?suKien=<id>[:giây]` | Ép lịch một sự kiện để thử: dài `giây` (mặc định `keoDaiGiay`), lặp mỗi `giây + 30` giây, báo trước 15 giây; mọi tab cùng tham số cùng lịch (vẫn theo giờ chung), ví dụ `?suKien=thi-cau-ho-son:90`, `?suKien=do-cap-ben:60`. |

- `xomCau.choiChung`: `nguoiThat()` (người khác đang vẽ: phiên, tên, chỗ, bước câu, cá), `bieuCam(id)`, `doiPhong(số)`, `mang.thongKe()` (tin đã gửi, nhận, tốc độ đang được phép, token), `mang.phong`, `mang.ketNoi`.
- `xomCau.suKien`: `bayGio()` (giờ chung), `trangThai(id)` (`dang`, `batDau`, `ketThuc`, `lech` ms, `dongBo`), `bangThi()` (điểm vòng thi, kết quả), `locLoai`, `heSoCho`; `xomCau.caTo`: `veBang()`.
- Thử nhiều người trên một máy: mỗi người một origin (mỗi origin một `localStorage`, một bản lưu và một phiên ẩn danh), ví dụ `http://127.0.0.1:8791`, `http://127.0.0.1:8792`, `http://localhost:8791` chạy `python -m http.server <cổng> --bind 127.0.0.1` ở gốc repo.
- Người mới chưa có cần (chuỗi người mới của Ông Ba), muốn thử câu ngay: `xomCau.S.canCo.add(xomCau.S.can)`; ép con cá kế tiếp: `xomCau.epCa('ca-chep')`.

## Cách đã thử (02/10, trình duyệt không giao diện, 2 tới 4 tab trên project thật)

- Hai người cùng phòng thấy nhau, đi bằng bấm đất (người nhận chậm khoảng 0,2 giây), câu đủ vòng (quăng, chờ có phao, kéo, cá rác bay lên đầu, giơ khoe), chat (bóng nói và bảng tin), biểu cảm, bấm xem thẻ, vẫy tay qua thẻ.
- Đổi phòng trong Bản đồ: người kia thấy rời, người câu giả hiện lại đủ 4; link mời `?phong=ben-ong-ba-2` vào đúng phòng 2 ("Vào Phòng 2 cùng bạn rồi đó!"); `?sucChua=2`: link mời dùng chỗ mềm, đổi tay sang phòng đầy thì ở lại và báo "Phòng 2 vừa đầy".
- Link mời có tên (thẻ khoe): tab A ở phòng 2 đứng giữa đường đất (1180, 500); tab B (origin khác, chưa có bản lưu) mở `?phong=ben-ong-ba-2&moi=thuthu01`: màn chào ghi "thuthu01 mời bạn câu ở Bến Ông Ba · Phòng 2", vào xong đứng ở (1226, 500) quay trái, báo "Tới cạnh thuthu01 rồi"; tab C (điện thoại 844x390) vào sau thì chỗ bên phải đã có người nên đứng bên trái (1134, 500) quay phải; tab A thấy cả hai đúng chỗ đó.
- Sang map Phố Cầu Son giữ số phòng 2, người ở Bến Ông Ba thấy rời.
- Rút mạng một tab (giả lập offline): tab đó chip "Ngoại tuyến" và báo một lần, vẫn chơi một mình; tab kia thấy người đó rời sau 64 giây (máy chủ chờ hết heartbeat); có mạng lại thì tự vào lại đúng phòng sau 10 giây. Đóng tab thì người kia thấy rời sau 2 giây.
- Chặn hẳn Supabase: chip "Ngoại tuyến", thử lại sau 5, 10, 20 giây, `xomCau.logLoi` rỗng; `?mang=0` chơi một mình, chat chỉ hiện ở máy mình.
- Điện thoại ngang 844x390 DPR 3: chip phòng cạnh chip map, nút biểu cảm trên nút chat, bảng biểu cảm 3 x 2, thẻ người, danh sách phòng trong Bản đồ.
- Sự kiện (02/10): `?suKien=do-cap-ben:60` chip đếm ngược rồi vàng, bảng tin báo trước, loa đọc, "Keng! Keng!" trên kẻng; số lòng tong như mục Sự kiện.
- Thi câu, 3 tab (3 origin) cùng phòng 7 Phố Cầu Son, `?suKien=thi-cau-ho-son:90` rồi `:60`, câu thật cá chép ở hồ: ba bảng giống hệt nhau (1,01 kg, 0,74 kg, 0,52 kg), loa đọc kết quả ở cả ba, xu cộng đúng 500, 250, 120 và mỗi vòng một lần, hạng 1 có `S.thiCau.thang`; ngoại tuyến (`?mang=0`) thì người câu giả vào bảng và mình nhận thưởng hạng 2; khi có người thật thì người câu giả không vào bảng.
- Cá to nhất hôm nay (REST với khoá publishable, hai người dùng ẩn danh): ghi rồi đọc lại đúng; người B thêm dòng mang `nguoi` của A bị RLS chặn (`new row violates row-level security policy`), B sửa dòng của A không đổi gì, xoá không có quyền, chưa đăng nhập không ghi được; cm ngoài khoảng và loài khác map bị từ chối, con nhỏ hơn trả `false`, tự hạ kỷ lục bị chặn, sửa `ngay` không có quyền, ghi liền nhau dưới 3 giây bị chặn.
  Thẻ "Cá to hôm nay" ở máy tính 1920x970 DPR 1,25 và điện thoại 844x390 DPR 3.

## Chỗ còn yếu

- Rớt mạng không báo (tắt sóng, mất Wi-Fi): người khác vẫn thấy người đó đứng yên khoảng 60 giây rồi mới thấy rời (Supabase chỉ biết khi hết heartbeat).
- Không có giới hạn tốc độ ở máy chủ: RLS chỉ kiểm lúc vào kênh, client sửa code có thể xả tin trong phòng mình đang giữ chỗ (tới khi Supabase đóng kênh vì vượt 100 sự kiện mỗi giây của cả project); chưa có Turnstile, chưa có báo cáo, chặn, tắt tiếng (báo cáo nghiên cứu mục 4).
- Tên, danh hiệu, cá đẹp nhất do máy gửi tự khai, chưa kiểm ở máy chủ (cá có thể giả); tiến trình vẫn lưu `localStorage`, chưa theo tài khoản.
- Phòng 8 người vừa gói Free; phòng 25 người theo thiết kế cũ sẽ cập nhật thưa (mục Ngân sách).
- Người khác không né nhau và không né người chơi; chỗ đứng câu của họ có thể trùng chỗ người câu giả của máy mình (họ đứng chồng lên).
- Một trình duyệt mở nhiều tab là nhiều người cùng tên (mỗi tab một phiên); tối đa 4 chỗ mỗi người dùng ẩn danh.
- Thẻ người chưa có "kết bạn".
- Thi câu: cm và cân nặng vẫn do máy người câu tự khai (máy nhận chỉ kiểm vòng và trần cân nặng của loài), mỗi máy tự trao thưởng cho mình; bảng cá to nhất hôm nay cũng chỉ kiểm được loài đúng map và cỡ trong khoảng, không biết con cá có thật được câu hay không.
- Thi câu chỉ tính người cùng phòng (mỗi phòng một bảng), chưa có bảng cả map.
- Bảng cá to giới hạn ghi theo `nguoi` của dòng định ghi, nên người khác thử ghi hộ trong 3 giây sau lần ghi thật của mình bị báo `ghi qua nhanh` thay vì lỗi RLS (vẫn không ghi được).
- Đồi Thông Thác Bạc chưa vào game nên sự kiện Cá hồi vượt thác chưa thử trên map thật.
- Chưa thử trên điện thoại thật, mạng 4G thật.
