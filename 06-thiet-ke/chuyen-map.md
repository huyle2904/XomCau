# Cơ chế chuyển map cho Xóm Câu

Ngày soạn: 2026-10-01.
Phạm vi: chỉ cơ chế chuyển map.
Nội dung từng map, danh sách cá, giá tiền và cách vẽ map để các lượt sau.
Tên map là tên tạm lấy từ mảng `VUNG` trong `src/man-hinh/gui-xem-truoc-man.js`.
Tài liệu này không sửa code, asset hay AGENTS.md.

## 0. Tóm tắt

Đề xuất MỘT cơ chế: "Cổng - Bến - Bản đồ".
Cả ba là ba bộ mặt của cùng một đối tượng dữ liệu là cổng (gate).

1. Cổng đường: map nối nhau bằng một lối đi có thật (đường ra làng, cầu, bờ đê).
   Đi vào vùng cổng và đứng 0,35 giây thì tự sang map kế, không cần bấm gì, ở cả PC lẫn cảm ứng.
2. Bến và cửa: bấm "Vào" hoặc "Lên đò" (giống phím E của ben-dua).
   Dùng cho cửa nhà, bến đò, bến cảng.
3. Bản đồ GUI: thành sơ đồ nối các map.
   Dịch chuyển nhanh tới map ĐÃ TỚI (miễn phí, hồi 30 giây), chỉ đường tới map chưa tới, đổi phòng.
4. Không map nào bị khoá bằng cấp hay tiền.
   Cần câu chỉ hạn chế việc câu: cổng, bản đồ và banner báo "Hợp / Hơi yếu / Quá yếu", không bao giờ chặn đường.
5. Phòng (kênh) đi theo người chơi qua các map, tối đa 20 người một phòng, đầy thì tự xếp phòng khác.
6. Ven Biển và Biển Khơi để `pending` nhưng đã có chỗ trong sơ đồ.
   Có nội dung thì chỉ đổi cờ, không đổi cơ chế.

Màn Bản đồ hiện có phải đổi: bỏ khoá cấp, thêm "đã tới", chip độ hợp cần, phòng cho mọi map đã tới (mục 3.7).
Có 11 câu cần bạn chốt ở mục 5.

## 1. Tham chiếu nhanh

Từ báo cáo ben-dua (`05-tham-khao/ben-dua/bao-cao.md`) và hiểu biết chung, không khảo sát thêm.

- ben-dua: cửa nhà bấm E, chuyển tức thì; trạm xe buýt có nhãn "Chọn địa điểm" nối các map lớn (chuỗi trong bundle, hộp chọn chưa quan sát); chat và hiện diện theo phòng; chưa thấy GUI bản đồ.
- MapleStory: cổng bấm mũi tên lên; dịch chuyển nhanh chỉ tới nơi đã tới và có thời gian hồi.
- Stardew Valley: đi qua mép map; xe buýt, thuyền là phương tiện có vé, mở dần theo tiến trình.
- Club Penguin: bản đồ GUI bấm là tới ngay, vẫn có đi bộ giữa các phòng.
- Habbo: danh bạ phòng sắp theo số người, có nút tìm bạn.
- Avatar (TeaMobi): hồ câu chia theo độ khó, cần tốt thì câu được hồ to; người chơi tự tìm "khu" ít người.
- Fisch (Roblox): cần mở đầu giới hạn cá lớn; thuyền để rời vùng đầu.

Rút ra:

- Phần lớn có hai lớp: đi bộ qua cổng là chính, dịch chuyển nhanh có điều kiện "đã tới" là phụ.
- Game câu cá hạn chế bằng cần chứ không bằng đường đi, đúng ý bạn.
- Kênh nên tự xếp để người chơi khỏi phải đi tìm phòng vắng.

## 2. Phương án và bảng chấm

- (a) Mép map hoặc ô dịch chuyển: đi vào là tự sang.
- (b) Cổng, cửa, bến: tới nơi rồi bấm tương tác.
- (c) GUI bản đồ: bấm là đi ngay.
- (d) Phương tiện (xe buýt, đò, thuyền) và GUI chọn điểm đến.
- (e) Kết hợp: cổng đi bộ (chạm tự sang, cửa và bến thì bấm) cộng Bản đồ nhanh cho nơi đã tới.

