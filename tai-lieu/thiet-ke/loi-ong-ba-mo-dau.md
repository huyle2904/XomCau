# Lời Ông Ba khi người chơi mới vào game

Bản để người dùng sửa nội dung.
Sửa thẳng vào cột "Lời" (giữ `<b>...</b>` nếu muốn chữ đậm), rồi báo main; main chép vào `npc/du-lieu.json`.
Nguồn hiện tại: `npc/du-lieu.json` mục `ong-ba` (`keChuyen`, `nhiemVu`, `noi`).

## 1. Màn mở đầu (Ông Ba kể chuyện, chạy 1 lần khi vừa tạo nhân vật)

| Bước | Cảnh đang hiện | Lời | Nút |
| --- | --- | --- | --- |
| 1 | Ông Ba đứng trước quán, cây gạo phía sau | Ê, người mới về xóm hả con? Ông là Ông Ba, câu ở bến này từ hồi còn để chỏm. | Tiếp |
| 2 | Ô tranh: rác trôi, ghe hút cát, ống nước thải | Mấy năm nay không chỉ nước ở vùng này mà ở các vùng khác đều xuất hiện các hiện tượng lạ, chắc là do bị làm ô nhiễm quá mức. | Tiếp |
| 3 | Camera xuống mặt sông, ánh ngọc loé dưới nước | Ông nghe đồn dưới đáy nước nứt ra mấy khe. Còn cụ thể ở đâu, từ khi nào thì không ai chắc. | Tiếp |
| 4 | Bóng lớn lướt qua dưới nước | Từ đó không chỉ mấy con cá thường, mà thỉnh thoảng có người còn câu được mấy con sinh vật kì lạ, chả ai biết từ đâu ra. | Tiếp |
| 5 | Xem trước Nước xoáy vài giây | Để ý cứ hễ trời đổi bất thường, nước sông xoáy tròn, là mấy con đó hay lên nhất. Mỗi lần như thế lại có thông báo trên loa phường. | Tiếp |
| 6 | Trời sáng lại, camera về hai người | Người ta đồn dưới đó là Thuỷ Cung, nhưng mà thật hay không thì Ông cũng chịu. Con câu được thì đem lại Ông, Ông trả giá cao. | Dạ! |
| 7 | Hiện quà, mũi tên chỉ bến đá | Nè, tặng con cây <b>Cần Tre</b> với ít mồi. Ra bến đá câu thử 3 con, được thì đem lại Ông. | Cảm ơn Ông |

Các chữ khác của màn mở đầu:

| Chỗ | Lời |
| --- | --- |
| Nút xem lại trong hộp nói chuyện Ông Ba | Nghe chuyện khe nứt |
| Bảng tin khi người chơi bấm Bỏ qua | Đáy sông nứt khe rồi, thỉnh thoảng có con lạ trồi lên. Trời đổi thì canh nha! |
| Loa phường cho người chơi cũ (đã có tiến trình, không bị ép xem) | Alo alo! Ông Ba có chuyện lạ dưới sông muốn kể, ghé quán nước nghe nha. |

## 2. Chuỗi việc người mới (sau màn mở đầu)

