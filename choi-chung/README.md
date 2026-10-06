# Chơi chung

Chơi khách luôn được, không bắt đăng ký trước khi vào game.
Cài đặt có đăng ký và đăng nhập bằng tên đăng nhập + mật khẩu, không email, không OAuth.
Đăng ký giữ nguyên UID khách: xu, cá, bể cá, bạn bè và danh sách chặn không chuyển sang người mới.
Tất cả người cùng map trong cùng môi trường thấy nhau: không phòng, không sức chứa 8 người, không tự chia shard.
Mất mạng vẫn chơi một mình, lưu trên máy và tự đồng bộ khi có mạng lại.

## Có gì ở đâu

| Đường | Việc |
| --- | --- |
| `du-lieu.json` | Máy chủ publishable, thế giới, đường truyền thời gian thực (`thoiGianThuc`), ngân sách tin Supabase (`nganSach`), chat, bạn bè, biểu cảm, lịch sự kiện, con nước, lưu và giới hạn tên/mật khẩu. |
| `game/may-chu.js` | Một client dữ liệu/Realtime với JWT hiện tại; client GoTrue riêng chỉ quản lý khách; đăng ký, đăng nhập, làm mới và đăng xuất. |
| `game/tai-khoan.js` | Trang Đăng nhập, Đăng ký, Chơi ngay của cổng vào (người mới, trước bước tạo nhân vật; `game/README.md` mục Màn tải và cổng vào) và màn Tài khoản trong Cài đặt: đăng ký tên/mật khẩu, nhập lại mật khẩu, đăng nhập và đăng xuất. |
| `game/luu-may.js` | Bản lưu máy chủ, gộp ba chiều, đồng bộ thưa, khoá ghi trong lúc đổi tài khoản. |
| `game/kinh-te.js` | Kinh tế máy chủ: `kt_vao`, xếp lệnh nối tiếp, chép ảnh kinh tế vào `S`, đo thời gian lệnh, chơi thử ngoại tuyến. |
| `game/mang.js` | Đăng ký chỗ trong map, kênh người chơi (Cloudflare mặc định, `?rt=sb` Supabase Presence/Broadcast), chat máy chủ, loa toàn xóm, nhịp gửi, nối lại. |
| `game/kenh-cf.js` | WebSocket tới Worker Cloudflare: ping, tự nối lại có lùi dần, mã đóng của Worker, ảnh chụp người trong kênh. |
| `cloudflare/` | Worker `xom-cau-realtime` (`src/index.js`: kiểm Origin, JWT, chỗ; `src/kenh.js`: Durable Object kênh và loa), `wrangler.jsonc`. |
| `game/choi-chung.js` | Người chơi thật trên cảnh, bước câu, cá giơ tay, chat, thẻ người, biểu cảm, trạng thái mạng, link đến map chung. |
| `game/ban-be.js` | Kết bạn hai chiều, lời mời, danh sách bạn đang chơi theo map, tới chỗ bạn, chặn và báo cáo. |
| `game/loc-chat.js` | Lọc tiếng Việt, link, số điện thoại và lời rủ ra ngoài ở máy gửi lẫn máy nhận. |
| `game/su-kien.js`, `game/ca-to.js` | Giờ chung, sự kiện theo map, Thi câu Hồ Son, kỷ lục cá to hôm nay. |
| `game/noi-nhanh.js`, `game/loa-xom.js`, `game/con-nuoc.js` | Câu nói nhanh, loa cá Huyền Thoại trở lên toàn xóm, lịch nước lớn/ròng. |
| `game/choi-chung.css` | GUI pixel: trạng thái mạng, thẻ người, biểu cảm, bạn bè, sự kiện và tài khoản. |
| `supabase/functions/tai-khoan/index.ts` | Xác thực tên/mật khẩu phía máy chủ, phát JWT và phiên làm mới, không trả băm mật khẩu hay khoá quản trị. |
| `supabase/migrations/` | RLS, thành viên map, chat/bạn bè/báo cáo, bản lưu, bảng riêng thông tin đăng nhập và giới hạn tốc độ, lỗi JS, quản trị, thống kê. |
| `cong-cu/dong_bo_loai_ca.py` | Chép loài/cỡ/bậc hiếm từ `sinh-vat/du-lieu.json` vào máy chủ để kiểm kỷ lục và loa. |
| `cong-cu/dong_bo_kinh_te.py`, `cong-cu/xuat_luat.mjs` | Số liệu kinh tế máy chủ (`kt_du_lieu`) và lịch Trời đổi (`kt_troi_doi`) sinh từ các `du-lieu.json` và hằng số, hàm của game. |
| `cong-cu/thu_kinh_te.py`, `cong-cu/thu_kinh_te.mjs` | So luật chọn loài máy chủ với `luat-cau.js`, gieo thử mọi map. |
| `cong-cu/dat_khoa_rt.py` | Sinh khoá chung trigger loa và Worker: secret `LOA_KHOA` của Worker, Vault `rt_loa_khoa`, `rt_url`. |
| `game/van-hanh.js`, `game/qua-tang.js` | Báo lỗi JS và sự kiện thống kê gửi gộp; nhận quà, công tắc sự kiện, thông báo khoá từ trang quản trị. |
| `cong-cu/sao_luu.py`, `cong-cu/dat_lich_sao_luu.ps1` | Sao lưu dữ liệu người chơi hằng ngày ra ngoài repo, khôi phục; đặt lịch Windows 3h sáng. |
| `cong-cu/them_quan_tri.py` | Cấp, thu, liệt kê quyền trang quản trị (`quan-tri/`). |
| `cong-cu-chung/supabase_quan_tri.py` | Management API và SQL bằng token CLI ngoài repo. |

## Tài khoản và an toàn mật khẩu

- Khách: Supabase Auth anonymous, phiên ở `localStorage` khoá `xom-cau:phien-mang`.
- Đăng ký: Edge Function kiểm JWT khách với Supabase Auth; lưu tên đã chuẩn hoá về chữ thường cùng UID vào `rieng.tai_khoan`.
  Tên gồm 3-24 ký tự `a-z`, `0-9`, `_`, không phân biệt hoa/thường.
  Mật khẩu ít nhất 8 ký tự, tối đa 72 byte UTF-8 để không bị bcrypt cắt ngầm.
  Client không lưu mật khẩu và không dùng email giả.
- Băm mật khẩu bằng bcrypt cost 12 (`pgcrypto.crypt`), salt ngẫu nhiên mỗi lần.
  Bảng trong schema `rieng` không được REST công khai và đã thu hồi mọi quyền của `anon`/`authenticated`.
  Chỉ `service_role` được gọi `tai_khoan_xu_ly`; hàm không trả băm mật khẩu.
- Đăng nhập sai tên hoặc mật khẩu cùng trả `dang-nhap-sai`, cùng chạy bcrypt (tên không tồn tại dùng băm giả cost 12).
  Không tiết lộ tên tồn tại qua lỗi đăng nhập.
  Đăng ký trùng tên hoặc UID cùng trả `khong-dang-ky-duoc` và không sửa tài khoản cũ.
- Giới hạn trong CSDL, cập nhật nguyên tử (`insert ... on conflict do update ... returning`): 30 lần đăng ký/đăng nhập mỗi 15 phút mỗi IP gateway (khoá `ip:`) và 10 lần mỗi tên trong cùng cửa sổ (khoá `ten:`).
  Làm mới/đăng xuất đếm riêng (khoá `ipr:`, tối đa 200 lần mỗi 15 phút mỗi IP), không ăn vào hạn mức đăng nhập (migration `20261004100000_tach_nhip_lam_moi.sql`; trước đó dùng chung khoá nên nhiều người chung một IP bị báo "thử quá nhiều lần").
  Đã thử: gửi `X-Forwarded-For` giả không đổi được khoá IP (Cloudflare đặt IP thật, `CF-Connecting-IP` giả bị chặn 403).
  IP lấy từ gateway, không từ JSON của người chơi.
- Phiên đăng ký dùng JWT ES256 sống 10 phút, `sub` là UID cũ, `role=authenticated`, `session_id` là phiên máy chủ.
  Một khoá ES256 riêng được nhập vào project ở trạng thái standby, không đổi khoá GoTrue đang dùng.
  JWK riêng chỉ ở secret Edge `XOMCAU_SIGNING_JWK`, không trong repo, client hay log.
  JWT tương thích `auth.uid()` và quyền private Realtime hiện tại.
- Refresh token ngẫu nhiên 256 bit, CSDL chỉ giữ SHA-256, sống 30 ngày, thu hồi khi đăng xuất.
  JWT đã cấp có thể còn hiệu lực tối đa 10 phút sau đăng xuất; đây là hạn của access token, không phải phiên mới.
  Phiên máy ở `localStorage` khoá `xom-cau:tai-khoan`, tự làm mới trước khi JWT hết hạn.