Thang 1 đến 5, 5 là tốt nhất; đây là phán đoán thiết kế, không phải đo đạc.

| Tiêu chí | (a) | (b) | (c) | (d) | (e) |
| --- | --- | --- | --- | --- | --- |
| Cảm giác xóm liền mạch | 5 | 4 | 1 | 3 | 5 |
| Dễ dùng trên điện thoại | 4 | 4 | 5 | 3 | 5 |
| Người mới không lạc | 3 | 3 | 5 | 3 | 5 |
| Ghép phòng, kênh nhiều người | 2 | 3 | 5 | 4 | 5 |
| Tải và tách asset theo map | 4 | 4 | 2 | 4 | 4 |
| Tiến trình (đi mọi map, câu hạn chế theo cần) | 4 | 4 | 4 | 3 | 5 |
| Gặp người chơi khác | 5 | 4 | 2 | 4 | 4 |
| Chống chán vì đi bộ xa | 2 | 2 | 5 | 3 | 4 |
| Mở rộng ven biển, biển khơi | 3 | 4 | 3 | 5 | 5 |
| Dễ làm, dễ bảo trì | 4 | 4 | 5 | 2 | 3 |
| Tổng (tối đa 50) | 36 | 36 | 37 | 34 | 45 |

Chọn (e).

- (c) đứng thứ hai nhưng chấm 1 ở "xóm liền mạch", là điều cốt lõi của ý "đi sang mép phải map".
- (a) và (b) yếu ở chống chán đi bộ, (e) bù bằng dịch chuyển nhanh.
- (d) hợp biển khơi nhất nên (e) dùng (d) riêng cho Biển Khơi.
- (e) khó hơn một chút nhưng cả ba bộ mặt dùng chung một mô hình dữ liệu (mục 4).

## 3. Đề xuất: "Cổng - Bến - Bản đồ"

### 3.1 Luật nền

1. Mọi map đi tới được: không khoá cấp, không khoá tiền, không vé bắt buộc cho đường bộ.
2. Hạn chế theo cần chỉ ảnh hưởng việc câu, không ảnh hưởng đường đi.
3. Hai ngoại lệ có lý do trong thế giới: map ẩn (chưa ai tìm ra cổng bí mật) và Biển Khơi (cần thuyền).
4. Chỉ rời map cũ SAU KHI đã tải xong map đích và đã vào được phòng đích.
5. Map đã tới được "đóng dấu" một lần, dấu này mở dịch chuyển nhanh.
6. Mép map không phải cổng phải bị chặn bằng cảnh vật (nước sâu, hàng rào, bụi rậm), không dùng tường vô hình lộ liễu (ràng buộc cho bước vẽ map).

### 3.2 Sơ đồ nối map

```mermaid
flowchart LR
  AL["Ao Làng<br/>map chính, điểm đầu"]
  MR["Mương Ruộng"]
  BS["Bến Sông"]
  VB["Ven Biển<br/>pending"]
  BK["Biển Khơi<br/>pending, cần thuyền"]
  GL["Giếng Làng<br/>ẩn, cổng bí mật"]
  VT["Vực Thẳm Lân Quang<br/>chưa xếp chỗ"]

  AL <-->|"cổng đường"| MR
  AL <-->|"cổng đường"| BS
  BS <-->|"cổng đường, pending"| VB
  VB <-->|"bến cảng + thuyền, pending"| BK
  AL -.->|"cổng bí mật"| GL
  BK -.->|"gợi ý, chưa chốt"| VT

  classDef main fill:#fff3c4,stroke:#6b4028,stroke-width:3px;
  classDef pend fill:#eeeeee,stroke:#888888,stroke-dasharray: 5 5;
  classDef hid fill:#e8e0f0,stroke:#664488,stroke-dasharray: 2 3;
  class AL main;
  class VB,BK,VT pend;
  class GL hid;
```