| Việc | Tên việc | Mô tả hiện trong bảng Việc | Lời khi giao | Lời khi xong |
| --- | --- | --- | --- | --- |
| nm-chao | Chào Ông Ba | Ra quán nước nghe Ông Ba kể chuyện, Ông có quà cho người mới. | (dùng bước 7 màn mở đầu) | - |
| nm-cau | Câu 3 con | Ra bến đá trước cây gạo câu 3 con. Phao chìm hẳn mới giật. | - | Giỏi lắm! Toàn cá hiền. Bữa nào trời đổi thì canh mấy con lạ nghe. Đem cá lại quán, Ông mua cho. |
| nm-ban | Bán cá cho Ông Ba | Đem cá trong giỏ lại quán nước bán cho Ông Ba. | Cá đẹp đó con! Bấm <b>Xem hàng</b> rồi bán cho Ông, Ông trả đàng hoàng. | Có tiền rồi đó. Con lạ dưới khe lên thì đem Ông, Ông trả giá cao. Sắm thêm mồi đi con, hết mồi là chỉ câu được rác với cá Thường thôi. |
| nm-moi | Mua thêm mồi | Mua mồi ở quán Ông Ba (thẻ Mồi câu). | Mồi Ông bán ở thẻ <b>Mồi câu</b>. Mua 10 con giun là đủ xài một buổi. | Ông tặng thêm 10 con giun nữa nè. Con nào câu được rồi đều ghi trong <b>Sổ cá</b>, mở ra coi thử. |
| nm-so-ca | Xem sổ cá | Mở Sổ cá coi mình đã câu được những con nào. | - | Sổ ghi cả cá thường lẫn sinh vật khe nứt đó con. Mỗi ngày xóm có 3 việc nhỏ, bấm <b>Việc</b> để coi. |

## 3. Chuỗi phụ "Chuyện khe nứt" (mở sau khi xong người mới)

| Việc | Tên việc | Mô tả | Lời khi xong |
| --- | --- | --- | --- |
| kn-troi-doi | Câu lúc trời đổi | Câu 1 con cá lúc trời đổi (nước xoáy). Loa phường báo là ra mép nước liền. | Thấy chưa, trời đổi là nước khác liền. Cứ canh vậy là có ngày gặp con lạ. |
| kn-khe | Gặp sinh vật khe nứt | Câu 1 sinh vật khe nứt bất kỳ, con Quý như Bạch Tuộc Con, Rùa Đá Sơn Tinh cũng được. | Trời đất, con lạ dưới khe lên thiệt! Đem lại Ông coi, Ông trả giá cao lắm đó con. |
| kn-ky-vat (đang ẩn tới khi làm phần kỷ vật) | Dùng kỷ vật | Dùng kỷ vật lần đầu: nâng ngọc cho cần hay đổi đồ. | Kỷ vật mà xài đúng chỗ là cần nó khác liền. Câu tiếp đi con! |

## 4. Câu Ông Ba nói ngẫu nhiên khi bấm nói chuyện

1. Câu cá là phải kiên nhẫn con à. Phao nhấp nhấp thì đừng giật vội, chìm hẳn rồi hẵng giật.
2. Bến này hồi Ông còn nhỏ đã có rồi. Cá ở đây hiền, hợp người mới tập.
3. Câu được con nào lạ thì đem Ông coi, Ông trả giá đàng hoàng.
4. Nghe nói trên Phố Cầu Son có thi câu, khi nào con lên đó thử coi.

## 5. Lời trong quán Ông Ba (các thẻ cửa hàng)

| Thẻ | Lời |
| --- | --- |
| Bán cá | Câu được gì cứ đưa Ông, Ông trả <b>đúng giá chợ</b>. Rác Ông cũng mua, khỏi vứt bậy xuống sông. |
| Mồi câu | Giun Ông đào sau vườn đó, mập lắm. Câu cá đồng ở bến này thì giun là đủ. |
| Cần câu | Cần tre là đủ tập rồi. Đi xa câu cá to thì sắm Cần Máy. |
| Đồ mặc | Ông có nhận bán giùm ít đồ mặc, con lựa đi. |

## 6. Lời dịp lễ

| Dịp | Lời |
| --- | --- |
| Tết | Chúc con năm mới câu đâu dính đó! Ông có việc lấy lộc đầu năm, mở bảng Việc nha. |
| Đoan Ngọ | Ăn bánh tro chưa con? Mùng 5 tháng 5, câu ít cá sạch rồi ghé Ông nhận quà. |
| Trung Thu | Trăng rằm tròn quá con! Câu xong ghé Ông nhận quà Trung Thu, nhớ giữ bờ sông sạch. |
| Tết dương lịch | Năm mới khai cần cho may nha con, Ông có quà cho chuyến câu đầu năm. |