- Phiên hết hạn hoặc bị thu hồi (quá 30 ngày, hoặc bị xoá ở máy chủ; đăng xuất ở máy khác chỉ thu hồi phiên của máy đó): `may-chu.js` nhớ trạng thái `phienHetHan`, không hỏi máy chủ lại, KHÔNG tạo khách mới.
  Game vẫn vào được (không treo màn tải), chơi và lưu trên máy; báo một lần "Phiên đăng nhập đã hết hạn..."; Cài đặt ghi "<tên>: phiên đã hết hạn", nút **Đăng nhập lại** mở màn chỉ có ô đăng nhập (điền sẵn tên); đăng nhập lại thì bản trên máy gộp lên máy chủ như cùng người.
  Lý do không rơi về khách: khách mới sẽ nhận bản lưu của tài khoản rồi lúc đăng nhập lại bị gộp như hai người khác nhau (xu, cá cộng hai lần).
- Đăng xuất chỉ thực hiện sau khi bản mới đã lưu máy chủ; offline thì báo, không bỏ bản chưa lưu.
  Bản trên máy và meta bị xoá trước đổi phiên: lần khách mới không nhân bản xu/cá từ tài khoản đã đăng xuất.
  Tab khác cùng trình duyệt thấy bản lưu, meta bị xoá (sự kiện `storage`) thì thôi ghi ngay rồi tải lại, không ghi bản cũ trong bộ nhớ trở lại.
  Phiên đã hết hạn hay bị thu hồi thì máy chủ trả `phien-het-han` cho đăng xuất: vẫn đăng xuất trên máy.
  Đăng nhập ở máy khác lấy lại UID và bản lưu cũ; tiến trình khách trên máy đó gộp một lần vào tài khoản.
- Chưa có lấy lại mật khẩu hay đổi mật khẩu: GUI nói rõ người chơi phải giữ mật khẩu.
  Không cần SMTP hay hạn mức email của Supabase.

## Thế giới chung và giao thức

- Kênh người chơi `map:<khu>:<map>` (nhà: `nha:<khu>:<uid>`): presence, `tt`, `bc`, `sk`, `nha`; mỗi kênh là một Durable Object trên Cloudflare (mục Đường truyền Cloudflare), `?rt=sb` dùng kênh private Supabase cùng tên.
- Kênh máy chủ `mc:<khu>:<map>` (Supabase Realtime private, client chỉ nhận): `chat`, `kb`.
- Kênh loa toàn xóm `loa:<khu>` chỉ nhận, giữ qua mọi lần đổi map (Durable Object loa; `?rt=sb` kênh Supabase).
- `khu=that` cho game thật; `thu` cho máy phát triển, `?khu=that` cho phép máy phát triển vào môi trường thật.
  Đây là tách môi trường dữ liệu, không phải phòng hay shard trong game.
- `vao_map(p_phien,p_khu,p_map)` đăng ký thành viên, không sức chứa và không số phòng.
  Mỗi tab một phiên; tối đa 4 tab mỗi UID, gọi `giu_cho` mỗi 45 giây, hết hạn sau 150 giây không giữ.
  `roi_map` nhả khi đổi map/đóng tab; tab ẩn hơn 5 phút nhả, hiện lại tự vào map đó.
- Chỉ người có chỗ chưa hết hạn trong map đó vào được kênh người chơi: Worker gọi `co_cho_kenh(p_phien,p_kenh)` bằng JWT người vào (đúng phiên, đúng kênh); đường Supabase dùng RLS `co_cho_trong_kenh`.
  Client không gửi được vào kênh máy chủ; chat do trigger phát sau kiểm tốc độ.
  Các hàm cũ `vao_phong`, `ds_phong`, số phòng trong `cho_ngoi` và `loa_xom` bị xoá qua migration cutover.
- Link/mã QR `?map=<id>&moi=<tên hiển thị>`, không nhận số phòng.
  `docLinkMoi` kiểm map, tên tối đa 16 ký tự rồi lọc như chat.
  Người mời còn trong map thì người được mời đứng cạnh trong 20 giây đầu.
  Tới chỗ bạn khác map dùng xe và hồi đi nhanh như Bản đồ; chỉ tới map đã khám phá.

| Tin | Nội dung |
| --- | --- |
| presence (`hs`) | `ten`, `dh`, `cap`, `tp`, `mat`, `can`, `ca`, `x`, `y`, `h`, `v`; thêm `tc` điểm thi, `be` tối đa 16 cá và `bs` sức chứa bể, `thu` thú cưng, `xe` xe đang cưỡi. |
| `tt` | `i` phiên, đích `x,y`, hướng `h`, bước câu `b`, điểm phao `p`, loài/cỡ/số thứ tự `c,cm,n`, `o` chỗ đứng thật lúc gửi (DO kiểm tốc độ, client cũ không có); luôn là trạng thái đầy đủ. |
| `bc` | `i`, `e` biểu cảm, `toi` người được vẫy nếu có. |
| `sk` | `i`, `k='tc'`, `v` mốc vòng, `g` gam, `cm`, `t` giờ câu. |
| `chat` | Máy chủ đặt `i` theo chỗ đang đứng và `t` tối đa 80 ký tự. |
| `kb` | `toi` phiên nhận và `loai`: lời mời/thành bạn, `moi-nha` (mời qua nhà, kèm `chu`, `ten`). |
| `loa` | `i`, `ten`, `loai`, `cm`, `map`, không số phòng. |
| `nha` | Chỉ trên kênh nhà: `i`, `k='doi'` (chủ vừa ghi bảng nhà: khách đọc lại). |

`i` là phiên của người gửi: đường Cloudflare do Worker đóng dấu từ chỗ đã kiểm, đường Supabase do máy gửi tự khai.
Nhận dùng A* của map, tốc độ nhân vật thật, phao và rig có sẵn; mỗi trạng thái mới sửa trạng thái cũ nếu tin trễ/mất.
Mỗi người thật thay một người câu giả (ẩn người giả xa mình nhất), người thật rời thì hiện người giả lại.
Bể cá, cần, đồ của người khác chỉ chấp nhận id hợp lệ có ảnh trong dữ liệu game.
Câu cùng bạn đo khoảng cách người thật tại máy, không gửi thêm tin.

### Nhà riêng (`game/nha.js`)

- Nhà là một "map" chung id `nha-<uid chủ>`: chỗ ngồi `cho_ngoi.map = 'nha-<uid>'`, kênh người chơi `nha:<khu>:<uid>` (presence, `tt`, `bc` như kênh map, thêm tin `nha`), kênh máy chủ vẫn `mc:<khu>:nha-<uid>` nên chat, kết bạn, báo cáo trong nhà chạy như ngoài map.
- Chỉ `vao_nha(p_phien,p_khu,p_chu)` xếp được chỗ trong nhà (`vao_map` từ chối mọi map `nha-...`): chủ luôn vào; khách vào khi có lời mời còn hạn, hoặc quyền `moi-nguoi`, hoặc quyền `ban-be` và là bạn của chủ; chủ chặn thì không; tối đa 8 chỗ (chủ không tính giới hạn). Từ chối thì lỗi `nha khoa` hoặc `nha day`, `mang.js` không thử lại mà báo `nhaTuChoi`, game đưa người đó ra Bến Cây Gạo.
- Bảng `nha` (uid, cap, noi_that jsonb, tv jsonb, quyen, cap_nhat): mọi người đã đăng nhập đọc, chỉ chủ thêm, sửa, xoá; trigger `kiem_nha` kiểm món `{ id, x, y, lat }` (tối đa 200 món, 32 KB) và TV `{ video: id 11 ký tự, batDau: ms giờ chung }` (batDau lệch giờ máy chủ quá 10 phút thì lấy giờ máy chủ).
  Game ghi lại dòng của mình 1,2 giây sau mỗi lần đổi (mua, nâng cấp, trang trí, TV, quyền) và lúc vào game; chưa có nhà thì xoá dòng.
- Đổi quyền (hoặc xoá nhà): trigger `duoi_khach_nha` xoá chỗ của khách không còn được vào; chủ gửi tin `nha` `{ k: 'doi' }` sau mỗi lần ghi, khách đọc lại bảng (không tin nội dung tin), dựng lại nội thất, TV; quyền đổi thì gọi `giu_cho`, mất chỗ là ra Bến Cây Gạo.
- Mời qua nhà: `moi_qua_nha(p_ban)` (phải là bạn, mình đang trong nhà mình, bạn đang chơi; 30 giây một lần mỗi bạn) ghi lời mời 10 phút và gửi `kb` `{ loai: 'moi-nha', chu, ten }` tới mọi tab của bạn; bên kia hiện hộp "Qua nhà".
  Bảng Bạn bè: bạn đang ở nhà mình (`map = 'nha-<uid bạn>'`) có "Tới nhà bạn" (quyền đọc từ bảng `nha`; khoá thì chip "Nhà khoá cửa"); mình đang ở nhà mình thì bạn đang chơi có "Mời qua nhà".