- Ao Làng là hub có hai cổng đường ra, người mới sinh ra ở đây (Q10).
- Ven Biển và Biển Khơi là `pending`: cổng đường ở Bến Sông và bến cảng ở Ven Biển hiện thành biển báo "Đường đang làm", chưa tương tác được.
- Giếng Làng ẩn khỏi Bản đồ cho tới khi tìm ra cổng bí mật (Q6).
- Vực Thẳm Lân Quang chưa xếp vị trí (Q11).

### 3.3 Cổng: đặt ở đâu, kích hoạt thế nào

| Loại | Đặt ở | Kích hoạt | Dùng cho |
| --- | --- | --- | --- |
| `duong` | cuối một lối đi ở mép map, có bảng chỉ đường | chạm: đứng trong vùng cổng 0,35 giây | map đất liền kề nhau |
| `cua` | cửa nhà, cổng đình | bấm: hiện nút "Vào" | map trong nhà (nếu có) |
| `ben` | bến đò, bến cảng, trạm xe | bấm: mở hộp "Chọn điểm đến" nếu có nhiều đích | nước, nơi xa, cần phương tiện |
| `bi-mat` | do bước nội dung quyết | chạm, ẩn cho tới khi tìm ra | map ẩn |

Đặt cổng:

- Cổng `duong` nằm cuối một lối đi nhìn thấy, không nằm giữa bãi câu.
- Mỗi cổng có bảng chỉ đường ghi tên map đích và chip độ hợp cần (3.6).
- Cổng của map chính cách Ông Ba và vùng câu tập sự ít nhất một màn hình, để người mới đọc bảng hướng dẫn không bước nhầm ra ngoài.
- Mục tiêu: hai cổng liền kề cách nhau không quá khoảng 25 giây đi bộ (`TOC_DO = 135` px/giây trong `src/man-hinh/gui-xem-truoc.js`, map rộng 3200 px đi hết bề ngang khoảng 24 giây).

Kích hoạt:

- PC: đi vào vùng cổng (WASD hoặc click), hiện vòng đếm 0,35 giây quanh nhân vật, bước ra thì huỷ.
  Click bảng chỉ đường thì tự đi tới cổng.
  Cổng `cua` và `ben`: chip "E Vào" như ben-dua.
- Cảm ứng: giống PC (joystick đi vào vùng cổng); không có nút thêm.
  Chạm bảng chỉ đường thì tự đi tới cổng.
  Cổng `cua` và `ben` hiện nút tròn "Vào" gần nút câu.
- Vòng đếm 0,35 giây chống chạm nhầm khi joystick lệch tay.

Hiệu ứng và xuất hiện:

- Mờ dần 0,25 giây, đổi map, sáng dần 0,25 giây nếu đã tải xong.
  Chưa tải xong thì hiện màn tải nhẹ có tên map và thanh %.
- Cổng `ben` có thể thêm hoạt cảnh xe hoặc đò 1 đến 3 giây, vừa che thời gian tải vừa đúng cảm giác phương tiện (tuỳ bước vẽ).
- Xuất hiện ở `spawn` của cổng đối ứng, quay mặt vào trong, cách vùng cổng khoảng 40 px.
  Cổng đối ứng nghỉ tới khi người chơi bước ra khỏi vùng và thêm 0,5 giây, tránh bị sang lại ngay.
- Tải trước: khi người chơi vào "vùng báo trước" của cổng (mặc định cách 400 px), client tải ngầm gói tài nguyên map đích.
  Giữ trong bộ nhớ map hiện tại cộng hai map vừa đi qua; gói dùng chung (rig nhân vật, GUI, icon cá) tải một lần.

Nhớ vị trí cũ:

- Sang map qua cổng: luôn ở `spawn` của cổng đối ứng, để thế giới nhất quán.
- Dịch chuyển nhanh: ở `diemDenNhanh` của map đích.
- Tải lại trang hoặc rớt mạng: quay về đúng map, phòng, toạ độ đã lưu cùng dữ liệu tài khoản.

Cổng mềm cho người mới:

