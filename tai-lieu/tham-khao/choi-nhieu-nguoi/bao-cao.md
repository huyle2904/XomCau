# Chơi nhiều người cho Xóm Câu: Supabase Realtime, thiết kế đồng bộ, an toàn chat

Ngày khảo sát: 2026-10-02.
Phạm vi: chỉ nghiên cứu, không sửa code game; thiết kế chơi nhiều người hiện có ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 5.
Quy ước: [ĐÃ KIỂM] là đã đọc trong nguồn có link, hoặc đã đo và ghi cách đo; [SUY LUẬN] là suy luận, ước lượng hoặc đề xuất.
Giá, hạn mức, phiên bản đọc ngày 2026-10-02 và có thể đổi.
Không có khoá, mật khẩu hay token nào trong file này.
Phần pháp lý (mục 4.4) chỉ tóm tắt nguồn công khai, không phải tư vấn pháp lý.
Nghiên cứu về vòng chơi và nội dung của các game câu cá khác ở `tai-lieu/tham-khao/game-cau-ca/bao-cao.md`.

## 0. Kết luận

### 0.1 Kiến trúc đề xuất

- Supabase giữ phần tài khoản và lưu trữ: đăng nhập ẩn danh có Cloudflare Turnstile, nâng lên email hoặc Google sau; Postgres có RLS cho hồ sơ, tiến trình, nhật ký cá, chat đã gửi, báo cáo, danh sách chặn, án phạt chat [SUY LUẬN].
- Phòng chơi (thấy nhau, đi lại, câu, biểu cảm, chat thời gian thực) chạy trên Cloudflare Durable Objects: mỗi phòng một Durable Object giữ WebSocket của cả phòng bằng Hibernation API, nhận tin, kiểm tra, rồi phát cho mọi người trong phòng [SUY LUẬN].
- Lý do chính: Supabase Realtime đếm mỗi lần gửi là 1 tin gửi cộng 1 tin cho mỗi người nhận, nên một lần gửi trong phòng 25 người tốn 25 tin, và chi phí cả phòng tăng theo bình phương số người [ĐÃ KIỂM cách đếm, mục 1.1].
- Durable Objects không tính tin gửi ra và tính tin nhận vào theo tỉ lệ 20:1, nên chi phí gần như không phụ thuộc số người nhận [ĐÃ KIỂM, mục 2.2].
- Cùng một phòng 25 người chơi suốt 24/7 với giao thức tiết kiệm ở mục 3: Supabase Realtime Pro tắt trần chi khoảng $1.360-1.900 mỗi tháng, Durable Objects khoảng $5,15 mỗi tháng [SUY LUẬN từ giá ĐÃ KIỂM, mục 3.10].
- Supabase Realtime gói Free chỉ cho 100 tin mỗi giây cho cả project: một phòng 25 người chỉ gửi được 4 lần mỗi giây cộng lại, tức mỗi người 1 lần mỗi 6 giây; quota 2 triệu tin mỗi tháng hết sau khoảng 2-3 giờ phòng đầy [SUY LUẬN từ hạn mức ĐÃ KIỂM].
- Durable Object giữ trạng thái phòng trong bộ nhớ nên làm được việc Broadcast của Supabase không làm được: người vào sau nhận một ảnh chụp cả phòng, giới hạn tốc độ và lọc chat theo từng tin, bỏ tin của người bị chặn theo từng người nhận, giữ chỗ khi rớt mạng [SUY LUẬN].
- Trên Supabase Realtime, RLS chỉ chạy lúc vào kênh, nên một client xấu có thể xả tin vượt 100 tin mỗi giây của cả project và làm mọi người bị ngắt; với Durable Object, server cắt được người xả ngay ở tin đầu tiên vượt mức [SUY LUẬN từ mục 1.7 và 1.2].
- Xác thực không cần gọi Supabase mỗi lần: project xom-cau đã dùng khoá ký JWT bất đối xứng ES256 (đo: JWKS trả đúng một khoá EC P-256), nên Worker kiểm token bằng JWKS công khai [ĐÃ KIỂM, mục 1.13].
- Client vẫn không cần bundler: WebSocket thuần (hoặc `partysocket` khoảng 6 KB gzip) và supabase-js ES module từ jsDelivr `+esm` khoảng 77 KB gzip, hoặc bản UMD khoảng 55 KB gzip; chỉ phần server (Worker) dựng bằng `wrangler` [ĐÃ KIỂM số đo, mục 1.11 và 2.3].
- Màn xe buýt khi chuyển map đã phủ kín ít nhất 1,5 giây, đủ che việc rời phòng cũ và vào phòng mới (vào kênh đo được 160-370 ms) [ĐÃ KIỂM `game/README.md` và số đo mục 1.13].
- Phương án chỉ dùng Supabase, nếu người dùng muốn thử ngay mà không mở tài khoản Cloudflare: Supabase Realtime cho bản thử kín, phòng tối đa 8 người, giao thức ý định ở mục 3; vừa gói Free khoảng 18-25 giờ chơi của một phòng 8 người mỗi tháng [SUY LUẬN, mục 3.10].
- Dù chọn đường nào: viết một lớp mạng (ví dụ `game/mang.js`) tách giao thức (loại tin, nội dung) khỏi đường truyền, để đổi từ Supabase Realtime sang Durable Objects chỉ phải sửa một file [SUY LUẬN].

```mermaid
flowchart LR
  G["Game trong trình duyệt<br/>(file tĩnh trên Vercel)"]
  SB[("Supabase<br/>Auth + Postgres + RLS")]
  W["Cloudflare Worker<br/>kiểm JWT qua JWKS"]
  DB["DO Danh bạ phòng<br/>(mỗi map một cái)"]
  P["DO Phòng<br/>ben-ong-ba:1, :2..."]
  G -- "HTTPS: đăng nhập, lưu tiến trình, báo cáo, chặn" --> SB
  G -- "WebSocket: đi, câu, biểu cảm, chat" --> W
  W --> DB
  W --> P
  P -- "ghi chat, cá hiếm (gộp từng lô)" --> SB
```

### 0.2 Con số giới hạn cần nhớ