- TV: mọi máy phát cùng chỗ theo `batDau` và giờ chung (`su-kien.js` `bayGio`), lệch quá 3 giây thì tua; đo thử hai tab cùng video lệch dưới 0,1 giây.

## Đường truyền Cloudflare

Người dùng chốt 2026-10-06: kênh người chơi, nhà, loa chạy trên Cloudflare Durable Objects để 20 người cùng map đi mượt, không chia phòng, không trần 100 sự kiện/giây của Supabase Free.
Supabase giữ nguyên tài khoản, chỗ ngồi (`cho_ngoi`), bản lưu, bạn bè, báo cáo, nhà (bảng), chat và tin bạn bè (`mc:`, ít tin, trigger kiểm tốc độ), quản trị.

```mermaid
flowchart LR
  G["Game (mang.js, kenh-cf.js)"]
  W["Worker xom-cau-realtime<br/>Origin, JWT ES256, co_cho_kenh"]
  K["DO KenhChoi<br/>khu:map:id, khu:nha:uid"]
  L["DO LoaXom<br/>khu:loa"]
  SB[("Supabase<br/>cho_ngoi, tin_chat, loa_xom")]
  G -- "WebSocket /ws" --> W
  W --> K
  W --> L
  W -- "RPC co_cho_kenh (JWT người vào)" --> SB
  G -- "vao_map, giu_cho, tin_chat, loa_xom" --> SB
  SB -- "pg_net POST /loa (LOA_KHOA)" --> W
  SB -- "Realtime mc: chat, kb" --> G
```

- Worker `xom-cau-realtime`, URL `wss://xom-cau-realtime.xom-cau.workers.dev` (`thoiGianThuc.url`), tài khoản Cloudflare `6006d4c8ac2def0489c5ebc79ab83001`, một Worker cho cả `khu=thu` và `khu=that`.
- Vào kênh: `/ws?khu=<thu|that>&kenh=<map:<map>|nha:<uid>|loa>&phien=<phiên>&token=<JWT Supabase>`.
  Worker kiểm Origin (`thoiGianThuc.nguon`, cộng `http://127.0.0.1:*`, `http://localhost:*`), JWT ES256 qua JWKS công khai của project (cache 10 phút, kid lạ thì nạp lại, `sub` là UID, `role=authenticated`, đúng `iss`), rồi gọi `co_cho_kenh` bằng chính JWT đó (một lần lúc vào).
  Từ chối thì vẫn nhận WebSocket rồi đóng với mã: 4400 sai tham số, 4401 token, 4403 không có chỗ, 4409 phiên của UID khác, 4503 Supabase lỗi; sai Origin thì HTTP 403.
- Mỗi kênh một Durable Object (SQLite, có ở gói Free) tên `<khu>:<kenh>`, gợi ý vị trí `apac`, WebSocket Hibernation API: không vòng tick, phát ngay trong `webSocketMessage`, trạng thái người (phiên, UID, hồ sơ, `tt` mới nhất) nằm trong attachment của socket nên còn sau khi DO ngủ.
- Giao thức trên dây (JSON): client gửi `{ t, d }` với `t` là `hs` (presence), `tt`, `bc`, `sk`, `nha`; ping `{"t":"p"}` mỗi `pingGiay` do runtime tự trả `{"t":"po"}` (không đánh thức DO).
  DO gửi `{ t: 'chao', i, ds: [[phiên, hs, tt]] }` lúc vào (ảnh chụp mọi người đã có hồ sơ và `tt` mới nhất), `{ t, i, d }` tin của người `i` (`hs` lần đầu là người vào), `{ t: 'ra', i }` khi rời, rớt mạng hay bị đóng; DO loa gửi `{ t: 'chao', ds: [] }` lúc vào (client bắt đầu ping) rồi `{ t: 'loa', d }`.
  Cùng phiên mở socket mới (nối lại) thì socket cũ đóng 4000, hồ sơ và `tt` giữ nguyên nên người khác không thấy rời rồi vào lại.
- Giới hạn mỗi socket (`thoiGianThuc`): tin tối đa 2 KB; token bucket `[tin/giây, dồn]` `hs` 1/8 giây dồn 3, `tt` 2/giây dồn 4, `bc` 1/1,5 giây dồn 2, `sk`, `nha` 1/giây dồn 3; `nha` chỉ chủ nhà gửi được; trường lạ hoặc sai kiểu bị bỏ.
  Mỗi tin vượt nhịp, sai kiểu, sai JSON cộng 1 điểm (quá cỡ cộng 5), điểm giảm dần theo 10 giây; quá 30 điểm thì đóng 4429.
  Alarm mỗi `quetGiay` (60 giây, chỉ khi còn socket) đóng 4408 socket không ping quá `imLangGiay` (75 giây) và báo rời.
- Kiểm tốc độ `tt` (`thoiGianThuc.chongDichChuyen`, `diDuoc` trong `kenh.js`): `x,y` của `tt` là đích đi (bấm xa, nút Chợ đi tới NPC cuối map) nên không đo được tốc độ, client gửi thêm `o` là chỗ đứng thật lúc gửi.
  Chỉ `o` đổi thì client không gửi lại `tt`, nên không thêm tin.
  DO giữ mỗi phiên chỗ đã nhận gần nhất và đồng hồ `tv` kiểu GCRA: quãng thẳng d tốn d / (`TOC_DO_O` 126 ô/giây x `tocDo` của xe trong hồ sơ x `heSo` 1,3) giây.
  `tv` vượt giờ hiện tại quá `treGiay` (1,5 giây, bù trễ mạng) thì bỏ tin, cộng 1 điểm vi phạm và không dời mốc; đứng yên hay đi thưa tin (bấm đi xa chỉ gửi một `tt` lúc bắt đầu) được dồn tối đa `donGiay` (20 giây).
  Tốc độ trần: đi bộ 164 ô/giây, Siêu xe Bò Tót 410 ô/giây; tốc độ xe lấy hồ sơ hiện tại và lúc nhận `tt` trước (vừa xuống xe); client gửi hồ sơ ngay khi lên, xuống xe (vẫn theo nhịp `hs` của DO) thay vì chờ 8 giây.
  Nhận không kiểm: `tt` đầu của phiên trong kênh (vào map, qua cổng, đi nhanh, vào nhà đều mở socket mới), và chỗ mới cách người khác trong kênh (chỗ thật, đích, chỗ trong hồ sơ) không quá `canNguoi` (250 ô) như Tới chỗ bạn cùng map.
  Nối lại cùng phiên giữ mốc cũ nên nối lại không thành lối dịch chuyển; thời gian rớt mạng vẫn được dồn.
  Lỡ có lần nhảy hợp lệ chưa lường thì sau tối đa 20 giây tin lại qua (phần dồn 3.280 ô đi bộ, hơn đường chéo map lớn nhất khoảng 2.000 ô).
  `tt` không có `o` (client cũ, bản đang chạy trước thay đổi này) thì cho qua; khi mọi máy đã dùng client mới thì đặt `batBuoc: true` rồi deploy Worker lại để bỏ `tt` thiếu `o`.
- Client (`kenh-cf.js`): rớt mạng tự nối lại sau 0,5, 1, 2, 5, 10 giây (nhiễu ±20%), lấy token mới mỗi lần; trong lúc nối lại chip "Đang nối..." và giữ người khác `giuNguoiGiay` (8 giây); hết lượt, 4403, 4429 thì `mang.js` xếp lại chỗ (`vao_map`) rồi vào lại (5 tới 60 giây); 4401 thì lấy token mới rồi thử lại.
  Nhịp gửi `tt`: chỉ khi đổi, cách ít nhất `ttCachMs` (0,5 giây, tối đa 2 tin/giây); đi bằng phím chỉ đổi điểm đón trước thì mỗi `viTriCachMs` (1 giây); vừa câu được cá thì gửi ngay; presence khi hồ sơ đổi, cách ít nhất 8 giây (đổi xe thì gửi ngay nếu còn nhịp `hs`).
- Loa: game vẫn chèn `loa_xom` (trigger kiểm cá Huyền Thoại trở lên, đúng map, cỡ, nhịp người và khu như cũ); `phat_loa_xom` phát vào Supabase Realtime và POST `/loa?khu=` sang Worker bằng `pg_net` với khoá `LOA_KHOA` (Vault `rt_loa_khoa`, `rt_url`), Worker chuyển cho DO `<khu>:loa` phát tới mọi người của khu.
  Loa admin (`qt_loa`) đi cùng đường. Client không gửi gì vào DO loa (gửi là bị tính vi phạm).
- Migration `20261006100000_cloudflare_realtime.sql`: hàm `co_cho_kenh`, extension `pg_net`, `phat_loa_xom` mới.

Số đo 2026-10-06 (máy làm game, Worker thật, DO ở `apac`):