- Chưa nhận cần từ Ông Ba mà bước vào cổng của map chính: hiện hộp một lần "Ông Ba có cần câu cho đấy, đi nhận không?" với "Quay lại" và "Cứ đi".
- Chọn "Cứ đi" thì sang bình thường, hộp không hiện lại.
- Không phải khoá, chỉ nhắc (Q5).

Lỗi:

- Phòng đích đầy hoặc quá thời gian (đề xuất 5 giây): máy chủ xếp phòng thay thế theo 3.5.
- Nếu vẫn lỗi: nhân vật giữ ở map cũ, đẩy lùi khỏi vùng cổng 40 px, hiện thông báo.

### 3.4 Lần đầu tới, dịch chuyển nhanh, chi phí

- Lần đầu tới một map: phải tới bằng chính đường đi (đi bộ qua cổng, hoặc phương tiện nếu là cổng `ben`).
  Lý do: giữ cảm giác khám phá một xóm liền mạch, người chơi biết đường thật trước khi dùng đường tắt.
- Vào map lần đầu thì máy chủ đóng dấu `daToi`, banner một dòng "Lần đầu tới <tên map>" kèm chip độ hợp cần.
  Không bắt làm nhiệm vụ nào; nhiệm vụ chào mừng là việc của bước nội dung.

| Quy tắc dịch chuyển nhanh | Đề xuất | Lý do |
| --- | --- | --- |
| Đi tới đâu | chỉ map đã có dấu `daToi` | giữ khám phá |
| Dùng từ đâu | mọi nơi, trừ lúc đang thả hoặc kéo cá | tiện trên cảm ứng, không đứt cá giữa chừng |
| Xuất hiện ở | `diemDenNhanh` của map đích | tránh rơi giữa chỗ câu của người khác |
| Chi phí | miễn phí | tiền để dành nâng cần, thêm khoản chi đi lại làm chậm mục tiêu chính (Q2) |
| Hồi | 30 giây sau mỗi lần | chống nhảy qua lại làm nặng máy chủ |
| Biển Khơi | không dùng được từ ngoài, chỉ qua bến cảng khi có thuyền | xem 3.8 |

Phương tiện trong thế giới (xe, đò, thuyền) là lớp sau: chỉ là điều kiện của cổng `ben`, ví dụ `dieuKien: [{ kieu: "co-vat-pham", id: "thuyen" }]`, không phải cơ chế riêng.

### 3.5 Phòng và kênh

Mỗi lần sang map, máy chủ chọn phòng theo thứ tự:

1. Đi cùng bạn (lời mời hoặc "Đi tới chỗ bạn"): vào phòng của bạn nếu còn chỗ, được thêm 4 chỗ mềm để bạn bè không bị tách.
2. Giữ số kênh: phòng cùng số ở map đích còn ít nhất 2 chỗ trống thì vào đó.
   Bản xem trước đã giữ `S.phong` như thuộc tính toàn cục của người chơi nên ý này khớp.
3. Không được thì vào phòng đông nhất còn ít nhất 25% chỗ trống.
4. Chưa có phòng nào thì mở phòng mới mang số nhỏ nhất còn trống.

Đổi phòng thủ công: trong Bản đồ, mỗi map đã tới có chip phòng như màn hiện tại ("Phòng 2 14/20", phòng đầy thì xám chữ "đầy").
Phòng đầy khi sang map thì tự xếp phòng thay thế và báo "Phòng đầy, bạn được xếp vào Phòng N".
Chat, thấy người chơi khác và sự kiện chung thuộc về phòng.

### 3.6 Hạn chế câu theo cần, thể hiện ở map đích

Không bao giờ chặn đường; chỉ báo độ hợp cần ở năm chỗ:

1. Bảng chỉ đường ở cổng: chip độ hợp ba màu theo cần đang dùng.
2. Bản đồ GUI: cùng chip, cộng một dòng giới thiệu map.
3. Banner khi vừa sang map, một dòng như "Ở đây cá khoẻ, cần của bạn hơi yếu", kèm nút "Xem cần hợp" mở tab Cần câu.
4. HUD: chip nhỏ cạnh tên map, chạm để xem lại.
5. Giao diện câu: thanh độ hợp và cảnh báo "dây dễ đứt" (do bước nội dung).
   Có thể thêm lời NPC (Ông Ba, Bà Năm) và tin loa phường.