| Thứ | Free | Pro ($25/tháng) | Nguồn |
| --- | --- | --- | --- |
| Supabase Realtime: kết nối đồng thời | 200 | 500 (tắt trần chi: 10.000) | [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits) |
| Supabase Realtime: tin mỗi giây cả project (gửi + nhận) | 100 | 500 (tắt trần chi: 2.500) | [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits) |
| Supabase Realtime: tin mỗi tháng | 2 triệu | 5 triệu, rồi $2,50 mỗi 1 triệu | [ĐÃ KIỂM] [realtime-messages](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-messages) |
| Supabase Presence: tin mỗi giây cả project | 20 | 50 | [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits) |
| Supabase Presence: lần gọi `track`/`untrack` mỗi client mỗi 30 giây | 5 | 5 | [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits) |
| Supabase Broadcast: cỡ một tin | 256 KB | 3.000 KB | [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits) |
| Supabase Auth: đăng nhập ẩn danh mỗi IP | 30 mỗi giờ | 30 mỗi giờ (chỉnh được) | [ĐÃ KIỂM] [rate-limits](https://supabase.com/docs/guides/auth/rate-limits) |
| Supabase: MAU, CSDL, egress | 50.000 MAU, 500 MB, 5 GB | 100.000 MAU, 8 GB, 250 GB | [ĐÃ KIỂM] [pricing](https://supabase.com/pricing) |
| Supabase Free: tạm dừng project | sau 7 ngày ít hoạt động | không dừng | [ĐÃ KIỂM] [free-project-pausing](https://supabase.com/docs/guides/platform/free-project-pausing) |
| Durable Objects: request | 100.000 mỗi ngày | gói Workers Paid $5: 1 triệu mỗi tháng, rồi $0,15 mỗi triệu | [ĐÃ KIỂM] [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/) |
| Durable Objects: tin WebSocket | tin vào tính 20 tin = 1 request, tin ra miễn phí | như bên trái | [ĐÃ KIỂM] [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/) |
| Durable Objects: thời gian chạy | 13.000 GB-giây mỗi ngày | 400.000 GB-giây mỗi tháng, rồi $12,50 mỗi triệu | [ĐÃ KIỂM] [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/) |

### 0.3 Thiết kế đồng bộ tóm tắt

- Gửi ý định, không gửi khung hình: bấm đi gửi một tin chứa cả đường đi A*, đi bằng phím gửi khi đổi hướng và một lần sửa mỗi giây, câu cá gửi theo mốc (quăng, kéo, được hoặc tuột), người nhận tự diễn lại bằng chính code va chạm và vòng câu của game [SUY LUẬN, mục 3.3-3.5].
- Ước khoảng 20-28 tin gửi mỗi người mỗi phút (0,34-0,47 tin mỗi giây); phòng 25 người khoảng 500-700 tin gửi mỗi phút [SUY LUẬN, mục 3.10].
- Người nhận vẽ người khác chậm hơn thực khoảng 60 ms (đo được một chiều client tới client 56-72 ms), tức lệch khoảng 7-9 ô ở tốc độ 126 ô/giây, nhỏ so với người cao 57 ô [ĐÃ KIỂM số đo, SUY LUẬN hệ quả].
- Câu được cá: người câu gửi `duoc` có id cá và cm; cá Quý hiện chữ bay và bảng tin, cá từ bậc Huyền Thoại trở lên thì server đọc loa cho cả phòng (với nhịp câu hiện tại, phòng đầy ra khoảng 1,8 con Quý trở lên mỗi phút, đọc loa hết sẽ thành ồn); về sau server tự gieo kết quả để chống gian lận [SUY LUẬN, mục 3.6].
- Vào phòng theo đúng luật ở thiết kế mục 5 (phòng của bạn, giữ số phòng cũ, phòng đông nhất còn ít nhất 25% chỗ, mở phòng mới), phòng 25 chỗ cộng 3 chỗ mềm cho bạn bè [SUY LUẬN, mục 3.2].
- Rớt mạng: game vẫn chơi được một mình, tự nối lại theo bậc 1, 2, 5, 10 giây; server giữ chỗ 30 giây, người khác thấy nhân vật mờ đi thay vì biến mất rồi hiện lại [SUY LUẬN, mục 3.9].

### 0.4 An toàn chat và pháp lý tóm tắt

- Lọc từ tục tiếng Việt phải so khớp theo từ (token), dùng hai danh sách: có dấu (chắc chắn) và không dấu nhưng không trùng từ thường; bỏ dấu rồi so chuỗi con sẽ chặn nhầm "lon" (lon bia), "cu", "cá đù" [ĐÃ KIỂM bằng thử Node, mục 4.1].
- Apple 1.2 và Google Play đòi bốn thứ cho mọi app có nội dung người dùng: lọc, báo cáo, chặn, thông tin liên hệ công khai; nên có ngay từ bản đầu dù đang là web [ĐÃ KIỂM, mục 4.2].
- Giới hạn chat đề xuất: tối đa 80 ký tự (đúng `maxlength` đang có), client 1 tin mỗi 2 giây, server 5 tin mỗi 10 giây và 20 tin mỗi phút, chặn link và số điện thoại, tài khoản mới chờ 10 giây mỗi tin [SUY LUẬN, mục 4.3].
- Pháp lý: Nghị định 147/2024/NĐ-CP xếp game có nhiều người tương tác cùng lúc qua máy chủ vào nhóm G1, phải có giấy phép G1 trước khi phát hành, xác thực tài khoản bằng số điện thoại Việt Nam, giới hạn giờ chơi người dưới 18 tuổi; Xóm Câu bản online rất có thể thuộc G1 [ĐÃ KIỂM định nghĩa, SUY LUẬN áp dụng, mục 4.4].
- Việc cần hỏi luật sư trước khi mở công khai cho người Việt: mục 4.4.4.

### 0.5 Người dùng cần chốt

1. Thêm Cloudflare (bắt đầu ở gói Workers Free, sau đó $5 mỗi tháng) cho phòng chơi, hay chỉ dùng Supabase và chấp nhận phòng nhỏ khoảng 8 người cho bản thử.
2. Bật đăng nhập ẩn danh trên project xom-cau (hiện đang tắt, chỉ có email) và bật Turnstile.
3. Cỡ phòng: 25 chỗ cộng 3 chỗ mềm như đề xuất, hay giữ khoảng 20-30 trong thiết kế.
4. Có mở công khai cho người chơi Việt Nam trước khi làm rõ chuyện giấy phép G1 không, hay chỉ mở thử kín (bạn bè, có danh sách mời).

## 1. Supabase Realtime (đã kiểm từ nguồn)

### 1.1 Cách đếm tin

- "An event is a WebSocket message delivered to, or sent from a client" [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits).
- Trang tính tiền: "Each broadcast message counts as one message sent plus one message per subscribed client that receives it", ví dụ 1 gửi + 4 nhận = 5 tin [ĐÃ KIỂM] [realtime-messages](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-messages).
- Quota tháng tính cả thay đổi CSDL, Broadcast và Presence [ĐÃ KIỂM] cùng trang.
- Giới hạn mỗi giây là trung bình trượt trong 1 phút [ĐÃ KIỂM] [settings](https://supabase.com/docs/guides/realtime/settings).
- Mã nguồn server cũng đếm từng lần phát tới từng socket ("Non presence messages delivered through fastlane are counted in bulk against the tenant's events rate counter") [ĐÃ KIỂM] [message_dispatcher.ex](https://github.com/supabase/realtime/blob/main/lib/realtime_web/channels/realtime_channel/message_dispatcher.ex).
- Hệ quả: phòng N người, mỗi người gửi r tin mỗi giây, thì tốn N x N x r tin mỗi giây (với N = 25 là 625 r) [SUY LUẬN].

### 1.2 Hạn mức theo gói và khi vượt

| Hạng mục | Free | Pro | Pro tắt trần chi |
| --- | --- | --- | --- |
| Kết nối đồng thời | 200 | 500 | 10.000 |
| Tin mỗi giây | 100 | 500 | 2.500 |
| Vào kênh mỗi giây | 100 | 500 | 2.500 |
| Kênh mỗi kết nối | 100 | 100 | 100 |
| Khoá presence mỗi đối tượng | 10 | 10 | 10 |
| Tin presence mỗi giây | 20 | 50 | 1.000 |
| Gọi presence mỗi client mỗi 30 giây | 5 | 5 | 5 |
| Cỡ tin broadcast | 256 KB | 3.000 KB | 3.000 KB |
| Giữ tin để phát lại (replay) | 72 giờ, 25 tin mỗi lần | như Free | như Free |

Nguồn bảng: [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits).

- Không có giới hạn riêng "số người mỗi kênh"; chỉ có kết nối cả project và kênh mỗi kết nối [ĐÃ KIỂM] cùng trang.
- Vượt tin mỗi giây: kênh bị đóng với lỗi "Too many messages per second" (`tenant_events`), tin trong lúc đó mất, supabase-js tự vào lại khi lưu lượng hạ xuống [ĐÃ KIỂM] [limits](https://supabase.com/docs/guides/realtime/limits), [settings](https://supabase.com/docs/guides/realtime/settings).
- Từ chối vào kênh: `too_many_channels`, `too_many_connections`, `too_many_joins`; danh sách mã lỗi đầy đủ ở [error_codes](https://supabase.com/docs/guides/realtime/error_codes) [ĐÃ KIỂM].
- Quota tháng: gói tính theo khối 1 triệu tin làm tròn lên; Free và Pro có trần chi bị cảnh báo, cho thời gian ân hạn một lần, rồi bị hạn chế theo Fair Use Policy (tạm dừng project, CSDL chỉ đọc hoặc API trả 402) [ĐÃ KIỂM] [realtime-messages](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-messages), [billing-faq](https://supabase.com/docs/guides/platform/billing-faq).
- Peak connections vượt quota Pro: $10 mỗi 1.000 kết nối [ĐÃ KIỂM] [realtime-peak-connections](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-peak-connections).
- Bảng Realtime Settings trong dashboard cho hạ "Max events per second", "Max concurrent clients", "Max payload size" xuống dưới hạn gói để tự bảo vệ ngân sách; đổi thì mọi client bị ngắt [ĐÃ KIỂM] [settings](https://supabase.com/docs/guides/realtime/settings).

### 1.3 Broadcast

- Ba đường gửi: client qua WebSocket, REST API, và từ CSDL [ĐÃ KIỂM] [broadcast](https://supabase.com/docs/guides/realtime/broadcast).
- Tuỳ chọn mặc định `broadcast: { ack: false, self: false }`; `ack: true` thì `send()` chờ server xác nhận đã nhận (không phải người nhận đã nhận) [ĐÃ KIỂM] cùng trang và [RealtimeChannel.ts](https://github.com/supabase/supabase-js/blob/master/packages/core/realtime-js/src/RealtimeChannel.ts).
- `ack: false` thì lỗi trên kênh private (quá cỡ, RLS từ chối) bị bỏ im lặng [ĐÃ KIỂM] [protocol](https://supabase.com/docs/guides/realtime/protocol#broadcast-errors).
- `channel.httpSend()` luôn gửi qua REST, có từ supabase-js 2.107.0 [ĐÃ KIỂM] [broadcast](https://supabase.com/docs/guides/realtime/broadcast).
- Từ CSDL: `realtime.send(payload, event, topic, private)` trong trigger, phát tới kênh; tin từ CSDL giữ 3 ngày [ĐÃ KIỂM] cùng trang và [concepts](https://supabase.com/docs/guides/realtime/concepts).
- Broadcast Replay: chỉ kênh private và chỉ tin gửi từ CSDL, tối đa 25 tin mỗi lần, giữ 72 giờ, cần supabase-js 2.74.0 trở lên; tài liệu nêu đúng việc "hiện các tin gần nhất của phòng chat" [ĐÃ KIỂM] [broadcast#broadcast-replay](https://supabase.com/docs/guides/realtime/broadcast#broadcast-replay).
- Tài liệu không cam kết giao đủ hay đúng thứ tự; coi Broadcast là "gửi một lần, có thể mất", thứ quan trọng (xu, cá) phải ghi vào CSDL [ĐÃ KIỂM là không có cam kết, SUY LUẬN cách dùng].
- Hiệu năng công bố: broadcast WebSocket 32.000 người, 224.000 tin mỗi giây, trung vị 6 ms, p95 28 ms [ĐÃ KIỂM] [benchmarks](https://supabase.com/docs/guides/realtime/benchmarks).

### 1.4 Presence

- Mỗi client đăng một gói nhỏ dưới một khoá; server gộp; sự kiện `sync`, `join`, `leave` [ĐÃ KIỂM] [presence](https://supabase.com/docs/guides/realtime/presence).
- Cảnh báo chính thức: gọi `track()` liên tục "will flood the channel"; cập nhật nhanh thì dùng Broadcast [ĐÃ KIỂM] cùng trang.
- Mỗi `track`, `untrack` hay đổi gói tạo một `presence_diff` phát cho mọi người trong kênh và tính vào tin mỗi giây [ĐÃ KIỂM] [settings](https://supabase.com/docs/guides/realtime/settings).
- Vượt 5 lần gọi mỗi 30 giây thì kênh bị đóng với `ClientPresenceRateLimitReached` [ĐÃ KIỂM] [troubleshooting](https://supabase.com/docs/guides/troubleshooting/realtime-client-presence-rate-limit-reached).
- Khuyến nghị chính thức: "Call track() only when the shared state changes, not on a timer" [ĐÃ KIỂM] cùng trang.
- Server gom diff mỗi 1.500 ms (`PRESENCE_BROADCAST_PERIOD_IN_MS`) [ĐÃ KIỂM] [runtime.exs](https://github.com/supabase/realtime/blob/main/config/runtime.exs).
- Ở realtime-js 2.117.2, `.on('presence', ...)` phải đăng ký trước `subscribe()`, gọi sau thì ném lỗi; `.on('broadcast', ...)` gọi sau vẫn được [ĐÃ KIỂM bằng chạy thử, mục 1.13, và trong mã nguồn RealtimeChannel.ts].
- Hệ quả cho game: Presence chỉ hợp cho danh sách ai đang ở phòng và ngoại hình (đặt một lần khi vào, đặt lại khi đổi đồ), không dùng cho vị trí [SUY LUẬN].

### 1.5 Postgres Changes: không dùng cho dữ liệu phòng

- "Postgres Changes authorizes every event against each subscriber" và xử lý trên một luồng, nên nâng cấu hình máy không tăng thông lượng [ĐÃ KIỂM] [postgres-changes#scaling](https://supabase.com/docs/guides/realtime/postgres-changes#scaling-postgres-changes).
- Ước lượng chính thức trên máy Micro có RLS: 500 client chỉ tối đa 30 thay đổi mỗi giây, p95 228 ms [ĐÃ KIỂM] cùng trang.
- Hệ quả: vị trí và câu cá không bao giờ đi qua bảng cộng Postgres Changes [SUY LUẬN].

### 1.6 Đặt tên kênh

- Tên kênh là chuỗi bất kỳ trừ `realtime`; client tự thêm tiền tố `realtime:` [ĐÃ KIỂM] [broadcast](https://supabase.com/docs/guides/realtime/broadcast).
- Giao thức v2 mã hoá độ dài tên kênh bằng 1 byte, nên tên kênh kể cả tiền tố phải dưới 255 byte [ĐÃ KIỂM] [protocol](https://supabase.com/docs/guides/realtime/protocol).
- Kênh private: `supabase.channel('room-1', { config: { private: true } })`; kênh private và public cùng tên là hai kênh khác nhau [ĐÃ KIỂM] [authorization](https://supabase.com/docs/guides/realtime/authorization), [concepts](https://supabase.com/docs/guides/realtime/concepts).
- Tắt "Allow public access to channels" trong Realtime Settings thì mọi kênh bắt buộc private [ĐÃ KIỂM] [settings](https://supabase.com/docs/guides/realtime/settings).
- Đề xuất tên: `phong:<map>:<số>` (ví dụ `phong:ben-ong-ba:1`) cho phòng, `loa:toan-game` cho loa toàn game; tên map đúng id trong `map/<id>/` [SUY LUẬN].

### 1.7 Realtime Authorization (RLS trên `realtime.messages`)

- Policy `SELECT` là quyền nhận, `INSERT` là quyền gửi; cột `extension` là `broadcast` hoặc `presence`; hàm `realtime.topic()` trả tên kênh đang vào; dùng được `auth.uid()` và claim JWT [ĐÃ KIỂM] [authorization](https://supabase.com/docs/guides/realtime/authorization).
- Thời điểm kiểm: "Client access policies are cached for the duration of the connection. Your database is not queried for every Channel message"; chỉ kiểm lại khi vào kênh hoặc khi client gửi token mới [ĐÃ KIỂM] [authorization#updating-rls-policies](https://supabase.com/docs/guides/realtime/authorization#updating-rls-policies).
- Hệ quả: RLS không giới hạn tốc độ từng tin được; RLS chỉ quyết định ai được vào và được gửi [SUY LUẬN từ câu trên].
- RLS trên `realtime.messages` đã bật sẵn, chỉ tạo policy; chạy `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` trong migration sẽ lỗi 42501 [ĐÃ KIỂM] cùng trang.
- Policy càng phức tạp thì vào kênh càng chậm [ĐÃ KIỂM] cùng trang.
- Mẫu policy giữ chỗ (chỉ người đã được xếp vào phòng mới vào được kênh của phòng) [SUY LUẬN, ghép từ ví dụ chính thức]:

```sql
create policy "vao phong da xep" on realtime.messages
for select to authenticated
using (
  realtime.messages.extension in ('broadcast', 'presence')
  and exists (
    select 1 from public.cho_ngoi c
    where c.nguoi = (select auth.uid())
      and c.kenh = (select realtime.topic())
      and c.het_han > now()
  )
);
```

### 1.8 Đăng nhập ẩn danh

- `supabase.auth.signInAnonymously()` tạo người dùng thật trong `auth.users`, vai trò `authenticated`, JWT có claim `is_anonymous` [ĐÃ KIỂM] [auth-anonymous](https://supabase.com/docs/guides/auth/auth-anonymous).
- Phải bật "Anonymous Sign-Ins" trong dashboard; project xom-cau hiện đang tắt (mục 1.13) [ĐÃ KIỂM].
- Phân biệt trong RLS bằng `(select (auth.jwt()->>'is_anonymous')::boolean)`, nên viết policy `as restrictive` [ĐÃ KIỂM] cùng trang.
- Giới hạn mặc định 30 lần mỗi giờ mỗi IP; tài liệu "strongly recommended to enable invisible CAPTCHA or Cloudflare Turnstile" [ĐÃ KIỂM] cùng trang và [rate-limits](https://supabase.com/docs/guides/auth/rate-limits).
- CAPTCHA: hỗ trợ hCaptcha và Turnstile, client truyền `options: { captchaToken }` [ĐÃ KIỂM] [auth-captcha](https://supabase.com/docs/guides/auth/auth-captcha).
- Nâng lên tài khoản thật: `updateUser({ email })` rồi xác minh, hoặc `linkIdentity({ provider: 'google' })` (cần bật manual linking) [ĐÃ KIỂM] [auth-anonymous](https://supabase.com/docs/guides/auth/auth-anonymous).
- Không tự dọn người ẩn danh cũ; tài liệu gợi ý lệnh xoá người ẩn danh tạo hơn 30 ngày [ĐÃ KIỂM] cùng trang.
- Một mạng trường học hoặc quán net chung IP sẽ chạm 30 lần mỗi giờ khá nhanh; nên nâng giới hạn khi đã có Turnstile [SUY LUẬN].

### 1.9 Chống spam

- realtime-js 2.117.2 không còn tuỳ chọn tự giới hạn `eventsPerSecond`; game phải tự viết token bucket và gộp tin [ĐÃ KIỂM] [RealtimeClient.ts](https://github.com/supabase/supabase-js/blob/master/packages/core/realtime-js/src/RealtimeClient.ts).
- Khi mất kết nối, client chỉ giữ tối đa 100 tin chờ gửi (`MAX_PUSH_BUFFER_SIZE`) [ĐÃ KIỂM] [constants.ts](https://github.com/supabase/supabase-js/blob/master/packages/core/realtime-js/src/lib/constants.ts).
- Phía server, Supabase chỉ có giới hạn cả project; muốn chặn từng tin thì tin phải đi qua Postgres: client `insert` vào bảng, trigger đếm số tin của `auth.uid()` trong 10 giây rồi báo lỗi nếu vượt, sau đó `realtime.send` phát cho phòng [SUY LUẬN dựa trên `realtime.send` và trigger trong [broadcast](https://supabase.com/docs/guides/realtime/broadcast)].
- Auth có giới hạn riêng: đăng ký, đăng nhập 30 lần mỗi 5 phút mỗi IP, làm mới token 150 lần mỗi 5 phút mỗi IP [ĐÃ KIỂM] [rate-limits](https://supabase.com/docs/guides/auth/rate-limits).

### 1.10 Lưu chat

- Mẫu: bảng `tin_chat(id, kenh, nguoi, noi_dung, luc)` có RLS chỉ cho chèn với `nguoi = auth.uid()`, trigger `after insert` gọi `realtime.send(..., 'chat', kenh, true)` [SUY LUẬN ghép từ ví dụ chính thức].
- Lợi: một lần chèn phát tới cả phòng, không kiểm RLS cho từng người như Postgres Changes, có replay 72 giờ để nạp 25 tin cuối khi tải lại trang [ĐÃ KIỂM tính năng, SUY LUẬN cách dùng].
- Ghi CSDL không tính tiền theo số lần trên Free, chỉ giới hạn 500 MB CSDL và 5 GB egress [ĐÃ KIỂM] [pricing](https://supabase.com/pricing).
- Ước 1 dòng chat khoảng 200 byte kể cả chỉ mục, 1 triệu dòng khoảng 200 MB; giữ 30 ngày rồi xoá bằng `pg_cron` (mục 4.5) [SUY LUẬN].
- `realtime.send` cần phân vùng ngày của `realtime.messages`, do một client WebSocket tạo khi kết nối; ngày không có ai kết nối thì tin từ CSDL chỉ báo cảnh báo và không phát [ĐÃ KIỂM] [broadcast](https://supabase.com/docs/guides/realtime/broadcast).
- Ở kiến trúc Durable Objects, chat không cần trigger phát: phòng tự phát, rồi gộp từng lô ghi vào `tin_chat` để lưu và để báo cáo [SUY LUẬN].

### 1.11 supabase-js không cần bundler

- Hướng dẫn chính thức chỉ có thẻ `<script>` bản UMD: `https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2` hoặc unpkg, biến toàn cục `supabase`; không có đoạn mẫu ES module từ CDN [ĐÃ KIỂM] [installing](https://supabase.com/docs/reference/javascript/installing).
- Bản mới nhất ngày đọc: `@supabase/supabase-js` 2.117.2 [ĐÃ KIỂM] [npm registry](https://registry.npmjs.org/@supabase/supabase-js/latest).
- Đo cỡ tải (tải về rồi nén cục bộ gzip mức 9; số "server trả" đo bằng `curl` có `Accept-Encoding`) [ĐÃ KIỂM]:

| Cách nạp | Số file | Gốc | gzip |
| --- | --- | --- | --- |
| jsDelivr ES module `https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.117.2/+esm` | 9 | 266.602 B | 76.657 B |
| esm.sh `https://esm.sh/@supabase/supabase-js@2.117.2` (kéo thêm polyfill node) | 15 | 279.601 B | 80.867 B |
| UMD `https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.117.2/dist/umd/supabase.js` | 1 | 217.945 B | 55.432 B (server trả) |
| Chỉ realtime-js `https://cdn.jsdelivr.net/npm/@supabase/realtime-js@2.117.2/+esm` | 2 | 59.704 B | 18.697 B |

- Phần nặng nhất là auth-js (khoảng 26 KB gzip); nếu phòng chạy trên Durable Objects thì game chỉ cần auth-js và postgrest-js, bỏ được realtime-js và storage-js [SUY LUẬN từ bảng file trong ghi chú đo].
- Ghim đủ số phiên bản thì jsDelivr và esm.sh trả `Cache-Control: public, max-age=31536000, immutable` [ĐÃ KIỂM].
- Đề xuất: `import { createClient } from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.117.2/+esm'` (đúng kiểu ES module không bundler của game), hoặc chép file vào `game/vendor/` như PixiJS để không phụ thuộc CDN [SUY LUẬN].

### 1.12 Heartbeat, nối lại, tab nền, điện thoại

- Heartbeat mặc định 25 giây; nối lại sau 1, 2, 5, 10 giây rồi giữ 10 giây [ĐÃ KIỂM] [RealtimeClient.ts](https://github.com/supabase/supabase-js/blob/master/packages/core/realtime-js/src/RealtimeClient.ts), [protocol#reconnection](https://supabase.com/docs/guides/realtime/protocol#reconnection).
- `worker: true` chạy heartbeat trong Web Worker để trình duyệt không bóp hẹn giờ của tab nền; tài liệu khuyên dùng cùng `heartbeatCallback` và gọi `connect()` khi trạng thái là `disconnected` [ĐÃ KIỂM] [troubleshooting](https://supabase.com/docs/guides/troubleshooting/realtime-handling-silent-disconnections-in-backgrounded-applications-592794).
- "On mobile, the app can be suspended which can stop the heartbeat timers" [ĐÃ KIỂM] [realtime-heartbeat-messages](https://supabase.com/docs/guides/troubleshooting/realtime-heartbeat-messages).
- supabase-js tự gửi token mới cho Realtime khi đăng nhập và khi làm mới token; token hết hạn mà không có token mới thì kênh bị đóng ("Token has expired") [ĐÃ KIỂM] [protocol](https://supabase.com/docs/guides/realtime/protocol), [SupabaseClient.ts](https://github.com/supabase/supabase-js/blob/master/packages/core/supabase-js/src/SupabaseClient.ts).
- Trên web điện thoại, nghe `visibilitychange` và `pageshow` để nối lại và vào lại phòng khi người chơi quay lại [SUY LUẬN].

### 1.13 Đo thật trên project xom-cau

Cách đo: script Node tạm ngoài repo (đã xoá sau khi đo), supabase-js 2.117.2, hai client chạy trên cùng máy làm việc (vị trí mạng không xác định), kênh public tạm `thu:xomcau:<ngẫu nhiên>`, 3 lượt chạy; không tạo người dùng, không ghi CSDL.

| Đo | Kết quả |
| --- | --- |
| `GET /auth/v1/settings` | `external.anonymous_users = false`: đăng nhập ẩn danh đang tắt; chỉ có email |
| `GET /auth/v1/.well-known/jwks.json` | một khoá `EC`, `ES256`, `P-256`: đã dùng khoá ký bất đối xứng |
| Vào kênh public | được, tức "Allow public access to channels" đang bật |
| Thời gian vào kênh | 162-368 ms |
| `send` có `ack: true` (tới server và về), 30 tin mỗi lượt | trung vị 55-70 ms, p90 61-75 ms |
| Khứ hồi client A tới B rồi về A, 30 tin mỗi lượt | trung vị 112-144 ms, p90 127-154 ms (một chiều client tới client khoảng 56-72 ms) |
| B `track()` tới lúc A thấy `join` | 247 ms |
| 20 tin gửi liền | nhận đủ 20, đúng thứ tự (một lượt đo, không phải cam kết) |
| Tin 4 KB / 300 KB | `ok` / `error` (khớp giới hạn 256 KB) |

- Các lượt đo tốn vài trăm tin trong quota 2 triệu của tháng [SUY LUẬN].

## 2. Chọn đường truyền cho phòng

### 2.1 Bảng so sánh

Kịch bản: "sớm" là 10 người cùng lúc, 4 giờ mỗi ngày, mỗi người 0,5 tin mỗi giây; "đầy" là một phòng 25 người suốt 24/7; tháng 30 ngày.
Số tiền là [SUY LUẬN] tính từ giá [ĐÃ KIỂM] ở các link; bảng gốc và công thức trong mục 2.2-2.4.

| Lựa chọn | Sớm | Đầy, 0,5 tin/giây | Đầy, 2 tin/giây | Ưu | Nhược |
| --- | --- | --- | --- | --- | --- |
| Supabase Realtime | Free hết quota sau khoảng 11 giờ chơi; Pro $67,50 | Pro tắt trần chi $2.037,50; Free vượt 100 tin/giây | $8.112,50 cộng egress | Không thêm nhà cung cấp, supabase-js lo token và nối lại | Tính tiền từng tin nhận; không có trạng thái phòng; không chặn spam từng tin |
| Cloudflare Durable Objects | Workers Free $0 | $5,15 | $5,90 | Tin ra miễn phí; phòng có trạng thái; Worker kiểm JWT | Thêm tài khoản Cloudflare và một Worker phải deploy bằng `wrangler`; Hibernation API là API riêng |
| Colyseus tự chạy trên Fly.io (Singapore) | khoảng $2,86 | khoảng $5,89 | khoảng $15,22 | Có sẵn phòng, xếp phòng, đồng bộ trạng thái theo delta | Tự vận hành máy; SDK trình duyệt khoảng 69 KB gzip |
| Colyseus Cloud (Singapore) | $12,50-18 | $12,50-18 | $12,50-18 cộng nâng gói | Không phải lo vận hành | Không có gói miễn phí |
| Node `ws` trên Fly.io | khoảng $2,86 | khoảng $5,89 | khoảng $15,22 | Ít phụ thuộc nhất | Tự viết phòng, nối lại, giám sát; một máy một tiến trình |

### 2.2 Supabase Realtime: công thức chi phí

- Tin mỗi giây phòng đầy = 25 x 25 x r = 625 r; tin mỗi tháng = tin mỗi giây x 2.592.000 [SUY LUẬN].
- Pro: $25 + (số triệu tin vượt 5 triệu, làm tròn lên) x $2,50 [ĐÃ KIỂM giá] [realtime-messages](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-messages).
- Tin Realtime gửi xuống client cũng tính egress: Free 5 GB, Pro 250 GB rồi $0,09 mỗi GB [ĐÃ KIỂM] [egress](https://supabase.com/docs/guides/platform/manage-your-usage/egress).
- Trần chi trên Pro bật mặc định: vượt quota thì bị chặn tới chu kỳ sau [ĐÃ KIỂM] [cost-control](https://supabase.com/docs/guides/platform/cost-control).

### 2.3 Cloudflare Durable Objects

- Workers Free có Durable Objects (chỉ loại lưu SQLite); vượt hạn mức ngày thì thao tác đó lỗi, đặt lại lúc 00:00 UTC [ĐÃ KIỂM] [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/).
- "There is no charge for outgoing WebSocket messages"; tin vào tính 20:1 cho request; mở một WebSocket tốn 1 request [ĐÃ KIỂM] cùng trang.
- Thời gian chạy tính theo đồng hồ khi Durable Object đang chạy hoặc đang rảnh mà không đủ điều kiện ngủ; rảnh và đủ điều kiện ngủ thì không tính, kể cả trước khi thật sự ngủ [ĐÃ KIỂM] cùng trang.
- Gọi `ws.accept()` kiểu thường thì bị tính suốt thời gian socket mở; phải dùng Hibernation API (`ctx.acceptWebSocket()`) [ĐÃ KIỂM] cùng trang.
- Có hẹn giờ (`setTimeout`, `setInterval`) đang chờ thì không ngủ được; nên phát tin ngay trong `webSocketMessage()` thay vì chạy vòng lặp tick [ĐÃ KIỂM điều kiện ngủ] [lifecycle](https://developers.cloudflare.com/durable-objects/concepts/durable-object-lifecycle/), [SUY LUẬN cách làm].
- Ví dụ giá chính thức số 4 của Cloudflare chính là trường hợp này: "broadcast game, chat or real-time user state across connected clients" bằng WebSocket Hibernation [ĐÃ KIỂM] [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/).
- Một Durable Object phục vụ được hàng nghìn kết nối, giới hạn mềm khoảng 1.000 request mỗi giây mỗi object [ĐÃ KIỂM] [DO limits](https://developers.cloudflare.com/durable-objects/platform/limits/), [websockets](https://developers.cloudflare.com/durable-objects/best-practices/websockets/).
- Deploy code mới làm mọi Durable Object khởi động lại và ngắt mọi WebSocket; client phải tự nối lại [ĐÃ KIỂM] [websockets](https://developers.cloudflare.com/durable-objects/best-practices/websockets/).
- Durable Object được tạo ở trung tâm dữ liệu gần nơi gọi lần đầu và không di chuyển; có gợi ý vị trí `apac` [ĐÃ KIỂM] [data-location](https://developers.cloudflare.com/durable-objects/reference/data-location/).
- Lưu id người chơi vào `ws.serializeAttachment()` (tối đa 16 KB) để còn sau khi object ngủ [ĐÃ KIỂM] [websockets](https://developers.cloudflare.com/durable-objects/best-practices/websockets/).
- Client: `partysocket` 1.3.0 là WebSocket tự nối lại, đệm tin khi chưa mở, khoảng 6 KB gzip, nạp được như ES module [ĐÃ KIỂM] [partysocket-api](https://docs.partykit.io/reference/partysocket-api/).
- Kiểm token: Worker đọc token từ query, `jwtVerify` với `createRemoteJWKSet` (thư viện `jose`) theo JWKS `https://<project>.supabase.co/auth/v1/.well-known/jwks.json`, trước khi gọi tới Durable Object [ĐÃ KIỂM cách làm] [Supabase JWT](https://supabase.com/docs/guides/auth/jwts), [websockets](https://developers.cloudflare.com/durable-objects/best-practices/websockets/).
- JWKS được cache ở edge 10 phút và ở thư viện thêm 10 phút [ĐÃ KIỂM] [signing-keys](https://supabase.com/docs/guides/auth/signing-keys).

### 2.4 Vì sao không dùng Vercel cho phòng

- Vercel Functions nay có WebSocket (Beta) trên mọi gói, nhưng mỗi kết nối gắn với một instance, kết nối mới không chắc vào cùng instance, kết nối đóng khi function chạm thời gian tối đa, và tài liệu bảo lưu trạng thái phòng ở kho ngoài như Redis [ĐÃ KIỂM] [Vercel WebSockets](https://vercel.com/docs/functions/websockets).
- Phòng cần mọi người cùng một nơi giữ trạng thái, nên Vercel chỉ hợp làm nơi phát file tĩnh như hiện nay [SUY LUẬN].

## 3. Thiết kế đồng bộ cho Xóm Câu

Mục này áp dụng cho cả hai đường truyền; chỗ nào khác nhau thì ghi rõ.
Số liệu game lấy từ `game/README.md`, `game/cau-ca.js`, `map/ben-ong-ba/ben-ong-ba.json` [ĐÃ KIỂM].

### 3.1 Nguyên tắc

- Phòng chỉ chở những gì người khác cần thấy: vị trí, hướng, tư thế, bước câu, cá đang giơ, chat, biểu cảm, ngoại hình [SUY LUẬN].
- Xu, giỏ cá, cần, sổ cá, tiến trình thuộc tài khoản, ghi vào Postgres theo sự kiện (câu được, bán, mua), không đi qua phòng (đúng thiết kế mục 5) [SUY LUẬN].
- Mọi tin là ý định hoặc mốc; người nhận tự diễn lại bằng code sẵn có (`timDuong`, `buocTruot`, vòng câu của người câu giả), không gửi theo khung hình [SUY LUẬN].
- Toạ độ là số ô nguyên: map Bến Cây Gạo 1504 x 864 ô vừa số nguyên 16 bit [ĐÃ KIỂM kích thước map].
- Client gộp mọi thay đổi trong 100 ms thành một tin và tự giới hạn bằng token bucket (trung bình 1 tin mỗi giây, dồn tối đa 3 tin), vì realtime-js không còn tự giới hạn [SUY LUẬN, mục 1.9].

### 3.2 Vào phòng, chọn phòng khi đầy, đổi phòng

- Phòng là bản chạy của một map; mỗi phòng 25 chỗ cộng 3 chỗ mềm chỉ dành cho người đi cùng bạn (thiết kế mục 5 ghi "thêm vài chỗ mềm") [SUY LUẬN].
- Thứ tự chọn phòng giữ đúng thiết kế mục 5: phòng của bạn nếu đi cùng bạn và còn chỗ; giữ số phòng cũ nếu phòng cùng số ở map đích còn chỗ; phòng đông nhất còn ít nhất 25% chỗ trống; không có thì mở phòng mới [ĐÃ KIỂM `thiet-ke-game.md` mục 5].
- Với Durable Objects: Worker hỏi Durable Object "Danh bạ phòng" của map đó (biết số người từng phòng vì phòng báo khi có người vào ra), nhận số phòng, rồi mở WebSocket tới `phong/<map>/<số>`; phòng đầy thì đóng kết nối với mã riêng và client hỏi lại danh bạ, tối đa 2 lần [SUY LUẬN].
- Với Supabase Realtime: một hàm Postgres `vao_phong(map, ban)` chọn phòng theo luật trên, ghi chỗ vào bảng `cho_ngoi` có hạn 60 giây (gia hạn mỗi 30 giây), rồi policy ở mục 1.7 chỉ cho người có chỗ vào kênh [SUY LUẬN].
- Quá 5 giây chưa vào được thì xếp phòng khác; vẫn lỗi thì giữ người chơi ở map cũ và báo, đúng thiết kế [ĐÃ KIỂM thiết kế].
- Rời phòng khi đổi map: gửi `ra`, đóng kết nối trong lúc màn xe buýt phủ kín, mở kết nối phòng mới song song với việc nạp map đích [SUY LUẬN].
- Đổi phòng bằng tay trong Bản đồ (chip "Phòng 2 14/25") dùng chung đường vào phòng, bỏ qua bước chọn [SUY LUẬN].
- Người vào sau cần biết mọi người đang ở đâu, đang làm gì:
  - Durable Objects: phòng giữ trạng thái mới nhất của từng người và gửi một tin ảnh chụp khoảng 4 KB cho người mới (25 người x khoảng 150 byte) [SUY LUẬN].
  - Supabase Realtime: không có ai giữ trạng thái; mỗi người đang trong phòng phải gửi lại trạng thái của mình khi thấy người mới (chờ ngẫu nhiên 0-1,5 giây), tốn khoảng N x N tin mỗi lượt có người vào: 64 tin với phòng 8, 625 tin với phòng 25; đây là lý do thứ hai phòng Supabase nên nhỏ [SUY LUẬN].

### 3.3 Các loại tin

Cỡ là JSON gọn ước tính, chưa kể vỏ giao thức (vỏ Phoenix của Supabase thêm khoảng 100-150 byte mỗi tin) [SUY LUẬN].

| Tin | Hướng | Khi nào | Nội dung | Cỡ |
| --- | --- | --- | --- | --- |
| `chao` | client tới phòng | khi vào phòng | tên, ngoại hình (`toc`, `ao`, `quan`, `dep`, `non`, `mat`), cần, skin, danh hiệu | khoảng 200 B |
| `anh` | phòng tới người mới (chỉ Durable Objects) | ngay khi vào | trạng thái mọi người | khoảng 4 KB |
| `di` | client | mỗi lần bấm đất hoặc nước (đi theo A*) | các điểm đường đi, tối đa khoảng 16 điểm | 100-200 B |
| `phim` | client | bắt đầu, đổi hướng, dừng khi đi bằng phím | x, y, hướng đi | khoảng 40 B |
| `vt` | client | mỗi giây khi đang đi bằng phím | x, y | khoảng 30 B |
| `dung` | client | dừng hoặc quay mặt | x, y, hướng | khoảng 30 B |
| `quang` | client | quăng cần | điểm phao rơi | khoảng 30 B |
| `keo` | client | bắt đầu kéo (bản đầy đủ) | không | khoảng 15 B |
| `duoc` / `tuot` | client | cá lên tay / cá thoát | id cá, cm | khoảng 40 B |
| `bc` | client | biểu cảm hoặc câu nhanh | id | khoảng 20 B |
| `chat` | client tới phòng | gửi chat | nội dung tối đa 80 ký tự | khoảng 150 B |
| `do` | client | đổi đồ, đổi cần | ngoại hình mới | khoảng 150 B |
| `vang` | client | tab ẩn hoặc trở lại | có hoặc không | khoảng 15 B |
| `ra` | phòng | ai đó rời hẳn | id | khoảng 20 B |
| `loa` | phòng hoặc toàn game | cá Huyền Thoại trở lên, sự kiện theo giờ | nội dung | khoảng 150 B |

### 3.4 Đi lại và nội suy phía nhận

- Đi bằng chạm hoặc chuột (cách chính trên điện thoại): game đã tìm đường A* (`canh.timDuong`), nên gửi nguyên danh sách điểm một lần; người nhận cho nhân vật đi theo đường đó với đúng tốc độ 126 ô/giây [ĐÃ KIỂM tốc độ và A* trong `game/README.md`, SUY LUẬN cách dùng].
- Vì tốc độ cố định, người nhận tính được vị trí đúng trên đường tại bất kỳ lúc nào; tin tới trễ thì cho đi nhanh hơn tối đa 1,5 lần để đuổi kịp thay vì nhảy [SUY LUẬN].
- Đi bằng phím (máy tính): gửi `phim` khi bắt đầu, đổi hướng, dừng; người nhận ngoại suy bằng cùng hàm trượt va chạm (`buocTruot`), nên lệch chỉ do sai khác thời gian; `vt` mỗi giây để sửa [SUY LUẬN].
- Sửa lệch: dưới 4 ô bỏ qua; 4-80 ô thì kéo dần về trong 250 ms; trên 80 ô thì đặt thẳng chỗ mới (mờ đi rồi hiện) [SUY LUẬN].
- Độ trễ đo được một chiều khoảng 56-72 ms tương ứng 7-9 ô, nhỏ hơn bóng dưới chân, nên không cần bộ đệm nội suy riêng cho đi theo đường; với đi bằng phím có thể vẽ chậm 100 ms để mượt [SUY LUẬN từ số đo mục 1.13].
- Hướng mặt và tư thế đi suy ra từ hướng di chuyển như hiện nay, không gửi riêng [SUY LUẬN].
- Người đi lại không né nhau, giống hiện trạng người câu giả (`game/README.md` mục 9); không cần đồng bộ va chạm giữa người với người [ĐÃ KIỂM hiện trạng, SUY LUẬN hệ quả].

### 3.5 Câu cá theo bước

- Vòng câu hiện tại: chờ 1,8-4,2 giây (có cá rỉa), cá cắn với cửa sổ giật 1,1 giây, giữ để kéo, cá bay 0,6 giây, giơ khoe 1,8 giây; tức một vòng khoảng 8-12 giây [ĐÃ KIỂM `game/cau-ca.js`].
- Người nhận không cần biết lúc rỉa và lúc cắn; chỉ cần ba mốc:
  - `quang` với điểm phao: diễn cảnh quăng, phao bay, phao nhấp nhô; có thể tự thêm vài lần rỉa ngẫu nhiên cho sinh động [SUY LUẬN].
  - `keo`: tư thế kéo và phao bị kéo về bờ với tốc độ 32 ô/giây như code hiện có [ĐÃ KIỂM tốc độ, SUY LUẬN cách dùng].
  - `duoc` (id cá, cm): cá bay lên đầu rồi giơ khoe 1,8 giây, tự về đứng yên; hoặc `tuot`: chữ bay "Tuột mất rồi!" rồi về chờ [SUY LUẬN].
- Bản tiết kiệm bỏ `keo`: người nhận tự diễn 1-1,5 giây kéo trước khi cá bay lên khi nhận `duoc` [SUY LUẬN].
- Người câu giả hiện có đã chạy đúng chuỗi `quang`, `cho`, `can`, `keo`, `gio` (`cauCa.capNhatNguoi`), nên người chơi khác có thể dùng lại bộ diễn này với mốc lấy từ mạng thay vì hẹn giờ ngẫu nhiên [ĐÃ KIỂM `game/cau-ca.js`, SUY LUẬN cách dùng].
- Vòng câu 8-12 giây là nguồn tin lớn nhất; nếu phần thiết kế kéo dài thời gian chờ (xem báo cáo game câu cá) thì số tin giảm theo [SUY LUẬN].

### 3.6 Sự kiện câu được cá, loa phường, chống gian lận

- Câu được cá là tin `duoc`; người cùng phòng thấy cá trên đầu và câu meme của con cá (đã có trong `sinh-vat/du-lieu.json`) [SUY LUẬN].
- Tần suất cá hiếm theo trọng số hiện tại (`game/bac-hiem.js`: Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08 trên tổng 100,03) [ĐÃ KIỂM]:

| Bậc | Tỉ lệ mỗi con | Một người (3,6 con mỗi phút) | Phòng đầy 25 người (90 con mỗi phút) |
| --- | --- | --- | --- |
| Quý trở lên | 2,03% | 1 con mỗi 14 phút | 1,8 con mỗi phút |
| Huyền Thoại trở lên | 0,43% | 1 con mỗi 65 phút | 1 con mỗi 2,6 phút |
| Thần Thoại | 0,08% | 1 con mỗi 5,8 giờ | 1 con mỗi 14 phút |

- Bảng trên là trần trên [SUY LUẬN]: giả định câu 60% thời gian, mọi vòng 10 giây đều lên cá, còn mồi, không tính cá riêng từng map.
- Vì vậy: cá Quý chỉ hiện chữ bay trên đầu và dòng bảng tin trong phòng; cá Huyền Thoại trở lên được phòng đọc loa ("Bác Tư vừa câu được Cá ... 52 cm!"); cá Thần Thoại đọc loa toàn game qua một Durable Object "Loa" đẩy tới mọi phòng (hoặc kênh `loa:toan-game` nếu dùng Supabase); loa có hàng đợi và nghỉ ít nhất 30 giây giữa hai lần đọc [SUY LUẬN].
- Nếu thiết kế kéo dài thời gian chờ cá cắn (xem báo cáo game câu cá), số cá mỗi phút giảm và có thể hạ ngưỡng loa xuống [SUY LUẬN].
- Loa phường hiện đang giả lập (đọc mỗi 50 giây, đọc tên người câu giả câu được cá Quý trở lên), nên chỉ cần thay nguồn tin [ĐÃ KIỂM `game/README.md` mục 6].
- Chống gian lận theo hai bước [SUY LUẬN]:
  - Bản đầu: client vẫn tự gieo cá như hiện nay, server chỉ kiểm hợp lý (tối thiểu vài giây giữa hai lần câu được, cá đúng map và loại nước, đủ mồi) và chỉ cá đã qua kiểm mới được đọc loa, lên bảng xếp hạng.
  - Khi có bảng xếp hạng hay trao đổi đồ: chuyển việc gieo cá sang server (phòng hoặc hàm Postgres) dùng cùng trọng số độ hiếm ở `game/bac-hiem.js` và dữ liệu ở `sinh-vat/du-lieu.json`, client chỉ hiển thị.
- Ghi mỗi lần câu được cá Hiếm trở lên vào bảng `ca_da_cau` của tài khoản để làm kỷ lục và bảng "cá to nhất xóm" [SUY LUẬN].

### 3.7 Chat và biểu cảm

- Chat hiện đã có ở dạng một người: ô nhập `#chat-vao` tối đa 80 ký tự, tin hiện ở bảng tin và bong bóng trên đầu (`themTin`, `noi` trong `choi.js`) [ĐÃ KIỂM `index.html`, `game/choi.js`].
- Online: tin đi qua phòng; phòng kiểm (đang bị cấm chat không, tốc độ, bộ lọc ở mục 4), gắn id, phát cho cả phòng trừ những người đã chặn người gửi, rồi gộp ghi vào `tin_chat` [SUY LUẬN].
- Với Supabase Realtime thì chat đi đường chèn vào `tin_chat` cộng trigger như mục 1.10; việc bỏ tin của người bị chặn chỉ làm được ở máy người nhận [SUY LUẬN].
- Biểu cảm và câu nhanh (bánh xe 8 biểu cảm, 12 câu soạn sẵn) đi tin `bc` chỉ có id, không qua bộ lọc, giới hạn 1 lần mỗi 1,5 giây [SUY LUẬN, nguồn ý ở mục 4.5].

### 3.8 Vào ra phòng, vắng mặt, tab nền

- Vào: `chao` một lần; Supabase thì `track()` một lần với tên và ngoại hình (không đưa vị trí vào presence) [SUY LUẬN, mục 1.4].
- Đổi đồ: tin `do`; Supabase thì `track()` lại, nhớ giới hạn 5 lần mỗi 30 giây nên gộp nhiều lần đổi đồ trong tủ thành một lần khi đóng tủ [ĐÃ KIỂM giới hạn, SUY LUẬN cách gộp].
- Tab ẩn (khoá màn hình, chuyển ứng dụng): gửi `vang`, ngừng gửi; người khác thấy bong bóng "Zzz" trên đầu; ẩn quá 10 phút hoặc rớt mạng quá 30 giây thì phòng nhả chỗ và báo `ra` [SUY LUẬN].
- Game đã dừng vòng lặp Pixi khi điện thoại cầm dọc; khi đó cũng coi như vắng mặt [ĐÃ KIỂM `game/README.md`, SUY LUẬN hệ quả].

### 3.9 Mất mạng

- Phát hiện: WebSocket đóng, hoặc không nhận được phản hồi ping trong 10 giây (Durable Objects trả ping bằng `setWebSocketAutoResponse` nên không bị tính thời gian chạy) [ĐÃ KIỂM tính năng tự trả lời trong [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/), SUY LUẬN cách dùng].
- Nối lại sau 1, 2, 5, 10 giây có thêm ngẫu nhiên, giống mặc định của realtime-js [ĐÃ KIỂM mặc định, mục 1.12].
- Trong lúc mất mạng: đi lại, câu cá vẫn chạy ở máy; chip "Đang nối lại..." ở góc; ô chat mờ đi; người khác đứng yên và mờ dần [SUY LUẬN].
- Phòng giữ chỗ 30 giây: người khác thấy nhân vật mờ đi chứ không biến mất rồi hiện lại [SUY LUẬN].
- Nối lại được: nhận ảnh chụp mới (Durable Objects) hoặc nhận lại presence và chờ người khác gửi trạng thái (Supabase), rồi đặt lại vị trí người khác [SUY LUẬN].
- Cá câu được khi mất mạng lưu ở máy rồi đồng bộ lên tài khoản khi có mạng (nên kiểm hợp lý như mục 3.6) [SUY LUẬN].
- Deploy bản server mới cũng ngắt mọi kết nối (mục 2.3), nên đường nối lại phải êm như rớt mạng thường [ĐÃ KIỂM nguyên nhân, SUY LUẬN hệ quả].

### 3.10 Ước lượng số tin cho phòng 25 người

Giả định mỗi người mỗi phút: đi 25% thời gian (15 giây), câu 60% (36 giây, tức 3,6 vòng câu 10 giây), một nửa người chơi đi bằng chạm, một nửa bằng phím [SUY LUẬN].

| Việc | Bản đầy đủ (tin gửi mỗi phút) | Bản tiết kiệm (tin gửi mỗi phút) |
| --- | --- | --- |
| Đi bằng chạm: 1 tin mỗi lần bấm, khoảng 3 giây đi mỗi lần | 5 | 5 |
| Đi bằng phím: đổi hướng khoảng 10 lần, sửa vị trí khi đi | 10 + 15 = 25 | 10 + 7,5 = 17,5 |
| Câu cá: 3,6 vòng | 3 tin mỗi vòng = 11 | 2 tin mỗi vòng = 7,2 |
| Chat, biểu cảm, đổi đồ, vắng mặt | 2,2 | 2,2 |
| Trung bình một người (nửa chạm, nửa phím) | khoảng 28 (0,47 tin/giây) | khoảng 20 (0,34 tin/giây) |

| Phòng 25 người | Bản đầy đủ | Bản tiết kiệm |
| --- | --- | --- |
| Tin gửi mỗi phút | 700 | 500 |
| Supabase: tin tính tiền mỗi phút (x 25) | 17.500 | 12.500 |
| Supabase: tin mỗi giây so với Free 100, Pro 500 | 292: vượt Free 2,9 lần, vừa Pro | 208: vượt Free 2,1 lần, vừa Pro |
| Supabase Free: quota 2 triệu đủ cho | 1,9 giờ phòng đầy mỗi tháng | 2,7 giờ |
| Supabase Pro: quota 5 triệu đủ cho, sau đó | 4,8 giờ, rồi khoảng $2,63 mỗi giờ phòng đầy | 6,7 giờ, rồi khoảng $1,88 mỗi giờ |
| Supabase Pro tắt trần chi, phòng đầy 24/7 | khoảng $1.902,50 mỗi tháng | khoảng $1.362,50 mỗi tháng |
| Phòng lớn nhất Free chịu được (N x N x r không quá 100) | 14 người | 17 người |
| Durable Objects: tin vào mỗi tháng nếu 24/7 | 30,4 triệu, tính 1,52 triệu request | 22,3 triệu, tính 1,12 triệu request |
| Durable Objects: tiền mỗi tháng nếu 24/7 | $5 + $0,15 = $5,15 | $5,15 |
| Durable Objects Free: request mỗi ngày nếu 24/7 (tỉ lệ 20:1) | khoảng 50.700 trên 100.000 | khoảng 37.200 trên 100.000 |

- Mọi số trong hai bảng là [SUY LUẬN] tính từ hạn mức và giá [ĐÃ KIỂM] ở mục 0.2.
- Tài liệu Cloudflare ghi tỉ lệ 20:1 "for compute requests billing-only"; chưa rõ tỉ lệ này có áp cho hạn mức 100.000 request mỗi ngày của gói Free hay không, nên dòng cuối có thể lạc quan; kịch bản sớm (10 người, 4 giờ mỗi ngày) chỉ khoảng 49.000 tin vào mỗi ngày nên vừa Free kể cả khi không có tỉ lệ [ĐÃ KIỂM câu chữ, SUY LUẬN hệ quả].
- Thời gian chạy Durable Objects: nếu mỗi tin xử lý khoảng 2 ms thì 30,4 triệu tin là khoảng 7.600 GB-giây, xa dưới 400.000 GB-giây có sẵn [SUY LUẬN].
- Phòng 8 người trên Supabase Free: 8 x 8 x 0,34 = 22 tin mỗi giây, quota 2 triệu đủ khoảng 25 giờ chơi mỗi tháng (bản đầy đủ khoảng 18,5 giờ) [SUY LUẬN].
- Băng thông mỗi điện thoại nhận khoảng 24 x 0,47 = 11 tin mỗi giây; khoảng 0,7 KB/giây với tin gọn qua Durable Objects, khoảng 2,8 KB/giây với vỏ tin Supabase [SUY LUẬN].

### 3.11 Lưu tiến trình theo tài khoản

- Hiện lưu ở `localStorage` khoá `xom-cau:choi:v1` mỗi 2 giây khi có thay đổi [ĐÃ KIỂM `game/README.md` mục 7].
- Online: bảng `ho_so` (một dòng mỗi người, cột `jsonb` cho trạng thái `S`, cột `phien_ban` để chống ghi đè), RLS `nguoi = auth.uid()`; ghi khi câu được, bán, mua, và gộp mỗi 30 giây [SUY LUẬN].
- Người chơi cũ chưa đăng nhập: lần đầu đăng nhập ẩn danh thì đẩy bản `localStorage` lên làm bản đầu của tài khoản [SUY LUẬN].
- 25 người ghi khoảng 2-6 lần mỗi phút là khoảng 1-2 lần ghi mỗi giây mỗi phòng, rất nhẹ với Postgres [SUY LUẬN].

## 4. An toàn chat cho người chơi trẻ

### 4.1 Lọc từ tục tiếng Việt

- Chuẩn hoá: `normalize('NFD')` rồi bỏ `\p{M}` biến "lồn" thành "lon", nhưng "đ" (U+0111) không tách được nên phải đổi tay đ thành d; `normalize('NFKC')` gộp chữ toàn khổ như "ｌồｎ" về "lồn" [ĐÃ KIỂM bằng thử Node v25.8.1, tham chiếu [String.normalize](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/normalize)].
- Thứ tự xử lý đề xuất: NFKC, chữ thường, rồi tách hai bản (còn dấu dạng NFC và bỏ dấu), gộp chữ lặp, bỏ dấu ngăn giữa các chữ (đ.ị.t, l-ồ-n), đổi chữ số và ký tự giống chữ (0 thành o, 1 thành l, @ thành a) [SUY LUẬN].
- Bỏ dấu tạo trùng với từ thường: "lon" (lon bia), "cu" (chim cu, cu Tí), "dit" (đít), "cac" (các), "buoi" (buổi, bưởi), "di" (đi), "du" (du lịch); riêng game câu cá còn có "cá đù", "cá lù đù", "cá bống cu" [ĐÃ KIỂM trường hợp "lon" bằng thử Node, SUY LUẬN các trường hợp còn lại].
- Vì vậy chỉ so theo từ nguyên vẹn, không so chuỗi con, và dùng hai danh sách [SUY LUẬN]:
  - Danh sách A, so trên bản còn dấu: từ tục đúng chính tả, chắc chắn.
  - Danh sách B, so trên bản bỏ dấu: chỉ viết tắt và cụm mà khi bỏ dấu không trùng từ thường; các từ dễ trùng chỉ được vào dưới dạng cụm nhiều từ.
- Danh sách khởi điểm (phải duyệt tay trước khi dùng) [SUY LUẬN]:
  - A: lồn, cặc, buồi, địt, đụ, đĩ, đéo, đếch, đù má, đụ má, địt mẹ, óc chó, mẹ mày, thằng ngu, con ngu, đồ ngu.
  - B: dm, dmm, dcm, dcmm, dkm, vl, vcl, vkl, cl, clgt, clm, cmm, cc (khi đứng một mình), ditme, dume, duma, "cai lon", "con di", "dau buoi", "oc cho".
  - Không bao giờ đưa vào từ trần: lon, cu, cac, dit, dis, del, di, du, buoi, dai, ngu, cho, ml, lol.
- Hạt giống tốt nhất tìm được: [blue-eyes-vn/vietnamese-offensive-words](https://github.com/blue-eyes-vn/vietnamese-offensive-words) (MIT, 430 dòng, 12 nhóm, cập nhật 2026-07-12), nhưng có nhiều từ trần dễ chặn nhầm như "cu", "cac", "dit", "ngu", nên phải lọc lại [ĐÃ KIỂM].
- Các thư viện lọc trên npm đã kiểm (`@2toad/profanity`, `glin-profanity`, danh sách `censor-text`) không có tiếng Việt; [obscenity](https://github.com/jo3-l/obscenity) (MIT) có cách xử lý ký tự lách luật đáng học nhưng chỉ có từ tiếng Anh [ĐÃ KIỂM].
- Đề xuất tự viết một module ES nhỏ dùng chung cho tên nhân vật và chat, chạy ở client (phản hồi ngay) và ở server (quyết định thật) [SUY LUẬN].
- Xử lý khi dính: danh sách A hoặc B thì che bằng "***" và cộng một điểm vi phạm; link, số điện thoại, quấy rối nặng thì không gửi và hiện "Tin nhắn có nội dung không phù hợp"; ẩn thầm (chỉ người gửi thấy) chỉ dùng cho tài khoản đang bị tự cấm vì spam [SUY LUẬN].
- Tên nhân vật: 2-16 ký tự, so cả chuỗi con với danh sách A và cụm dài của danh sách B, từ chối thay vì che; cấm "admin", "mod", "gm", "xomcau" [SUY LUẬN].

### 4.2 Báo cáo, chặn, tắt tiếng: nền tảng đòi gì

- Apple 1.2: "apps with user-generated content or social networking services must include: A method for filtering objectionable material from being posted to the app; A mechanism to report offensive content and timely responses to concerns; The ability to block abusive users from the service; Published contact information so users can easily reach you" [ĐÃ KIỂM] [App Review Guidelines 1.2](https://developer.apple.com/app-store/review/guidelines/#user-generated-content).
- Google Play UGC: người dùng phải đồng ý điều khoản trước khi tạo nội dung, có "an in-app system for reporting and blocking objectionable UGC and users"; tính năng tương tác 1:1 phải có chặn người [ĐÃ KIỂM] [Google Play UGC](https://support.google.com/googleplay/android-developer/answer/9876937?hl=en).
- Roblox: lọc chat là mặc định cho mọi người, chặn thông tin cá nhân và lời rủ ra ngoài nền tảng; báo cáo phải chỉ đúng tin cụ thể vì báo cáo từ trang hồ sơ thì người kiểm duyệt không thấy gì [ĐÃ KIỂM] [Roblox chat filtering](https://en.help.roblox.com/hc/en-us/articles/203313120-Safety-Features-Chat-Privacy-Filtering), [Roblox report](https://en.help.roblox.com/hc/en-us/articles/203312410-How-to-Report-Rule-Violations).
- Play Together: chặn tối đa 100 người, người bị chặn không thấy chat và biểu cảm của mình; có chat soạn sẵn và lọc theo ngôn ngữ [ĐÃ KIỂM] [Play Together block](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008495522), [Play Together chat](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008523221-What-is-Chat).
- ICO Age Appropriate Design Code (Anh): cài đặt mặc định phải "high privacy", thu ít dữ liệu nhất, có công cụ báo cáo dễ thấy [ĐÃ KIỂM] [ICO code standards](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/code-standards/).

### 4.3 Giới hạn tốc độ

- Mốc tham khảo: Twitch cho tài khoản thường "20 messages per 30 seconds" và "1 message per second per channel" [ĐÃ KIỂM] [Twitch rate limits](https://dev.twitch.tv/docs/chat/#rate-limits); Discord slowmode có các mốc từ 5 giây tới 6 giờ [ĐÃ KIỂM] [Discord slowmode](https://support.discord.com/hc/en-us/articles/360016150952-Slowmode-FAQ).
- Đề xuất cho Xóm Câu (mọi số là [SUY LUẬN]):
  - Độ dài tối đa 80 ký tự như ô nhập hiện tại (bong bóng trên đầu chibi đọc không nổi tin dài hơn).
  - Client: 1 tin mỗi 2 giây, dồn tối đa 3 tin mỗi 10 giây; nút Gửi mờ và đếm ngược.
  - Server: 5 tin mỗi 10 giây, 20 tin mỗi phút mỗi tài khoản; vượt thì tự cấm chat 60 giây.
  - Bỏ tin trùng trong 30 giây; tối đa 4 ký tự giống nhau liền nhau.
  - Chặn link, tên miền, chuỗi 9-11 chữ số (kể cả có cách hay chấm xen giữa), "zalo", "tele", "fb", "t.me", "ib", "inbox", để chặn lừa đảo và rủ ra ngoài.
  - Tài khoản mới (dưới 24 giờ hoặc chưa câu đủ 10 cá): 10 giây mỗi tin.
  - Leo thang: 3 lần dính danh sách A trong 10 phút thì cấm chat 5 phút; 3 báo cáo từ 3 người khác nhau trong 1 giờ thì cấm 30 phút và đưa vào hàng chờ duyệt; người bị cấm chat vẫn dùng được biểu cảm và câu nhanh.

### 4.4 Pháp lý Việt Nam (không phải tư vấn pháp lý)

#### 4.4.1 Nghị định 147/2024/NĐ-CP (hiệu lực 25/12/2024)

- Văn bản gốc: [vanban.chinhphu.vn](https://vanban.chinhphu.vn/?docid=211654&pageid=27160) (bản PDF quét, không trích chữ được) [ĐÃ KIỂM].
- Cổng game.gov.vn tóm tắt: "G1 Games: Video games with interactions among many players at the same time through the game server systems of enterprises" [ĐÃ KIỂM] [game.gov.vn](https://game.gov.vn/tin-tuc/current-regulations-on-online-video-games-government-decree-1472024nd-cp-on-the-management-provision-and-use-of-internet-services-and-cyber-information-decree-147-38n3).
- Xóm Câu bản online (nhiều người cùng lúc qua máy chủ) khớp định nghĩa G1; theo khoản 2 Điều 37, doanh nghiệp chỉ được phát hành G1 khi có Giấy phép cung cấp dịch vụ G1 và Quyết định phát hành [SUY LUẬN áp dụng; trích Điều 37 qua [thuvienphapluat](https://thuvienphapluat.vn/phap-luat/doanh-nghiep-duoc-phat-hanh-tro-choi-dien-tu-g1-tren-mang-khi-nao-dieu-kien-de-cap-giay-phep-tro-ch-197776-201775.html), nguồn thứ cấp].
- Doanh nghiệp G1 phải lưu "full name, date of birth, and phone number in Vietnam" và "Verify players' accounts via phone numbers in Vietnam"; người dưới 16 tuổi do cha mẹ đăng ký và quản lý giờ chơi [ĐÃ KIỂM] [game.gov.vn](https://game.gov.vn/tin-tuc/current-regulations-on-online-video-games-government-decree-1472024nd-cp-on-the-management-provision-and-use-of-internet-services-and-cyber-information-decree-147-38n3).
- Người dưới 18 tuổi: không quá 60 phút mỗi game và 180 phút mỗi ngày cho mọi game của doanh nghiệp; nhắc "Chơi quá 180 phút một ngày sẽ ảnh hưởng xấu đến sức khỏe" mỗi 30 phút [ĐÃ KIỂM] cùng nguồn.
- Chat trong game phải tuân điều kiện quản lý nội dung như mạng xã hội; phải có ít nhất một hệ thống máy chủ tại Việt Nam; có bộ phận nhận khiếu nại giữa người chơi [ĐÃ KIỂM] cùng nguồn.
- Vật phẩm ảo, xu không quy đổi ra tiền và người chơi không được mua bán vật phẩm với nhau [ĐÃ KIỂM] cùng nguồn và [mst.gov.vn](https://mst.gov.vn/nghi-dinh-147-2024-nd-cp-quan-ly-chat-che-dich-vu-tro-choi-dien-tu-tren-mang-va-thong-tin-tren-internet-197241227124622733.htm).
- Đang có dự thảo sửa Nghị định 147 (hội thảo 23/7/2026): xác thực bằng số điện thoại hoặc số định danh, điều chỉnh giới hạn giờ chơi người dưới 16 tuổi, cơ chế phát hành thử nghiệm cho game Việt có nội dung văn hoá [ĐÃ KIỂM] [abei.gov.vn](https://www.abei.gov.vn/hoat-dong-su-kien/sua-doi-bo-sung-mot-so-dieu-cua-nghi-dinh-1472024nd-cp-cach-tiep-can-moi-trong-quan-tri-khong-gian-so/119413).

#### 4.4.2 Luật An ninh mạng 116/2025/QH15 (hiệu lực 01/7/2026)

- Doanh nghiệp phải gỡ thông tin vi phạm chậm nhất 24 giờ sau khi có yêu cầu của lực lượng chuyên trách, khẩn cấp không quá 6 giờ; phải có công cụ để người dùng phản ánh, tố giác nhanh; trẻ em dùng dịch vụ có tài khoản thì cha mẹ đứng tên [ĐÃ KIỂM] [xaydungchinhsach.chinhphu.vn](https://xaydungchinhsach.chinhphu.vn/nhung-noi-dung-moi-trong-luat-an-ninh-mang-so-116-2025-qh15-119260629145615168.htm).

#### 4.4.3 Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 (hiệu lực 01/01/2026)

- Có mục riêng về dữ liệu trẻ em; sự đồng ý phải rõ ràng theo từng mục đích; dùng nền tảng ở ngoài lãnh thổ để xử lý dữ liệu thu tại Việt Nam là chuyển dữ liệu xuyên biên giới [ĐÃ KIỂM] [sav.gov.vn](https://www.sav.gov.vn/page/dangbokiemtoannhanuoc/bai-viet/tai-lieu-gioi-thieu-luat-bao-ve-du-lieu-ca-nhan).
- Doanh nghiệp nhỏ và khởi nghiệp được miễn lập hồ sơ đánh giá tác động trong 5 năm kể từ 01/01/2026, trừ khi xử lý dữ liệu nhạy cảm hoặc rất nhiều người [ĐÃ KIỂM] cùng nguồn.
- Supabase đặt ở Singapore, Cloudflare chạy ở nhiều nước, nên dữ liệu người chơi Việt Nam là chuyển xuyên biên giới [SUY LUẬN].

#### 4.4.4 Câu hỏi cần hỏi luật sư trước khi mở công khai

1. Xóm Câu online có là G1 và cần giấy phép trước khi mở cho người chơi Việt Nam không; nếu là cá nhân làm game, chưa có doanh nghiệp, thì vận hành thế nào; có đường "phát hành thử nghiệm" theo dự thảo sửa đổi không.
2. Một bản thử kín (danh sách mời, vài chục người) có cần giấy phép không.
3. Xác thực số điện thoại và cha mẹ đăng ký cho người dưới 16 tuổi áp dụng thế nào với đăng nhập ẩn danh.
4. Giới hạn giờ chơi người dưới 18 tuổi và lời nhắc 30 phút có bắt buộc ngay từ bản thử không.
5. Supabase Singapore và Cloudflare có đáp ứng yêu cầu "máy chủ tại Việt Nam" và chuyển dữ liệu xuyên biên giới không.
6. Giữ nhật ký chat tối thiểu bao lâu.
7. Tặng quà hoặc đổi cá giữa người chơi sau này có vướng quy định cấm mua bán vật phẩm ảo không.

### 4.5 Thiết kế an toàn đề xuất cho bản online đầu tiên

Mọi mục là [SUY LUẬN] dựa trên nguồn ở mục 4.1-4.4.

- Mặc định an toàn cho mọi người, không hỏi tuổi ở bản đầu; không có tin nhắn riêng 1:1, chỉ chat theo phòng.
- Biểu cảm và câu nhanh cho mọi người, kể cả người đang bị cấm chat: 8 biểu cảm (cười, khóc, giận, wow, tim, ngủ, cá, câu hụt) và 12 câu soạn sẵn kiểu Việt ("Chào cả nhà", "Ở đây cá cắn ghê", "Câu được con bự rồi!", "Hụt rồi huhu", "Ai cho mượn mồi", "Đi xe buýt qua Phố không?", "Tạm biệt nha", "Chờ chút", "Trời đẹp quá", "Loa phường kìa", "Ngon", "GG").
- Cài đặt "Ẩn chat tự do của người lạ": bật thì chỉ thấy biểu cảm và câu nhanh.
- Bấm tên hoặc bong bóng của người khác mở menu Báo cáo, Chặn, Tắt tiếng.
- Báo cáo phải gắn đúng một tin (hoặc tên nhân vật), chọn lý do (Chửi bậy, Quấy rối, Lừa đảo hoặc link hoặc số điện thoại, Nội dung người lớn, Tên không phù hợp, Khác); server chụp 10 tin quanh lúc đó vào báo cáo vì chat sẽ bị xoá theo hạn; mỗi người tối đa 5 báo cáo mỗi giờ.
- Bảng Postgres: `bao_cao` (người báo, người bị báo, id tin, phòng, lý do, ảnh chụp tin, trạng thái, người xử lý), `chan` (người chặn, người bị chặn, tối đa 200 mỗi người), `an_phat` (cấm chat, chỉ câu nhanh, khoá; hạn; lý do; ai ra), `tu_loc` (danh sách A, B, mẫu chặn; bật tắt; sửa không cần deploy).
- Chặn: không thấy chat, biểu cảm của người đó ở mọi phòng (Durable Objects bỏ ngay ở server, Supabase bỏ ở máy người nhận); vẫn thấy nhân vật đi lại; người bị chặn không được báo.
- Tắt tiếng: chặn tạm trong phiên, không ghi CSDL.
- Giữ chat 30 ngày rồi xoá bằng `pg_cron`; tin nằm trong báo cáo giữ 180 ngày sau khi xử lý (cần luật sư xác nhận, câu hỏi 6); không lưu IP trong bảng chat.
- Trang quản trị tối thiểu (`admin.html`, chỉ tài khoản có vai trò quản trị qua RLS): hàng chờ báo cáo với các nút cấm 1 giờ, 1 ngày, 7 ngày, chỉ câu nhanh 7 ngày, khoá, bỏ qua; tra người chơi; đổi tên bắt buộc; sửa bộ lọc; thống kê số tin bị che, bị chặn, bị báo cáo.
- Có Điều khoản sử dụng, Chính sách riêng tư, Quy tắc chat bằng tiếng Việt, bấm đồng ý trước lần chat đầu; email liên hệ hiện trong Cài đặt.

## 5. Lộ trình đề xuất

| Bước | Việc | Nghiệm thu |
| --- | --- | --- |
| 1 | Lớp mạng `mang.js` và giao thức mục 3.3; cho người câu giả chạy qua lớp mạng nội bộ (vòng lặp trong máy) | Người câu giả đi lại, câu, khoe y như cũ nhưng nhận lệnh qua tin; đếm được số tin mỗi phút thật |
| 2 | Tài khoản Supabase: bật đăng nhập ẩn danh và Turnstile; bảng `ho_so`; đẩy bản `localStorage` lên | F5 trên máy khác (cùng tài khoản đã nâng cấp) thấy đúng xu, giỏ, sổ cá |
| 3 | Worker và Durable Object phòng (hoặc phương án Supabase phòng 8): vào phòng, ảnh chụp, đi, câu, biểu cảm | Hai trình duyệt thật (máy tính và điện thoại ngang) thấy nhau đi, câu, giơ cá; 25 client giả bằng Node chạy 30 phút không lỗi; đo FPS điện thoại khi có 25 người thật qua mạng |
| 4 | Chat, bộ lọc, báo cáo, chặn, cấm chat, trang quản trị | Thử các ca: từ tục có dấu, không dấu, lách bằng chấm và cách, "cá đù" không bị che, link bị chặn, xả tin bị cấm 60 giây, người bị chặn biến khỏi chat |
| 5 | Chọn phòng, đổi phòng trong Bản đồ, đi cùng bạn | Phòng đầy tự xếp phòng khác và báo; đổi map giữ số phòng nếu còn chỗ |
| 6 | Loa phường thật, sự kiện chung (ý tưởng ở báo cáo game câu cá) | Cá Huyền Thoại trở lên được đọc loa trong phòng, Thần Thoại đọc toàn game; loa không đọc dồn quá 1 lần mỗi 30 giây |

## 6. Chỗ chưa chắc và giới hạn khảo sát

- Số tin mỗi người mỗi phút là ước lượng theo giả định chơi; phải đo lại ở bước 1 của lộ trình bằng người câu giả và người chơi thật.
- Độ trễ chỉ đo từ một máy, hai client cùng mạng, vị trí mạng không rõ; chưa đo từ điện thoại 4G ở Việt Nam, chưa đo Durable Objects.
- Chưa rõ tỉ lệ 20:1 của Cloudflare có áp cho hạn mức ngày của gói Free hay không (mục 3.10).
- Thời gian xử lý mỗi tin của Durable Object (2 ms) là ước lượng; Cloudflare lấy 10 ms trong ví dụ giá, vẫn xa dưới hạn mức có sẵn.
- Supabase có trường `max_bytes_per_second` (mặc định 100.000 byte mỗi giây) trong mã nguồn server nhưng không có trên trang hạn mức; chưa rõ có áp trên dịch vụ đám mây không [ĐÃ KIỂM có trường] [tenant.ex](https://github.com/supabase/realtime/blob/main/lib/realtime/api/tenant.ex).
- Phần pháp lý tóm tắt từ cổng thông tin và nguồn thứ cấp; văn bản gốc Nghị định 147 là bản quét chưa đọc trực tiếp được.

## 7. Nguồn chính

- Supabase Realtime: [limits](https://supabase.com/docs/guides/realtime/limits), [settings](https://supabase.com/docs/guides/realtime/settings), [broadcast](https://supabase.com/docs/guides/realtime/broadcast), [presence](https://supabase.com/docs/guides/realtime/presence), [authorization](https://supabase.com/docs/guides/realtime/authorization), [protocol](https://supabase.com/docs/guides/realtime/protocol), [concepts](https://supabase.com/docs/guides/realtime/concepts), [postgres-changes](https://supabase.com/docs/guides/realtime/postgres-changes), [benchmarks](https://supabase.com/docs/guides/realtime/benchmarks), [error_codes](https://supabase.com/docs/guides/realtime/error_codes).
- Supabase tính tiền: [realtime-messages](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-messages), [realtime-peak-connections](https://supabase.com/docs/guides/platform/manage-your-usage/realtime-peak-connections), [egress](https://supabase.com/docs/guides/platform/manage-your-usage/egress), [cost-control](https://supabase.com/docs/guides/platform/cost-control), [billing-faq](https://supabase.com/docs/guides/platform/billing-faq), [pricing](https://supabase.com/pricing), [free-project-pausing](https://supabase.com/docs/guides/platform/free-project-pausing).
- Supabase Auth: [auth-anonymous](https://supabase.com/docs/guides/auth/auth-anonymous), [rate-limits](https://supabase.com/docs/guides/auth/rate-limits), [auth-captcha](https://supabase.com/docs/guides/auth/auth-captcha), [jwts](https://supabase.com/docs/guides/auth/jwts), [signing-keys](https://supabase.com/docs/guides/auth/signing-keys).
- Mã nguồn: [supabase/realtime](https://github.com/supabase/realtime), [supabase/supabase-js realtime-js](https://github.com/supabase/supabase-js/tree/master/packages/core/realtime-js).
- Cloudflare: [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/), [DO limits](https://developers.cloudflare.com/durable-objects/platform/limits/), [DO websockets](https://developers.cloudflare.com/durable-objects/best-practices/websockets/), [DO lifecycle](https://developers.cloudflare.com/durable-objects/concepts/durable-object-lifecycle/), [DO data location](https://developers.cloudflare.com/durable-objects/reference/data-location/), [Workers limits](https://developers.cloudflare.com/workers/platform/limits/).
- Khác: [Colyseus docs](https://docs.colyseus.io/), [Colyseus pricing](https://colyseus.io/pricing), [PartySocket](https://docs.partykit.io/reference/partysocket-api/), [Fly.io pricing](https://docs.fly.io/about/pricing), [Vercel WebSockets](https://vercel.com/docs/functions/websockets).
- An toàn và pháp lý: các link trong mục 4.