| Đo | Kết quả |
| --- | --- |
| Thử tải: 25 socket một kênh, mỗi socket gửi `tt` mỗi 0,5-1 giây trong 3 phút (5.982 tin gửi, 143.568 lần nhận) | mất 0 tin, trễ client tới client p50 107 ms, p95 165 ms, p99 301 ms, lớn nhất 1,5 giây; vào kênh 0,4-1,9 giây khi 25 socket vào cùng lúc |
| Analytics DO lúc thử tải | 6.114 lần gọi DO (tin vào, mở socket, alarm), thời gian chạy khoảng 2,85 giây mỗi phút cho cả kênh, CPU khoảng 1,4 giây mỗi phút |
| Một người câu liên tục 2 phút (tab thật) | 48 `tt` và 2 presence: khoảng 25 tin/phút |
| Xả 50 tin/giây | bị bỏ tin rồi đóng 4429 sau khoảng 40 tin (0,8 giây); người khác cùng kênh vẫn nối, nhận `ra` |
| Token sai, không có chỗ, phiên của người khác, sai Origin | 4401, 4403, 4403, HTTP 403 |
| Loa từ trigger tới máy khác | khoảng 0,7 giây |
| Kiểm tốc độ `tt` (wrangler dev, script WebSocket tạm, hai khách ẩn danh khu `thu`) | đi bộ 126 ô/giây, cưỡi Siêu xe 300 ô/giây, bấm đi xa 1.000 ô với hai `tt` cách 8 giây, `tt` đầu, Tới chỗ bạn cách chỗ cũ khoảng 1.170 ô, `tt` client cũ: đều phát; nhảy 1.200 ô sau 0,6 giây, chạy liên tục 3 lần đi bộ (qua 1 tin rồi bỏ), xuống xe vẫn chạy 2,25 lần đi bộ (bỏ ở tin thứ 7), nối lại cùng phiên rồi nhảy 1.300 ô, `o` sai dạng: bỏ |
| Hai tab game thật `?rt=dev` (cùng map) | bấm đi, phím WASD, lên Siêu xe đi rồi xuống, Tới chỗ bạn cách khoảng 960 ô: tab kia nhận đủ 32/32 `tt`, không tin nào bị bỏ |

Hạn mức gói Workers Free (đặt lại 00:00 UTC): 100.000 request DO mỗi ngày, 13.000 GB-giây mỗi ngày.
Tin WebSocket vào tính 20 tin một request, tin ra miễn phí, mở socket 1 request, alarm 1 request.
Ước theo số đo [suy luận]: người chơi câu bình thường khoảng 25 tin/phút là khoảng 1.800 request mỗi ngày nếu online suốt ngày; mỗi kênh có người thêm khoảng 1.440 alarm mỗi ngày.
Vậy trung bình khoảng 50 người online cùng lúc (cả ngày, vài map) thì chạm 100.000 request/ngày; nếu ai cũng đi liên tục như thử tải (1,3 tin/giây) thì khoảng 16 người.
GB-giây không phải giới hạn: kênh 25 người gửi dồn chạy khoảng 2,85 giây mỗi phút, khoảng 4.100 giây x 128 MB = 525 GB-giây mỗi ngày.
Vượt hạn mức Free thì Worker trả lỗi tới 00:00 UTC (game rơi về Ngoại tuyến, chơi một mình); lên gói Workers Paid $5/tháng (1 triệu request, 400.000 GB-giây mỗi tháng, rồi $0,15 mỗi triệu request).

### Triển khai Worker

- Chạy thử: `cd choi-chung/cloudflare && npx --yes wrangler@latest dev --port 8787` rồi mở game với `?rt=dev` (chỉ ở localhost, nối `thoiGianThuc.urlDev`).
- Triển khai: `cd choi-chung/cloudflare && npx --yes wrangler@latest deploy` (wrangler đăng nhập đúng tài khoản trên); số liệu trong `du-lieu.json` được đóng gói lúc deploy, đổi `thoiGianThuc` thì deploy lại.
  Đo 2026-10-06: socket đang mở giữ qua 4 lần deploy (không rớt); tài liệu Cloudflare nói deploy có thể khởi động lại DO và đóng socket, khi đó client tự nối lại (socket rớt đo được nối lại sau khoảng 1,3 giây).
- Khoá loa: `python choi-chung/cong-cu/dat_khoa_rt.py` (đặt `LOA_KHOA` bằng `wrangler secret put` và ghi Vault); đổi URL Worker thì sửa `thoiGianThuc.url` rồi chạy lại.
- Xem: `npx --yes wrangler@latest tail xom-cau-realtime` (URL có token: chỉ người quản trị tài khoản xem), dashboard Workers & Pages, GraphQL `durableObjectsPeriodicGroups`.
- Quay về Supabase: một tab thì `?rt=sb`; cả game thì đặt `thoiGianThuc.duong` thành `"sb"` rồi deploy game.
  Hai đường không thấy nhau (khác kênh), nên đổi cho mọi người cùng lúc; code Supabase giữ tới khi bỏ hẳn.

## Ngân sách tin Supabase (`?rt=sb`)

Chỉ dùng khi quay về đường Supabase.
Mỗi tin Broadcast trong map N người tốn khoảng N sự kiện (một gửi và N-1 nhận).
Mỗi người có token bucket `suKienMoiPhutMotMap / N²`, kẹp `guiToiThieuMoiPhut..guiToiDaMoiPhut`; chỉ giữ trạng thái mới nhất đang chờ.
Dữ liệu hiện tại: 4.200 sự kiện trạng thái/phút/map, tối đa 60 tin/người/phút, sàn 6, dồn/nợ tối đa 3.
20 người cùng map không bị chia phòng: khi tất cả liên tục đổi trạng thái thì mỗi người khoảng 10,5 lần/phút, khoảng 5,7 giây/lần.
Free có trần khoảng 100 sự kiện/giây toàn project và 2 triệu sự kiện/tháng: 20 người liên tục di chuyển tiêu gần 4.200/phút riêng trạng thái, chưa kể chat/presence/loa.
Presence chỉ track khi hồ sơ đổi và cách ít nhất 8 giây; chat/biểu cảm/cá vừa câu được được nợ token để phản hồi nhanh.

## Chat, bạn bè và báo cáo

- Chat tối đa 80 ký tự; máy gửi lọc từ tục tiếng Việt, link, tên miền, số điện thoại và lời rủ ra ngoài, máy nhận lọc lại.
  Bảng từ `tuCam` so từ/cụm, không chặn chuỗi con như cá đù, lon bia.
  Phím Enter/nút chat, câu nói nhanh qua cùng đường chat, Q và 1-9/0 chọn câu nhanh.
  Cài đặt `chatMap` tắt thì không gửi/nhận và ẩn cả nút câu nhanh.
- Trigger `kiem_tin_chat`: đúng chỗ đang đứng, 1-80 ký tự, ít nhất 1,5 giây/câu, tối đa 4 câu/10 giây và 20 câu/phút, không lặp đúng câu trong 30 giây.
  Chat sống 30 ngày, câu nằm trong báo cáo đã được chụp riêng.
- Sáu biểu cảm pixel (phím 1-6), bóng 3 giây, tối đa mỗi 1,5 giây; người bị chặn không hiện biểu cảm/chat/vẫy.
- Kết bạn hai chiều, tối đa 100 bạn và 20 lời mời đang chờ; hai bên cùng mời thành bạn ngay.
  Từ chối thì một ngày không nhận lời mời lại; tên/bộ đồ/cấp từ `ho_so_cong_khai`.
  Bảng tải lại theo `banBe`, chỉ hiển thị map của bạn đang chơi, không số phòng.
- Chặn tối đa 200 người, lưu theo UID, bỏ tình bạn/lời mời hai chiều; lọc tại máy người chặn, không ẩn nhân vật trên cảnh.
- Báo cáo chỉ ghi, người chơi không đọc được, chọn `baoCao.lyDo`, mặc định chặn luôn.
  Máy chủ chụp 10 câu chat gần nhất trong map trong 15 phút, tối đa 5 báo cáo/giờ, mỗi người bị báo một lần/10 phút.
  Kiểm duyệt ở trang quản trị `quan-tri/` (khoá, đổi tên, xoá tin); báo cáo vẫn xem bằng SQL Editor, chưa phạt tự động.

## Lưu đám mây và luật gộp