| Mức | Chip | Ý nghĩa |
| --- | --- | --- |
| `hop` | xanh | cần đủ sức, đúng loại nước |
| `yeu` | vàng | câu được nhưng dễ đứt dây, hay thả cá lớn |
| `qua-yeu` | đỏ | câu được cá nhỏ, cá lớn nhất định thoát |

Cả ba mức đều cho quăng cần.
Công thức tính mức do bước nội dung chốt (so chỉ số cần trong `CAN`, kể cả thuộc tính "hợp", với `canKhuyenNghi` của map); cơ chế chỉ quy định đầu ra là ba mức trên.

### 3.7 Màn Bản đồ hiện có đổi thành gì

Màn hiện tại (hàm `veBanDo`, mảng `VUNG`) khoá theo cấp, chỉ Ao Làng có phòng, "Đi tới" chỉ hiện khi đủ cấp.

| Thành phần | Hiện tại | Đổi thành |
| --- | --- | --- |
| Khoá | `cap` khoá nút; `cap: 0` hiện "Chưa ai biết cách mở" | bỏ khoá cấp; chỉ còn: mở, cần thuyền, ẩn hoặc pending |
| Nút | "Đi tới" (đủ cấp) hoặc nút khoá | "Đi tới" (đã tới), "Chỉ đường" (chưa tới), "Cần thuyền", "Sắp mở" |
| Chip "Cấp N" | yêu cầu cấp | chip độ hợp cần ba màu (3.6) |
| Phòng | chỉ Ao Làng | mọi map đã tới có chip phòng |
| Bố cục | 5 thẻ lưới | sơ đồ nối như 3.2 cộng thẻ chi tiết của nút đang chọn (màn hẹp: sơ đồ trên, thẻ dưới) |
| Map ẩn | "Giếng Làng" luôn hiện, khoá | ẩn cho tới khi tìm ra (Q6) |
| Chân trang | "Lên cấp bằng cách câu cá..." | gợi ý nâng cần |
| `S.phong` | toàn cục | giữ, dùng làm kênh dính |

"Chỉ đường" cho map chưa tới: một mũi tên HUD hướng về cổng kế tiếp trên đường tới map đó, không tự đi hộ ở bản đầu (Q8).
Nút `di-vung` trong bản xem trước (hiện báo "chưa đi được") khi làm thật sẽ gọi luồng ở 3.3 với điều kiện và hồi ở 3.4.

### 3.8 Biển Khơi

- Ra bằng thuyền: đi bộ tới bến cảng (cổng `ben`) ở Ven Biển rồi bấm "Ra khơi"; điều kiện là có vật phẩm thuyền.
  Không có thuyền thì bảng bến và Bản đồ ghi "Cần thuyền" (Q3).
- Khác map thường:
  - `cheDo: thuyen`: nhân vật ngồi trên thuyền, đi tự do trên nước, không có đường bộ.
  - Hoạt cảnh "đang ra khơi" 2 đến 4 giây che thời gian tải.
  - Lối về là nút cố định "Về bến", miễn phí, không hồi, đưa về bến cảng Ven Biển.
  - Dịch chuyển nhanh từ Bản đồ chỉ vào Biển Khơi khi có thuyền và đang ở bến cảng; muốn sang map khác phải "Về bến" trước.
  - Sức chứa phòng có thể khác map thường (bước nội dung quyết).
- Thêm vùng biển (khơi gần, khơi xa) dùng cùng cổng `ben` với nhiều đích: hiện hộp "Chọn điểm đến".

## 4. Mô hình dữ liệu tối thiểu

Để bước nội dung và bước vẽ map chỉ cần điền dữ liệu, không đụng cơ chế.
Tên trường kiểu tiếng Việt không dấu như `gui-xem-truoc-man.js`; kiểu ghi theo TypeScript chỉ để mô tả.