Bảng `ban_luu` mỗi UID một dòng, `du` là đúng bản `gui-man.js.xuatS`, RLS chỉ chủ đọc/ghi/xoá.
`ghi_ban_luu` dùng số phiên bản optimistic; lệch phiên bản thì trả bản máy chủ để gộp rồi ghi lại.
Trigger tăng phiên bản và đặt giờ máy chủ, tối đa 256 KB, không ghi hai lần dưới 5 giây.
LocalStorage bản game `xom-cau:choi:v1`, meta đồng bộ `xom-cau:choi:may` chứa UID, phiên bản, bản gốc và mã nhận diện lần keepalive.
Local vẫn lưu mỗi 2 giây khi đổi; máy chủ khi đổi map, giỏ vơi, mỗi 3 phút có đổi, tab ẩn, mạng trở lại và đóng tab (keepalive dưới 60 KB).
Hai lần định kỳ cách ít nhất 20 giây; bản cũ chỉ ở máy tự đẩy lần đầu.
Mở game có phiên thì đọc trước nạp, chờ tối đa 3 giây; timeout/offline dùng bản máy rồi đồng bộ sau.
Chơi lại từ đầu xoá cả bản trên máy chủ, khoá ghi bản cũ; xoá chưa được thì meta đánh dấu cho lần sau.

Gộp ba chiều: bản máy A, máy chủ B, gốc lần đồng bộ trước G.
Đăng nhập tài khoản ở máy khách dùng bản người mới làm G, ưu tiên tài khoản cho trường không cộng dồn; khách chưa có tiến trình thì lấy nguyên B.
Bạn bè/chặn của UID khách khác không chuyển khi đăng nhập tài khoản cũ; đăng ký UID khách hiện tại thì giữ nguyên hết.

| Khoá | Luật |
| --- | --- |
| `xu`, `giayCau` | max(0,A+B-G). |
| `soMoi`, `vatLieu`, `soCon`, `demDanhHieu` | Như xu từng khoá. |
| `gio`, `beCa.ca` | Multiset theo nội dung: thêm mới ở hai bên giữ, bỏ/bán ở một bên thì bỏ phần đó. |
| Các Set như `daMo`, `doCo`, `canCo`, `skinCo`, `mapDaDen`, `danhHieuCo`, `moiMo` | Hợp. |
| `kyLuc`, `capCan`, `daBiet`, `gioToiDa`, `beCa.bac` | Lớn hơn. |
| `dotBien`, `soCaNhan` | Hợp từng loài/map, giữ mốc đã nhận. |
| `cap`, `kn`, `knMax` | Cấp cao hơn, bằng cấp thì kinh nghiệm cao hơn. |
| `nguoiMoi` | Bước/tiến độ xa hơn. |
| `viecNgay`, `donHang` | Ngày mới hơn; cùng ngày thì tiến độ cao hơn, đã nhận/giao giữ. |
| `thiCau` | `thang`, `top3` cộng phần đổi; `daNhan` lớn hơn. |
| `thuCung` | `co` (con đã mua) hợp; `ten` bên mới phủ bên kia; `no` lớn hơn từng con; `doAn` (phần hạt) như xu; `dang`, `demCa`, `tim` theo bản mới. |
| `nha`, `khoNoiThat` | Nhà ở bên nào cũng giữ, `cap` lớn hơn; `noiThat`, `tv`, `quyen` theo bản mới (bên mới chưa có nhà thì bên kia); kho nội thất lấy số lớn hơn từng món. Vào lại nhà thì món không vừa chỗ về kho. |
| Còn lại | Bản đổi sau cùng theo `luc_may`. |

Hai máy cùng tiêu một số xu thì xu sau gộp kẹp về 0 (không âm), cả hai món đã mua đều giữ.
Khu đã bật kinh tế máy chủ (mục dưới) thì bảng này chỉ còn áp cho phần không quan trọng; phần kinh tế máy chủ đè lên sau mỗi lần gộp.

## Kinh tế máy chủ

Thiết kế, bảng mọi chỗ máy từng tự khai và hàm thay thế: `tai-lieu/thiet-ke/kinh-te-may-chu.md`.
Xu, giỏ cá, sổ cá, đồ, mồi, cần, cấp do Postgres quyết; mỗi việc là một hàm `security definer` khoá dòng người chơi, kiểm điều kiện, giá lấy từ `kt_du_lieu`, ghi nhật ký `kt_nhat_ky`.
Bật theo khu: `cau_hinh` khoá `kinh_te_may_chu` `{ "khu": ["thu"] }`; khu chưa bật thì mọi hàm trả `kt-tat`, game tự tính như cũ (bản main đang chạy ở khu `that` không gọi hàm mới nào).
Bật cho khu `that` khi gộp main: `update public.cau_hinh set gia_tri = '{"khu":["thu","that"]}' where khoa = 'kinh_te_may_chu';` ngay sau khi deploy bản gộp.
Khi khu `that` đã bật, máy bỏ các khoá kinh tế khỏi `ban_luu` (`kinh-te.js` `boKhoa`); trước đó vẫn gửi đủ vì `ban_luu` dùng chung mọi khu.

| Bảng | Việc |
| --- | --- |
| `kt_nguoi` | Mỗi người mỗi khu một dòng: `xu`, `cap`, `kn`, `kn_max`, `du` (các khoá của `S`: `soMoi`, `vatLieu`, `canCo`, `capCan`, `skinCo`, `doCo`, `daMo`, `moiMo`, `kyLuc`, `soCon`, `dotBien`, `gioToiDa`, `demDanhHieu`...), `nhap` (bản lưu cũ và bản đã nhập). |
| `kt_ca` | Mỗi con cá một dòng (`cho` là `gio` hay `be`), `id` là id vé câu ra nó; máy giữ cùng id ở `k` của con cá trong `S.gio`. |
| `kt_ve` | Vé câu dùng một lần: loài, cm, mồi, ngữ cảnh máy báo, lúc phát, kết quả. |
| `kt_nhat_ky` | Mọi lệnh thành công và mọi lần từ chối (`ok`, `xu` đổi, `du` có lý do). |
| `kt_du_lieu`, `kt_troi_doi` | Số liệu sinh từ repo bằng `cong-cu/dong_bo_kinh_te.py`: loài, vật phẩm, NPC, sự kiện, con nước, lễ, hằng số `luat-cau.js`, nước của từng map; lịch Trời đổi 2 năm chạy đúng `luotTroiDoi` của `game/troi-doi.js`. |
| `kt_thi_cau`, `kt_thu_su_kien` | Điểm Thi câu do `xong_cau` ghi (dọn sau 2 ngày); lịch thử sự kiện ở khu `thu` chỉ ghi bằng SQL. |

- Người chơi chỉ đọc dòng của mình ở `kt_nguoi`, `kt_ca`; không ai ghi thẳng.
- Mỗi hàm trả `{ ok, loi?, s }`, `s` là ảnh kinh tế theo `kinhTe.khoa` của `du-lieu.json`; `game/kinh-te.js` xếp lệnh nối tiếp và chép `s` vào `S` khi không còn lệnh chờ.
  Việc chắc chắn (bán, thả, mua) máy tính trước để hiện ngay; việc có gieo (loài, cm, nâng cần) chờ máy chủ.
- Câu: phao rơi thì `bat_dau_cau(khu, map, nuoc, dep, phao, ngu_canh)` (đúng chỗ đang có ghế `cho_ngoi`, có cần, giỏ chưa đầy, nước có trong map, tối đa `veMoiPhut` vé mỗi phút, cách nhau `veCachGiay`), máy chủ gieo loài, cm theo luật `luat-cau.js` và trả vé; cá bỏ đi, chậm tay, giật sớm dùng tiếp vé đó.
  `xong_cau(ve, kq)`: vé của mình, một lần, quá `veHetGiay` thì hết hạn, cá lên sớm hơn `toiThieuGiay` theo bậc thì không nhận (đo bằng mô phỏng trận kéo với cần tốt nhất); vé mới mở khi vé cũ chưa xong thì vé cũ thành `bo`.
- `ban_ca`, `tha_ca` theo id con cá; `mua_moi`, `mua_can`, `mua_do` kiểm NPC bán món đó, cấp mở, đủ xu; `nang_can` máy chủ gieo thành/hỏng.
- `goi_nuoc`, `mua_thu`, `mua_hat`, `cho_an`, `mua_xe` kiểm NPC có việc đó (`quanNuoc`, `thuCung`, `xe` trong `npc/du-lieu.json`), chưa có, đủ xu; ly đang uống (`du.doUong`) và thú no (`du.thuCung.no`) lưu giờ hết hạn ms.
  `thu_nhat` (chó, gà, vịt nhặt đồ): số lượt = giờ thật từ lần nhặt cuối (`du.thuCung.nhat`, một mốc chung mọi thú) chia `net.giay`, cộng `kinhTe.thuNhat.saiGiay`, tối đa `toiDa`; chưa đủ một lượt thì từ chối `chua-toi-gio`; vịt cần ghế ở map đó.
  `thu_xin_ca` bỏ con cá Thường nhỏ mèo xin; `doi_rac` chỉ nhận rác thường trong giỏ, máy chủ bốc quà theo `ts` của `doiRac.qua`.
- `mua_nha`, `nang_nha`, `mua_noi_that` kiểm NPC bán nhóm `nha`, `noiThat`, cấp nhà, đủ xu; ghi `du.nha = { cap }`, `du.noiThatCo = { id: số món }`.
  Bảng `nha` không có cột khu: máy ở chế độ máy chủ ghi qua `ghi_nha(khu, ...)`, trigger `kiem_nha` so với dòng `kt_nguoi` của khu đó (khu đã bật); ghi thẳng bảng thì so với khu `that` khi `that` đã bật, chưa bật thì không kiểm (bản main ở `that` vẫn ghi như cũ).
  Có khu để so thì chủ phải có nhà đúng cấp và mỗi món bày không quá số đã mua.
- `tha_be`, `ra_gio` chuyển `kt_ca.cho` giữa giỏ và bể (không rác, loài có ảnh, bể chưa đầy theo `beCa.bac[].sucChua`, giỏ chưa đầy); `nang_be` trừ `beCa.bac[].xu`.
- `don_hom_nay` bốc đơn bà Sáu một lần mỗi ngày việc (`kt_hom_nay`): loài của map trong `kinhTe.mapMo` đã tới (`du.mapDaDen`) hoặc đang có ghế, có ảnh, không chỉ ra trong sự kiện, theo `datHang`.
  `giao_don(khu, npc, viTri, ca)`: con cá của mình đúng loài, món chưa giao, đơn đúng ngày; trả giá chợ nhân `heSo` tròn 5 xu, đủ đơn lần đầu thì cộng `thuongDu`.
- Việc (`nhan_viec(khu, loai, id)`, `20261006160000_kinh_te_viec.sql`): máy chủ đếm tiến độ từ `kt_nhat_ky` thành công của người đó (`cau` kq `duoc` cho `cauDuoc`, `ban`, `muaMoi`, lượt câu có kéo cho `buoc` keo) theo đúng bộ lọc `dieuKien` như `khop` của `game/nhiem-vu.js`, đủ thì cộng `thuong` (`rieng.kt_thuong`, như `nhanThuong`).
  Chuỗi `nguoiMoi`, `buoiDau`, `kheNut` (`du.<chuỗi> = { buoc, tu }`): `id` phải là bước đang làm, đếm từ `tu` (lúc nhận bước trước); xong chuỗi người mới thì buổi đầu, khe nứt bắt đầu đếm.
  Việc ngày: `id` phải nằm trong `kt_boc_viec(kt_hom_nay())` (cùng thuật toán `bocViec`, đổi lúc 5 giờ VN), đếm từ đầu ngày việc; việc lễ chỉ khi lễ đang có, đếm từ đầu ngày làng; `du.viecNgay = { ngay, ds: [{ id, le? }] }` là việc đã nhận, mỗi việc mỗi ngày (việc lễ mỗi ngày lễ) một lần.
  Việc chỉ ở giao diện (`noiChuyen`, `moMan`, `dungKyVat`) máy chủ tin máy, mỗi bước một lần.
  Từ chối: `chua-xong` (kèm `dem`, `so` máy chủ đếm), `sai-buoc`, `nhan-roi`, `viec-sai`, `khong-phai-hom-nay`, `het-le`, `chua-xong-huong-dan`.
  `bo_qua_huong_dan(khu)` cộng cần và mồi của các bước người mới còn lại.
  Thứ tự việc, giờ đổi ngày lấy từ khoá `viec` của `kt_du_lieu` (`dong_bo_kinh_te.py` đọc `npc/du-lieu.json` theo thứ tự file và hằng số của `nhiem-vu.js`).
- Danh hiệu: `rieng.kt_luu` gọi `kt_xet_danh_hieu` trước khi ghi, nên sau mỗi lệnh máy chủ xét mọi danh hiệu chưa có theo `vp.danhHieu` (như `danh-hieu.js`), đạt thì ghi `danhHieuCo`, cộng `thuong`, ghi nhật ký `danhHieu` (khoảng 5 ms mỗi lệnh).
  Nơi gọi phải dùng dòng trả về (`r := rieng.kt_luu(r)`): ghi lại bằng `r` cũ thì danh hiệu vừa đạt bị thưởng lần nữa.
- Map đã đến (`du.mapDaDen`): trigger `kt_den_map` trên `cho_ngoi` (vào map) và `kt_luu` (chỗ đang ngồi còn hạn) thêm map có trong `nuocMap`.
- Mốc sổ cá `nhan_so_ca(khu, map, moc)`: số loài của map trong `daMo` đủ mốc (`het` là đủ hết loài), mỗi mốc một lần (`du.soCaNhan`).
- Quà quản trị ở khu đã bật: `nhan_qua(khu)` ghi `qua_da_nhan` như `nhan_qua()` rồi cộng xu (tối đa 1.000.000), mồi, vật liệu (mỗi món tối đa 9.999, id có trong dữ liệu), đồ phát hành vào `kt_nguoi`, ghi nhật ký `qua`; máy chỉ báo, đổi tên vẫn ở máy.
- Nhập bản lưu cũ: lần đầu `kt_vao` ở một khu đọc `ban_luu` của người đó một lần, kẹp trần (`kinhTe.nhap`: xu tối đa `xuGoc + xuMoiGio` x giờ câu, không quá `xuToiDa`; mồi, vật liệu tối đa `soToiDa`; chỉ id có trong dữ liệu); tài khoản quản trị không trần xu, cấp.
- Thi câu (`kt_thi_cau`, mỗi người mỗi vòng một dòng giữ con nặng nhất): `xong_cau` ghi khi con cá đúng `thi.loai`, `thi.nuoc`, map thi, lúc vòng đang mở (cân nặng `a*cm^b`).
  `bang_thi_cau(khu, map, vong)` chỉ đọc: người thật cộng `thi.nguoiGia.so` người câu giả, mỗi người 0 tới `caToiDa` con cá thi, lúc câu và cm băm từ khu, sự kiện, vòng (cm như `layCa`, mũ `MU_CM`), chỉ hiện con đã câu tới lúc xem; nặng hơn đứng trên, bằng thì ai câu trước.
  `nhan_thuong_thi(khu, map, vong)`: phải có điểm, vòng đã hết 1 giây, chưa nhận; xếp hạng trên cùng bảng đó, cộng `thi.thuong[hạng].xu`, đếm `thiCau.top3`, `thiCau.thang`, ghi `thiCau.daNhan`; từ chối `khong-co-diem`, `chua-chot`, `da-nhan`, `khong-co-thi`.
  Thử ở khu `thu`: `insert into public.kt_thu_su_kien values ('thu', 'thi-cau-ho-son', 90, now() + interval '2 hours')` cho máy chủ cùng lịch với `?suKien=thi-cau-ho-son:90` (chỉ ghi bằng SQL, người chơi không tự mở vòng được); xong thì xoá dòng.
- Cá to hôm nay ở khu đã bật: `xong_cau` ghi `ca_to_nhat` (không giới hạn 3 giây); ghi thẳng từ máy (`ghi_ca_to`, REST) bị `ca-to-may-chu` khi khu `that` đã bật hoặc người đó có dòng `kt_nguoi` ở khu đã bật (bảng không có cột khu, bản main ở `that` vẫn ghi như cũ).
- Loa toàn xóm ở khu đã bật: trigger `kiem_loa_xom` đòi vé `duoc` của người đó cùng map, loài, cm trong 10 phút, chưa loa con đó (`ca khong co that`).
- Ngoại tuyến: `?mang=0` là "Chơi thử ngoại tuyến" với bản lưu riêng `xom-cau:choi:ngoai-tuyen` (chép từ bản thật lần đầu, không bao giờ lên máy chủ); đang chơi mà mất mạng thì quăng câu, bán, mua báo mất mạng, không xếp hàng lệnh.
- Kiểm luật hai bản: `python choi-chung/cong-cu/thu_kinh_te.py [N]` so phân bố `rieng.kt_chon_loai` với `chonLoai` của JS và gieo thử mọi map, mọi loại nước.
- Đổi dữ liệu loài, vật phẩm, NPC, sự kiện, nước của map thì chạy `python choi-chung/cong-cu/dong_bo_kinh_te.py`.

## Sự kiện, cá to, con nước và loa

- `suKien`: lịch lặp theo `lechPhut + k*chuKyPhut`, giờ máy chủ `gio_may_chu`, chip đếm ngược và loa.
  Bến Cây Gạo có Đò cập bến tăng cá lòng tong trong vùng; Hồ Son có thi cá lớn; Đồi Thông có Cá hồi vượt thác (cá hồi vân gấp 3 ở vực, Thần Thác Bạc chỉ ra trong giờ).
  `caNhay` (tuỳ chọn, `{ loai, so }`) cùng `vat`: trong giờ sự kiện `so` con `loai` nhảy lên ở chân vật đó (cá hồi trên Thác Bạc, `game/su-kien.js`), chỉ là hình, không gửi qua mạng.
  Thi theo vòng chung map, cân nặng `a*cm^b`, điểm trong presence/Broadcast; danh sách dự thi chốt lúc mở vòng (mình và người câu giả của map thi lúc đó; người thật vào giữa vòng vẫn được tính), nên hạng đã hiện không bị xoá khi có người thật vào; hết giờ thì bảng ghi "Đang chốt" tới khi có Kết quả (sau `chotGiay`), thưởng theo hạng trên cùng bảng.
  Bảng Thi câu bấm được: chưa có điểm của mình hoặc đang học câu, mở bảng (`#gui.tap-trung`) thì thu thành chip một dòng (tên, giờ), bấm để mở hay thu.