```ts
type Huong = 'xuong' | 'trai' | 'phai' | 'len';

type Map = {
  id: string;                          // 'ao-lang', 'ben-song', ...
  ten: string;
  moTa: string;                        // một câu cho Bản đồ
  trangThai: 'san-sang' | 'pending';   // pending: có trong sơ đồ, chưa có phòng
  an: boolean;                         // true: ẩn khỏi Bản đồ tới khi tìm ra
  cheDo: 'bo' | 'thuyen';
  kichThuoc: { w: number; h: number }; // px thế giới, chốt ở bước vẽ map
  taiNguyen: { manifest: string; baoTruoc: number }; // manifest riêng của map, bán kính tải trước
  phong: { toiDa: number; choMem: number };          // mặc định 20 và 4
  cau: { tagNuoc: string[]; canKhuyenNghi: { canId: string; cap: number } | null; ghiChu: string };
  diemDenNhanh: { x: number; y: number; huong: Huong };
  cong: Cong[];
};

type Cong = {
  id: string;                          // duy nhất trong map
  loai: 'duong' | 'cua' | 'ben' | 'bi-mat';
  kichHoat: 'cham' | 'bam';
  vung: { x: number; y: number; w: number; h: number };
  nhan: string;                        // chữ trên bảng chỉ đường
  den: { map: string; cong: string }[]; // 1 đích: sang thẳng; nhiều đích: hiện hộp chọn
  spawn: { x: number; y: number; huong: Huong }; // nơi người từ cổng đối ứng xuất hiện ở MAP NÀY
  chamGiay: number;                    // mặc định 0.35
  dieuKien: DieuKien[];                // rỗng = mở với mọi người
  mem: { khi: 'chua-co-can'; hoi: string } | null;
  trangThai: 'mo' | 'dong-tam';        // dong-tam: map đích pending, hiện biển báo
};

type DieuKien =
  | { kieu: 'co-vat-pham'; id: string }   // ví dụ thuyền
  | { kieu: 'da-biet'; id: string };      // bí mật đã ghi nhận

type DuLieuDiChuyen = {                   // lưu cùng dữ liệu tài khoản
  viTri: { map: string; phong: number; x: number; y: number };
  daToi: string[];
  daBiet: string[];
  kenh: number;
  hoiNhanhDen: number | null;             // ms
  daHoiCongMem: boolean;
};

type Phong = { khoa: string; mapId: string; so: number; nguoiHienTai: number; toiDa: number };  // khoa = `${mapId}#${so}`
```

Quy ước:

- `den[].cong` phải trỏ tới một cổng có thật ở map đích và cổng đó trỏ ngược lại; kiểm khi nạp dữ liệu.
- Lớp kiểm dữ liệu cấm `dieuKien` loại cấp hoặc tiền ở cổng `duong` và `bi-mat`, để giữ luật 1.
- Cổng `bi-mat` bắt buộc có `dieuKien` loại `da-biet`.

Mỗi map là một phòng nhiều người chơi như thế nào:

- Map là khuôn tĩnh, phòng là bản chạy của khuôn: một map chạy nhiều phòng song song, mỗi phòng tối đa `phong.toiDa` người.
- Người chơi luôn ở đúng một phòng; chat, thấy người khác, sự kiện chung gắn với `khoa` của phòng (cùng ý `roomKey` của ben-dua).
- Tiền, giỏ cá, cần câu, tiến trình thuộc về tài khoản, không phụ thuộc phòng.
- Chỉ map `san-sang` mới có phòng; map `pending` không có phòng.

Chỗ cắm cho các bước sau:

- Bước nội dung điền: `moTa`, `cau.*`, công thức ba mức độ hợp cần, `dieuKien` của cổng đặc biệt (thuyền, bí mật), lời NPC.
- Bước vẽ map điền: `kichThuoc`, `taiNguyen.manifest`, `vung` và `spawn` của từng cổng, `diemDenNhanh`, bảng chỉ đường trên cảnh.
- Cơ chế không đòi bước vẽ map chọn kiểu nào (một tấm nền, nhiều lớp, tile); chỉ cần mỗi map có kích thước, hệ toạ độ chung và danh sách cổng.
- Sự kiện để hệ khác cắm vào: `map:vao`, `map:roi`, `cong:cham`, `cong:dung`, `chuyen:nhanh`.

## 5. Câu hỏi mở cần bạn chốt

| # | Câu hỏi | Lựa chọn | Đề xuất |
| --- | --- | --- | --- |
| Q1 | Cổng đường tự sang hay phải bấm? | A. Chạm, đứng 0,35 giây là sang. B. Luôn bấm E hoặc nút. C. Chạm nhưng luôn hỏi xác nhận | A: gần ý "đi sang mép phải map", ít bước nhất trên điện thoại |
| Q2 | Dịch chuyển nhanh? | A. Tới map đã tới, mọi nơi, miễn phí, hồi 30 giây. B. Chỉ tại bến hoặc trạm. C. Tốn ít xu theo khoảng cách. D. Không có | A: tiền để nâng cần, không thêm khoản chi đi lại |
| Q3 | Biển Khơi có cần thuyền? | A. Cần thuyền (mua hoặc mở khoá). B. Không, đi qua cầu cảng như map thường. C. Cần vé đò mỗi lần rồi mới có thuyền riêng | A: khớp ý "sau này mua thuyền", ngoại lệ có lý do trong thế giới |
| Q4 | Số phòng đi theo người chơi? | A. Kênh dính, đầy thì tự xếp. B. Mỗi map tự xếp độc lập. C. Hỏi người chơi mỗi lần | A: bạn bè cùng "Phòng 3" gặp lại nhau xuyên các map |
| Q5 | Người mới chưa nhận cần mà đi ra khỏi map chính? | A. Cổng mềm: hỏi một lần rồi cho đi. B. Chặn cứng tới khi nhận cần. C. Không nhắc | A: không khoá đường mà vẫn đưa về phía Ông Ba |
| Q6 | Giếng Làng (map ẩn) có hiện trên Bản đồ? | A. Ẩn hẳn tới khi tìm ra. B. Hiện "???". C. Hiện, khoá "bí mật" như bản xem trước | A: đúng tinh thần bí mật, tin đồn qua loa phường |
| Q7 | Cấp độ còn dùng cho chuyển map? | A. Bỏ khỏi chuyển map. B. Chỉ làm gợi ý hiển thị. C. Giữ khoá cấp cho vài map đặc biệt | A: cần câu đã là trục tiến trình, thêm cấp thành hai trục chồng nhau |
| Q8 | Đi cùng bạn sang map chưa tới? | A. Chỉ khi đã tới, chưa tới thì "Chỉ đường". B. Cho đi luôn và đóng dấu. C. Chỉ đưa tới cổng vào của map đó | A: giữ khám phá; C nếu muốn bạn bè dễ rủ nhau |
| Q9 | Sức chứa mỗi phòng? | A. 20 cộng 4 chỗ mềm. B. 40. C. Khác nhau theo map | A: khớp bản xem trước; ben-dua cho 80 nhưng cần thử tải trên điện thoại trước khi tăng |
| Q10 | Ao Làng có mấy cổng đường ra? | A. 2. B. 1, chuỗi thẳng. C. 3 | A: người mới thấy lựa chọn mà không ngợp |
| Q11 | Vực Thẳm Lân Quang đặt ở đâu? | A. Nối từ Biển Khơi như điểm sâu. B. Nhánh từ Bến Sông. C. Map ẩn thứ hai | A: sinh vật đặc sản (`kraken-con`) nghe như sinh vật biển; chỉ gợi ý, để bước nội dung quyết |

## 6. Giới hạn

- Phần tham chiếu mục 1 không khảo sát thêm và không dẫn nguồn ngoài báo cáo ben-dua, theo yêu cầu thu hẹp phạm vi.
- Các số trong tài liệu (0,35 giây, 30 giây, 400 px, 25 giây đi bộ, 5 giây quá thời gian, sức chứa 20 cộng 4) là đề xuất để thử, chưa đo trên Xóm Câu.
- Bảng chấm ở mục 2 là phán đoán thiết kế.
- Chưa chơi các map Chợ và Hội An của ben-dua, nên chưa biết ben-dua khoá map xa thế nào.