- Cá to hôm nay dùng `ngay_vn`, `loai_ca`, `ghi_ca_to`, `ca_to_hom_nay`; trigger kiểm đúng loài/map/cỡ, RLS chỉ ghi kỷ lục của mình, pg_cron dọn ngày cũ.
- `conNuoc` sông Bến Cây Gạo/Phố Cầu Son: chu kỳ 30 phút, lớn 15 phút, lệch 7; nước lớn ưu tiên cá hiếm/cỡ lớn, nước ròng nhiều rác; hồ/ao không đổi.
- `loa_xom`: cá Huyền Thoại/Thần Thoại đủ cỡ đúng map, có chỗ; một người 1 loa/phút, 10/giờ, toàn khu 6/phút, tồn 7 ngày.
  Cùng map đã nghe qua cá giơ tay thì không đọc hai lần; Thần Thoại viền vàng, đọc lâu và thêm bảng tin.
- `leHoi`: lịch lễ Việt Nam đã quy đổi sang ngày dương cho 2026 tới 2030 (`ds[].lich` là các khoảng `[đầu, cuối]`), game không tính âm lịch trên máy.
  Ngày lễ đổi lúc 0 giờ Việt Nam (`muiGio` 7, `gioDoi` 0): Tết Nguyên Đán là mùng 1 tới hết mùng 3, Tết Đoan Ngọ mùng 5 tháng 5, Trung Thu rằm tháng 8, Tết Dương Lịch 1 tháng 1.
  Mỗi lễ có `loa` (tin loa phường đọc một lần mỗi ngày mỗi map), `moTa` và `vat` (id vật trang trí trong thư viện `map/thu-vien/`, game đặt lên map khi tới dịp).
  Loài lễ (`sinh-vat/du-lieu.json`, `map: "le-hoi"`, trường `le`) ra ở mọi vùng nước trong dịp đó; việc ngày `loai: "le"` của Ông Ba (`npc/du-lieu.json`) và đồ mặc có `le` (`vat-pham/du-lieu.json`, chưa có món nào) chỉ hiện đúng dịp.
  Chợ phiên cuối tuần của Ông Ba (`choPhien` trong `npc/du-lieu.json`) chọn nhóm cá theo tuần, cùng giá cho mọi người.
  Đọc lịch ở `game/lich-le.js` (hàm thuần, thử bằng `?ngay=YYYY-MM-DD`), nối vào game ở `game/le-hoi.js`.

## Máy chủ và vận hành

Project `xom-cau`, ref `ydsochspzftcoofghezz`, Singapore; khoá publishable trong JSON là công khai, service/JWK/token quản trị không vào repo.
Migration `20261003140000_tai_khoan_ten.sql` thêm credentials/sessions/rate limit, `20261003141000_the_gioi_chung.sql` cắt phòng, `20261004100000_tach_nhip_lam_moi.sql` tách khoá đếm làm mới/đăng xuất, `20261005100000_loi_js.sql` báo lỗi JS, `20261005110000_quan_tri.sql` quản trị (khoá, quà, công tắc, loa admin), `20261005120000_thong_ke.sql` sự kiện chơi và `tk_*`, `20261006100000_cloudflare_realtime.sql` kiểm chỗ cho Worker và loa qua `pg_net`; migration cũ là lịch sử triển khai, không sửa lại.
Đẩy: `npx supabase@latest db push --linked`, migration mới phải xếp sau mốc remote mới nhất.
Function: `npx supabase@latest functions deploy tai-khoan --project-ref ydsochspzftcoofghezz --no-verify-jwt --use-api`.
Gateway verification tắt chỉ cho function này vì login/refresh chưa có JWT; đăng ký tự kiểm token khách và mọi thao tác kiểm credentials/refresh trong máy chủ.
Secret `XOMCAU_SIGNING_JWK` là JWK ES256 riêng khớp kid của signing key project; chỉ quản trị đặt qua Management API/Dashboard, không chép vào lệnh lịch sử hay file repo.
Auth anonymous bật, giới hạn 100 khách mới/giờ/IP, private-only Realtime bật.
Cron xoá khách không dùng quá 30 ngày; đăng ký đánh dấu `auth.users.is_anonymous=false` nên không bị dọn như khách.
Cron riêng dọn refresh hết hạn và bộ đếm cũ, không lưu mật khẩu rõ hay payload đăng nhập trong log.
Thay loài/cỡ/bậc thì chạy `python choi-chung/cong-cu/dong_bo_loai_ca.py`.

## Vận hành và quản trị

Số nhịp ở `vanHanh` của `du-lieu.json`: gom lỗi `loiGomGiay`, tối đa `loiToiDaPhien` dấu lỗi mỗi phiên, lô sự kiện `skLoGiay`, nhịp phiên/fps `phienPhut`, đọc quà và công tắc `quaPhut`.
Mọi thứ dưới đây tắt lúc `?mang=0` (`choi.js` chỉ gọi `batVanHanh` khi có lưu mây).

- Báo lỗi tự động (`game/van-hanh.js`, không có nút trong game): mọi lần `ghiLoi` của `choi.js` (window `error`, `unhandledrejection`, ảnh/JSON nạp lỗi, các chỗ bắt lỗi khác) vào hàng đợi, gộp lỗi trùng, sau 5 giây gửi `ghi_loi(p_phien, p_phien_ban, p_thiet_bi, p_lo)`; rời trang thì gửi `keepalive`.
  Gửi: tin (500 ký tự), stack (2 KB), map, thiết bị (điện thoại/máy tính, cỡ cửa sổ, DPR, user agent rút gọn), phiên bản (ETag/Last-Modified của `game/choi.js`); không gửi chat, tên, mật khẩu.
  Bảng `loi_js`: khách chưa có phiên cũng gửi được (uid null); trùng (tin + dòng đầu stack) cùng phiên trong 1 giờ thì cộng `dem`; trần 20 dấu mỗi phiên, 60 dòng mới mỗi uid mỗi giờ, 3000 dòng mới mỗi giờ toàn bảng; chỉ admin đọc (`qt_loi`); cron dọn sau 60 ngày.
  Thử: `?thuLoi=1` ném một lỗi sau 3 giây.
- Thống kê (`ghiSuKien` trong `game/van-hanh.js`): `vao_game` (máy, cỡ màn), `dang_ky` (UID khách thành tài khoản), `nguoi_moi_buoc` (id bước vừa xong), `phien` (mỗi 5 phút, số phút tab đang hiện), `cau_duoc` (loài, bậc, map), `ban` (xu), `mua` (xu giảm, màn đang mở), `doi_map`, `tai_xong` (ms tới hết màn tải), `fps` (trung bình 5 phút).
  Gửi lô mỗi 60 giây và lúc rời trang qua `ghi_su_kien(p_lo)` (cần phiên; trần 120 dòng mỗi phút mỗi uid, `du` tối đa 300 byte); bảng `su_kien_choi` chỉ admin đọc qua `tk_*`; cron dọn sau 120 ngày.
  `cau_duoc`, `ban` lấy từ móc `ngheSu` của `game/nhiem-vu.js`; còn lại theo dõi `S` mỗi 2 giây.
- Quà, công tắc, khoá (`game/qua-tang.js`): lúc vào game và mỗi 5 phút đọc bảng `cau_hinh` (ai cũng đọc) và gọi `nhan_qua()`.
  `nhan_qua` ghi `rieng.qua_da_nhan` (khoá chính quà + uid) rồi trả quà mới, nên mỗi quà một lần dù nhiều máy; game cộng xu, mồi, vật liệu (`nhanThuong`), đồ (`doCo`), đổi `S.ten` (`doiTen`), lưu ngay và báo "Quà từ Xóm Câu".
  Khu đã bật kinh tế máy chủ thì game gọi `nhan_qua(khu)` qua `kinhTe.lenh`: máy chủ cộng quà, game chỉ báo (mục Kinh tế máy chủ).
  `cau_hinh`: `nuoc_xoay { map, tu, den }` (`datXoayQt` trong `troi-doi.js` ép lượt kiểu xoáy), `nhan_xu_ban { he_so, den }` (`ketHeSoBanQt` trong `gui-man.js`, chỉ khi bán cho NPC), `bao_tri { tin, den }` (thông báo và bảng tin).
- Khoá (`rieng.khoa`): `tai_khoan_xu_ly` trả `bi-khoa` kèm lý do, hạn sau khi đúng mật khẩu (đăng nhập) hoặc đúng phiên (làm mới), Edge Function trả 403 `{ loi: 'bi-khoa', lyDo, denLuc }`; `kiem_tin_chat`, `kiem_loa_xom` từ chối `bi khoa`.
  Game: đăng nhập báo lý do; làm mới bị khoá thì `may-chu.js` coi như phiên hết hạn (`phienHetHan().khoa`) và báo khoá, vẫn chơi trên máy; chat báo "Tài khoản đang bị khoá chat"; `nhan_qua` trả `khoa` để báo cả khách bị khoá.
- Loa admin: `loa_xom` thêm cột `qt`, `tin` (client không có quyền ghi); `qt_loa` chèn dòng `qt`, trigger bỏ giới hạn nhịp, phát `{ qt: true, t }` vào `loa:<khu>` (Supabase và DO loa); `loa-xom.js` đọc "Loa xóm: ..." viền vàng mọi map.
- Trang quản trị và các RPC `qt_*`, `tk_*`: `quan-tri/README.md`.

## Sao lưu và khôi phục

- `python choi-chung/cong-cu/sao_luu.py`: dump dữ liệu (không schema) các bảng `public`, `rieng` và `auth.users`, `auth.identities` bằng COPY qua psycopg (máy không có Docker cho `supabase db dump` hay `pg_dump`), bỏ bảng tạm và thống kê (`cho_ngoi`, `nhip_dang_nhap`, `loi_js`, `su_kien_choi`).
  Ra `C:\Users\Administrator\.xomcau\sao-luu\YYYY-MM-DD.sql.gz` (ngoài repo: bản dump có băm mật khẩu), giữ 14 bản mới nhất, log một dòng mỗi lần ở `sao-luu\nhat-ky.txt` (lỗi cũng ghi).
  Cần `pip install "psycopg[binary]"`, mật khẩu DB ở `~/.xomcau/supabase-db-password.txt`, kết nối pooler `aws-0-<region>.pooler.supabase.com:5432` theo `~/.xomcau/supabase.json`.
- Đặt lịch mỗi ngày 3h sáng (Windows Task Scheduler, tên `XomCau sao luu`, máy tắt thì chạy bù khi bật): mở PowerShell bằng "Run as administrator" rồi `powershell -ExecutionPolicy Bypass -File choi-chung\cong-cu\dat_lich_sao_luu.ps1`.
  Máy khác: cài Python, `psycopg[binary]`, chép thư mục `~/.xomcau` (mật khẩu DB, `supabase.json`), chạy lại script đặt lịch. Không dùng GitHub Actions (repo có thể công khai, bản dump chứa băm mật khẩu).
  Terminal không có quyền quản trị bị "Access is denied" khi đặt lịch.
- Khôi phục (ghi thẳng vào DB thật, cần `--dong-y`): `python choi-chung/cong-cu/sao_luu.py --khoi-phuc <file.sql.gz> --xoa-truoc --dong-y` truncate các bảng có trong bản sao lưu rồi nạp lại, đặt lại sequence, chạy với `session_replication_role = replica` để trigger kiểm tra không chặn.
  Thêm `--thu` để chạy hết trong một giao dịch rồi rollback (kiểm file, DB không đổi). File cũng là SQL dạng psql: `gunzip -c <file> | psql "<url pooler>"` (cần làm trống bảng trước).
  Đã thử 2026-10-05: sao lưu 17 bảng (17 KB), `--thu` nạp lại được.

## Gỡ lỗi và kiểm tra tích hợp

- `?mang=0`: ngoại tuyến; `?khu=that`: môi trường thật ở localhost; `?map=id&moi=ten`: link map chung.
- `?rt=sb`: kênh người chơi qua Supabase Realtime; `?rt=dev` (chỉ localhost): Worker chạy bằng `wrangler dev` ở `thoiGianThuc.urlDev`.
- `?suKien=id:giây`, `?conNuoc=lon|rong`: thử lịch/pha nước ở máy phát triển.
- `xomCau.choiChung.nguoiThat()`, `.denMap({map,ten})`, `.mang.map`, `.mang.thongKe()` (`duong` là `cf` hay `sb`).
- `xomCau.taiKhoan.nguoi()` -> `{id,tenDangNhap,anDanh}`, `.capNhat()`.
- `xomCau.luuMay.trangThai()`, `.day(lyDo)`; `gop` trong `luu-may.js` là hàm thuần.
- Kiểm cuối cùng do coordinator chạy: chơi khách rồi đăng ký UID không đổi, logout/login máy khác lấy đúng tiến trình, sai mật khẩu và tên không tồn tại cùng lỗi, trùng tên không ghi đè, save người khác bị RLS chặn, 20 client cùng map cùng presence.

## Chỗ còn yếu

Kinh tế máy chủ mới bật cho khu `thu`; ngữ cảnh câu máy tự khai (điểm phao trong vùng sự kiện, trong vòng xoáy, quăng đẹp, loại nước) chỉ được kiểm hợp lệ, không kiểm vị trí thật, nên người sửa JS chọn được điều kiện tốt nhất đang có thật (không tạo được cá ngoài luật).
Thấy loài ngay khi phao rơi: bỏ vé để chọn lại loài chỉ bị giới hạn tốc độ vé chặn, vé `bo` hiện ở trang Quản trị, chưa phạt tự động.
Một lượt gieo loài tốn khoảng 30 ms CPU của Postgres (luật viết bằng plpgsql trên jsonb); đông người cần đo lại.
Đường Cloudflare: chỗ trong map chỉ kiểm lúc mở socket; khách bị chủ nhà đổi quyền vẫn ở kênh tới khi máy họ thấy `giu_cho` trả false (như RLS Realtime cũ), DO chưa tự đuổi.
Kiểm tốc độ `tt` chỉ chặn hết khi bật `batBuoc` (trước đó client sửa bỏ `o` vẫn qua như client cũ); `o` do máy tự khai nên chỉ chặn dịch chuyển, chạy nhanh lộ liễu, không chặn khai chỗ giả đi đúng tốc độ.
Phần dồn 20 giây cho phép đứng yên rồi nhảy một lần tới khoảng 3.280 ô (đi bộ), tốc độ trung bình dài hạn vẫn không quá 1,3 lần đi bộ (hay xe); DO không có bản đồ va chạm nên đi xuyên tường, nước đúng tốc độ không bị bắt; `xe` trong hồ sơ không kiểm người đó có xe; `x,y` trong hồ sơ không kiểm (người nhận chỉ dùng trước `tt` đầu).
JWT đi trong query của URL WebSocket (log Worker, `wrangler tail` thấy được; JWT sống tối đa 1 giờ); người bị chặn vẫn lọc tại máy nhận, DO chưa bỏ tin theo danh sách chặn.
Hai đường truyền không thấy nhau: lỡ để một phần người chơi `?rt=sb` thì họ ở kênh riêng.
Loa trên Cloudflare phụ thuộc Vault `rt_url`, `rt_loa_khoa` khớp secret `LOA_KHOA`; lệch thì Worker trả 401 và chỉ người `?rt=sb` nghe loa.
Gói Workers Free hết 100.000 request trong ngày thì kênh người chơi lỗi tới 00:00 UTC (game chơi một mình); chưa có cảnh báo tự động.
Đường Supabase (`?rt=sb`): RLS Realtime kiểm lúc vào kênh/token đổi, không giới hạn mỗi Broadcast từ client sửa code; chat có giới hạn thật tại máy chủ ở cả hai đường.
Chưa có CAPTCHA, lấy lại mật khẩu, đổi mật khẩu hoặc xoá tài khoản.
Lịch sao lưu 3h sáng chưa đặt trên máy làm game (2026-10-05): terminal agent không có quyền quản trị, cần chạy `dat_lich_sao_luu.ps1` một lần bằng PowerShell quản trị.
Refresh token trong localStorage cần giữ XSS-free; không có cookie HttpOnly vì game tĩnh dùng trực tiếp JWT cho Supabase.
Gộp khoá mới mặc định theo thời điểm: thêm luật nếu là bộ đếm, giỏ sau gộp có thể vượt sức chứa.
Nhiều người chung một IP (NAT) dùng chung hạn mức 30 lần đăng ký/đăng nhập mỗi 15 phút; làm mới phiên không còn tính vào đó, nhưng một lớp học cùng đăng nhập một lúc vẫn có thể chạm trần.
Hạn mức 10 lần mỗi tên cho phép người khác cố tình nhập sai để khoá đăng nhập một tên trong 15 phút (đổi lại chống dò mật khẩu).
Người đã gắn email ở bản thử C4 (chỉ tài khoản thử) không đăng ký tên được: Edge Function chỉ nhận phiên khách ẩn danh.
