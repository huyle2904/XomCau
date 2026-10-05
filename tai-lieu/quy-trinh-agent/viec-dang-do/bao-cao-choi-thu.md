# CT: chơi điện thoại và góp ý thẳng

## Kết luận 10 dòng

1. Tôi muốn chơi tiếp vì cảnh làng Việt, nhân vật và cá có cá tính, không phải vì một vòng tiến trình đã thật sự cuốn.
2. Ba mươi giây đầu có thiện cảm với hình, nhưng mở bằng bảng đăng nhập là một cái thắng nhẹ trước khi được chơi.
3. Năm phút đầu câu được cá thì vui, còn thao tác giữ, nhả, phao rỉa và phao chìm cần hướng dẫn cảm ứng rõ hơn.
4. Vấn đề nặng nhất đã thấy là Tủ đồ trên màn ngang: hình xem trước quá lớn, vùng chọn đồ chỉ còn một dải bé tí.
5. Shop và Bản đồ cũng giấu nút hành động dưới phần cuộn, tạo cảm giác bấm tên đồ không có phản hồi.
6. Nhà, xe và thú cưng đã mua và dùng được bằng chạm, nhưng đường về nhà và cách mở TV chưa dễ tự hiểu.
7. Lời thoại nhắc Space và phím X trên điện thoại làm bản cảm ứng có vẻ chưa được chăm riêng.
8. Giá đồ mặc dễ với tới, nhưng cần 5.000 xu và nhà 15.000 xu cần mục tiêu trung gian rõ để không biến thành câu mãi một chỗ.
9. DPR 3 đã xác nhận qua CDP; Android 740x360 và màn dọc 390x844 đã chụp thật, màn yêu cầu xoay hoạt động.
10. Chưa đủ bằng chứng để kết luận hiệu năng trên điện thoại thật, chat gửi thành công hay phát video TV; các giới hạn ghi riêng bên dưới.

## Phạm vi và cách chơi

Tôi đóng vai người mới, chơi khách `ct-48271` trên https://xom-cau.vercel.app/ trước khi dùng tiền thử.
Chỉ đọc README và lướt hai tài liệu thiết kế được giao, không đọc code để biết trước cách chơi.
Phiên sau là khách `ct-shop` trên http://127.0.0.1:8765/?xu=999999 theo chỉ dẫn của main.
Không dùng `?mang=0`, không tăng cấp, không sửa kho đồ, không ép Nước xoáy.
Có đọc bản lưu của phiên thật lúc chuyển origin để kiểm tra tiến trình, nhưng không chép bản lưu sang localhost và không sửa trạng thái bằng script.
Mọi đi lại, quăng, giật, cuộn, mua và đặt đồ đều dùng sự kiện chạm CDP; nhập tên bằng công cụ nhập văn bản, không dùng phím để chơi.
Hai phiên đi qua nhiều lượt chơi, nhiều lần chờ cá và nhiều đoạn đi bộ/đi xe, vượt mục tiêu trải nghiệm tương đương 30-40 phút.
Không có bộ đếm thời gian chủ động chính xác; không lấy khoảng thời gian dài giữa các lần khôi phục công cụ làm thời gian chơi liên tục.
Runtime đã bị khôi phục và trình duyệt có một lần treo, nên không tuyên bố đây là một phiên liền mạch.
Không sửa code, không commit, không deploy.

### Đã thực sự làm

| Phần | Kết quả quan sát |
| --- | --- |
| Màn chào, chơi khách, tạo nhân vật | Vào được trên bản thật, tên `ct-48271`, nhân vật nam |
| Ông Ba và hướng dẫn | Đọc mở đầu, nhận cần/mồi, hoàn thành 5 bước người mới |
| Đi lại | Chạm mặt đất và kéo joystick, gặp vật cản, đi tới cổng đông |
| Câu cá | Quăng, chờ phao rỉa, giật, giữ/nhả cuộn, bắt Cá Mè Vinh 21 cm và hai Cá Lòng Tong 3/6 cm |
| Bán cá | Bán hết 3 con cho Ông Ba, nhận 160 xu, thấy hộp xác nhận |
| Mồi | Mua giun ở phiên thật; mua 50 mồi ở phiên tiền thử |
| Sổ cá và việc | Xem sổ 2/53, thưởng người mới, việc hôm nay và chuỗi khe nứt |
| Đổi map | Đi qua cổng/xe buýt tới Phố Cầu Son, sau đó dùng đi nhanh về Bến Cây Gạo |
| Trang phục | Mua Áo dài đỏ 1.200 xu, cuộn Tủ đồ và mặc thành công |
| Cần | Mua Cần Máy 5.000 xu, chọn rồi bấm Dùng cần này |
| Thú cưng | Mua Chó Vàng 10.000 xu, mua 10 phần hạt 300 xu, cho ăn, thấy chó đi theo |
| Xe | Mua Xe Cúp 50 5.000 xu, bấm Lên xe, kéo joystick đi xe |
| Nhà | Mua Nhà lá 15.000 xu, tìm cổng bắc Bến Cây Gạo và vào nhà |
| Nội thất | Mua Tivi nhỏ 1.500 xu, đặt trong nhà thành công, kho từ 1 xuống 0 món |
| TV | Chạm TV nhiều lần cả khi tên che và khi đã đi ra xa, chưa mở được giao diện phát |
| Chat | Thử nút chat trong nhà, chưa thấy hộp gửi và chưa gửi được tin; không kết luận chat ngoài map hỏng |
| Cài đặt | Xem âm thanh, tên/chat, lời mời, trạng thái khách |
| Thi câu | Thấy bảng Thi câu Hồ Son chạy đếm giờ và xếp hạng, không tham gia câu thi |
| Nước xoáy | Không gặp trực tiếp, chỉ thấy nhiệm vụ/lời nhắc; không đánh giá hình hay cơ chế như đã chơi |
| Đồi Thông | Xem thẻ bản đồ, chưa đi tới; không đánh giá art hay cá của map này |

Ảnh cùng thư mục với báo cáo, các link dưới đây là tương đối.
Những ảnh đầu khi công cụ làm rơi DPR không dùng làm bằng chứng độ sắc của điện thoại.
Từ `03-dpr3.png` trở đi dùng chụp CDP trực tiếp, ảnh iPhone là 2532x1170, Android là 2220x1080, màn dọc là 1170x2532.

## 1. Ấn tượng đầu

### Ba mươi giây

Hình nền có sức hút thực sự: bến nước, cây gạo, mái rơm, màu nóng, tên game dễ nhớ.
Nó có bản sắc hơn nhiều game idle câu cá đổi skin mà không có thế giới.
Nhưng trang đầu bắt tôi nhìn hai ô đăng nhập lớn trước khi chơi, trong khi nút Chơi ngay mới là hành động tôi muốn.
Đây không phải chặn cứng: Chơi ngay có sẵn và dùng được.
Cảm giác đầu là game đã có người chăm phần hình, nhưng vẫn giống một bản web thử nghiệm hơn một trò bạn gửi để vào chơi ngay.
Cảnh báo tiến trình có thể đặt lại là trung thực, đồng thời làm giảm động lực bỏ nhiều giờ sưu tầm.

### Năm phút

Ông Ba nói gần gũi, cây gạo và quán nước tạo cảm giác một nơi có người sống.
Tôi thích việc cá thường cũng có hình và câu mô tả riêng, không chỉ một con số bán lấy tiền.
Một lần giật đúng rồi kéo lên con mới là phần khiến tôi muốn quăng tiếp.
Nhưng tôi phải chia mắt giữa nút dưới phải, thước dây/cá ở trên nhân vật và hướng dẫn dài dưới trái.
Trước khi học nhịp giữ/nhả, tôi có thể mất cá mà chưa hiểu chính xác mình sai ở đâu.
Tôi sẽ ở lại thêm một buổi vì tò mò cá và quần áo, chưa thấy lý do chắc chắn để quay lại mỗi ngày nếu chơi một mình.

![Mở đầu có không khí làng Việt](03-dpr3.png)
![Minigame câu cá trên màn ngang](09-minigame.png)

## 2. Điểm hay

### Cảnh và nhân vật có bản sắc

Cây gạo đỏ, giếng, chuồng gà, quán nước, ruộng và phố ngói tạo được ký ức địa điểm.
Phố Cầu Son có dãy cửa hàng đọc được chức năng bằng cảnh, không chỉ là các nút shop treo trong menu.
Xe Cúp và chó đi cạnh nhân vật hòa với cảnh hơn một vật phẩm chỉ tồn tại trong kho.

![Phố sau chuyến xe buýt](30-cong.png)
![Áo dài, xe Cúp và chó trong cảnh](58-cuoi-xe.png)

### Cá mới có khoảnh khắc đáng giữ

Thẻ cá có tên, độ hiếm, cỡ, nơi câu và câu mô tả.
Mốc lần đầu và kỷ lục mới tạo phản hồi tốt hơn chỉ cộng xu.
Cá Mè Vinh đầu tiên cho cảm giác đã nhặt được một thứ có hình hài, không phải quay một vòng random vô danh.

![Cá mới và thẻ kết quả](10-ket-qua.png)
![Sổ cá và mốc bộ sưu tập](20-so-ca-that.png)

### Vòng đầu đủ hoàn chỉnh

Ông Ba tặng cần, chỉ câu ba con, thu mua, chỉ mua mồi và dẫn mở sổ.
Tôi đã thực hiện được cả vòng này mà không cần đọc code.
Bán hết có xác nhận và giá tổng trước khi bán, tránh bán nhầm nhanh.

![Giỏ ba con có tổng giá rõ](16-ban-ca.png)
![Giá mồi và số lượng đang có](17-mua-moi.png)

### Đồ mua có công dụng nhìn thấy

Chó có việc đào giun và cần ăn, không chỉ đứng trong ảnh đại diện.
Cần Máy có thông số và nết ẩn, người chơi có thứ để so trước khi dùng.
Xe cho tốc độ và hình mới, nhà cho một chỗ đặt đồ thật.

![Giá và tác dụng thú cưng](40-pet-price.png)
![Cần Máy và nút dùng](54-can-may.png)
![Đặt TV thành công](78-tivi-trong-nha.png)

### Màn dọc được chặn rõ

Màn yêu cầu xoay phủ kín, chữ lớn, không cho tôi chơi trong một bố cục bị ép nát.
Đây là quyết định đúng cho game cảnh ngang này.

![Màn dọc 390x844 DPR 3](88-man-doc.png)

## 3. Điểm dở, mức độ và cách thấy lại

### D1. Nặng: Tủ đồ gần như không dành cho màn ngang thấp

Trên iPhone 844x390, bảng bên phải dành phần lớn chiều cao cho hình xem trước và tám nút hướng.
Dải danh mục đồ chỉ còn vài chục px CSS, chỉ thấy một phần ảnh, tên và nút chọn thường nằm ngoài phần nhìn thấy.
Tôi mua Áo dài đỏ rồi bấm tên từ vị trí ngoài vùng cuộn mà không thay được, phải vuốt lên/xuống nhiều lần mới chọn đúng món.
Đã mặc được, nhưng đó là thao tác khó chịu nhất của phiên.
Tái hiện: mua Áo dài đỏ ở cô Mai, Mở tủ đồ, xem mục Áo trên 844x390, thử tìm và chọn áo hàng hai bằng chạm.

![Dải chọn đồ bị ép xuống đáy](48-mac-ao.png)
![Sau khi cuộn vẫn chỉ thấy đầu ảnh](49-tu-do-scroll.png)
![Cuối cùng mặc được Áo dài đỏ](50-mac-thanh-cong.png)

### D2. Vừa: nút mua và đi nhanh dưới nếp gấp

Shop cô Mai hiển thị ảnh rất lớn; tên đồ hiện nhưng giá/nút mua hàng đầu bị đáy bảng che.
Bản đồ cũng cho tôi thấy ảnh và mô tả map trước, còn nút Đi nhanh tới phải cuộn mới tới.
Người chơi mới dễ hiểu nhầm bấm thẻ không ăn hoặc map chưa đi được.
Tái hiện: mở Shop cô Mai hay Bản đồ xóm trên 844x390, không cuộn và thử mua/đi nhanh.
Không gọi đây là lỗi cắt vĩnh viễn: cuộn bên trong xong dùng được.

![Nút giá ở dưới phần nhìn thấy](45-mua-ao.png)
![Bản đồ giấu hành động đi nhanh](68-ve-ben.png)

### D3. Vừa: hướng dẫn cảm ứng vẫn nói bàn phím

Hướng dẫn câu trên bản thật nhắc Space ở dòng đầu, nói chuyện cũng từng hiện Space.
Chị Hai nói lên/xuống xe bấm phím X dù tôi đang dùng điện thoại.
Có nút Lên xe và nút xe thật, nhưng lời chỉ dẫn dẫn tôi sang một điều khiển không có trên thiết bị.
Tái hiện: câu lần đầu trên iPhone, hoặc nói chuyện với Chị Hai rồi mở showroom.

![Space vẫn nằm trong hướng dẫn cuộn](09-minigame.png)
![Showroom ghi phím X, bên dưới mới có nút cảm ứng](57-xe-mua.png)

### D4. Vừa: nhịp kéo cần nhiều thông tin, một ngón tay

Tôi phải nhìn phao, đọc lời báo, theo thước dây/cá và giữ nút cùng lúc.
Có lúc lời báo là Cá giãy! Nhả tay!, lúc khác Cá giãy! Giữ chắc!, trong khi mẹo tổng quát lại bảo nhả khi cá giãy.
Có thể đó là hai nết cá khác nhau, nhưng giao diện chưa giúp người mới hiểu sự khác biệt.
Không nên bắt người mới đọc một câu dài trong cửa sổ giật ngắn.
Tái hiện: dùng Cần Tre, bắt cá ở bến, theo dõi các lời báo trong giai đoạn Cuộn.

![Ba vùng đọc nằm cách xa nhau](09-minigame.png)

### D5. Vừa: đi lại dễ mắc cảnh mà thiếu gợi ý gỡ

Joystick hoạt động, nhưng bụi hoa, chuồng gà, nhà, mương và giếng làm tôi đứng giữ hướng nhiều lần mà không đi tiếp.
Đường tới phố có cổng thật và dùng được, nhưng tôi từng đi sát tre nhiều lần trước khi đứng đúng làn đường.
Nhà mua ở phố lại phải về Bến Cây Gạo và tìm cổng bắc, không có nút chỉ đường ngay sau mua.
Tái hiện: từ quán Ông Ba đi đông ở ngang bụi hoa, hoặc đi bắc sát chuồng gà/giếng; sau mua nhà thử tự tìm Xóm Nhà chỉ bằng lời mô tả.
Cần gợi đường và phản hồi vật cản, không cần bỏ va chạm.

![Giữ hướng nhưng dính bụi hoa](34-di-pho.png)
![Mắc trước nhà trên đường tìm cổng](72-nha-gate.png)
![Lời mua nhà chỉ bảo về cổng ở map khác](63-nha-shop.png)

### D6. Vừa: nhà nhỏ trong một mảng nâu lớn

Nhà lá nằm ở giữa, ngoài phòng là rất nhiều nền nâu trống.
Tôi hiểu đó không phải letterbox đen, nhưng cảm giác vẫn như đang nhìn một ô phòng trong khoảng trống lớn.
Đặt TV thì bố cục đổi giữa bảng kho, chế độ đặt và phòng bình thường; lần đầu tôi chạm vị trí cũ rồi nhận Ra ngoài nhà rồi.
Phản hồi vị trí hợp lệ tốt, nhưng thiếu lời ngắn rằng bảng đóng và phòng đã chuyển chỗ khi bắt đầu đặt.
Tái hiện: vào Nhà lá, Trang trí, chọn TV rồi chạm vị trí sàn ở ảnh trước.

![Nhà trống và vùng nâu lớn](74-nha-trong.png)
![Phòng đổi chỗ khi đặt, vị trí cũ hóa ngoài nhà](77-tivi-dat.png)

### D7. Vừa: TV đặt được nhưng khó tìm cách dùng

Tivi nhỏ đã vào kho, đặt thành công, trừ khỏi kho và xuất hiện trên sàn.
Tên nhân vật và danh hiệu từng che gần hết TV.
Sau khi đi ra xa, tôi chạm nhiều lần vào TV nhưng chưa thấy giao diện phát.
Đây là thất bại khám phá chức năng trong phiên, chưa đủ để khẳng định bộ phát video hỏng.
Tái hiện theo phiên: Nhà lá, đặt Tivi nhỏ gần giữa phòng, thoát Trang trí, thử chạm TV khi đang đứng gần.
Nên có nút tương tác hoặc nhãn bật TV khi tới gần, và tránh tên che vật nhỏ.

![TV bị tên/danh hiệu che](79-tivi-on.png)
![TV đã lộ, chưa thấy chỉ dẫn dùng](82-tivi-het-che.png)

### D8. Vừa: tiến trình kinh tế thiếu nấc ngắn nhìn rõ

Ba cá tôi câu đầu bán được 160 xu, trong đó Cá Mè Vinh là 125 xu, hai Lòng Tong là 15 và 20 xu.
Cần Máy 5.000 xu, chó 10.000 xu, nhà 15.000 xu và xe Cúp 5.000 xu.
Đồ mặc 120-1.200 xu là mục tiêu đầu hợp hơn nhà.
Lấy mẫu ba con này rồi trừ khoảng 5 xu mồi mỗi con, Cần Máy tương đương khoảng 104 con và Nhà lá khoảng 313 con; đây chỉ là minh họa khoảng cách, không phải số liệu cân bằng toàn game.
Một con Khá làm thay đổi lợi nhuận rất mạnh, nên vài mẻ xấu có thể khiến cảm giác tiến rất chậm.
Cần một phần thưởng trung gian chắc chắn, không chỉ trông vào cá hiếm và mốc mua lớn.
Tái hiện: so tổng bán giỏ đầu với giá cần/nhà, chơi không thêm xu.

![Giỏ đầu tổng 160 xu](16-ban-ca.png)
![Giá cần đầu tiên 5.000 xu](51-can-cau.png)
![Nhà lá 15.000 xu](63-nha-shop.png)

### D9. Nhẹ: mục tiêu ngày không ghi nhận vòng mở đầu đã làm

Khi mở việc sau hướng dẫn, Câu cá Khá vẫn 0/1 dù tôi đã câu Cá Mè Vinh, và Bán cá lấy 200 xu vẫn 0/200 dù đã bán 160 xu.
Có thể việc chỉ bắt đầu sau hướng dẫn; nếu vậy cần nói rõ thay vì khiến người mới thấy công sức đầu không được tính.
Không kết luận mất tiến trình, vì sổ vẫn giữ cá và xu đã nhận.
Tái hiện: làm hết 5 bước người mới rồi mở bảng Việc trong xóm.

![Việc ngày bắt đầu ở 0 sau vòng đầu](21-viec-ngay.png)

### D10. Nhẹ: quá nhiều lời NPC, loa và tên giữa lúc học

Lời loa, chuyện NPC chế, tên, danh hiệu và gợi ý cùng chạy trong phần học câu.
Có những câu như sao hay ra dẻ và đạo lý làm thế giới có tiếng người, nhưng lặp khi đang cố đọc thước kéo thì hơi phiền.
Bảng Thi câu còn chiếm một mảng phía trái trong lúc tôi mua đồ, dù không tham gia.
HUD cố định không quá khủng: ước lượng các hình chữ nhật nút chính khoảng 13% màn 844x390, chưa tính lời hướng dẫn, tên, bóng nói và bảng sự kiện.
Chính các lớp bổ sung làm cảnh dễ bị che hơn, không phải cần thu mọi nút tới mức khó bấm.
Tái hiện: học câu khi NPC động/loa lên tiếng, hoặc mua đồ lúc Thi câu Hồ Son đang chạy.

![Loa, tên và thước kéo cùng hoạt động](09-minigame.png)
![Bảng thi hiện trong lúc thay đồ](49-tu-do-scroll.png)

### D11. Nhẹ, chưa chốt lỗi: bảng thi làm thông tin kết thúc khó tin

Tôi thấy Anh Bống 1,98 kg ở bảng gần hết giờ, rồi bảng kết thúc nói chưa ai câu được cá chép.
Có thể dòng trước thuộc người câu giả hoặc hai lượt đọc bị lệch trạng thái; tôi không suy ra mất thưởng của người thật.
Từ góc nhìn người chơi, cùng một bảng đổi như vậy vẫn gây khó hiểu.
Tái hiện lại cần theo một vòng thi đầy đủ, phân biệt người giả/người thật; phiên này chỉ có bằng chứng ảnh hai trạng thái.

![Có hạng Anh Bống ở 0:02](49-tu-do-scroll.png)
![Kết quả nói chưa ai câu được](50-mac-thanh-cong.png)

## 4. Mười việc ưu tiên

Xếp theo tác động với người mới trên điện thoại trước, rồi độ gọn của thay đổi, không theo sở thích thêm nội dung.
Công sức dưới đây là ước lượng thiết kế, chưa đọc code để định lượng triển khai.

| Ưu tiên | Việc | Tác động | Công sức tương đối | Đạt khi |
| --- | --- | --- | --- | --- |
| 1 | Làm Tủ đồ thật sự responsive: xem trước nhỏ, danh sách đồ có chiều cao hữu ích | Rất cao | Vừa | 844x390 và 740x360 chọn được hàng hai, nhìn tên/giá mà không săn một dải bé |
| 2 | Đưa nút mua/đi nhanh vào vùng nhìn thấy, giảm ảnh thẻ trên màn thấp | Cao | Nhỏ-vừa | Mở shop/map là thấy ngay hành động chính của thẻ đầu |
| 3 | Đổi toàn bộ lời chỉ dẫn sang điều khiển cảm ứng khi có touch | Cao | Nhỏ | Không thấy Space/phím X trong lời dành cho điện thoại |
| 4 | Dạy kéo cần bằng một cá tập và tín hiệu giữ/nhả lớn sát nút | Cao | Vừa | Người mới thắng cá tập mà không đọc ba vùng cùng lúc |
| 5 | Sau mua nhà có nút Dẫn tới nhà, cổng có tên rõ và gợi đường | Cao | Vừa | Từ shop tới nhà mà không đoán đường/cổng ở map khác |
| 6 | Thêm phản hồi khi joystick bị vật cản và làm rìa đường đọc rõ | Cao | Vừa | Giữ hướng sai nhận biết ngay mắc gì, có đường thoát gần |
| 7 | Thêm tương tác rõ cho TV, đồ nhỏ và bố trí tên không che mục tiêu | Vừa-cao | Nhỏ-vừa | Đặt TV xong biết cách bật, không cần thử pixel chính xác |
| 8 | Thêm mục tiêu kinh tế đầu 5-10 phút và xem trước phần thưởng kế tiếp | Cao | Vừa | Người chơi biết mình đang tiến tới món nào sau vài lượt câu |
| 9 | Cho việc ngày tính vòng tân thủ hoặc ghi rõ bắt đầu tính từ lúc mở | Vừa | Nhỏ | Cá/bán cá vừa làm không có cảm giác bị bỏ qua |
| 10 | Giảm lớp thông tin không cần lúc hướng dẫn và khi mở shop, thu bảng thi nếu không tham gia | Vừa | Nhỏ-vừa | Mắt tập trung vào thao tác đang học, vẫn mở được lịch sử loa/sự kiện |

Không ưu tiên thêm map, thêm đồ hiếm hay thêm cửa hàng trước khi giải quyết các điểm 1-7.
Game đã có nhiều thứ mua hơn mức người mới dễ tìm và dùng.
Thêm số lượng lúc này dễ tăng menu mà không tăng lý do quay lại.

## 5. So sánh để làm rõ

Avatar TeaMobi là mốc hữu ích cho cảm giác xóm, người và quầy hàng, không phải lý do giữ thao tác bàn phím trên điện thoại.
Khe Nứt Thủy Cung đã có chất Việt và hình khá gần điều khiến người ta nhớ Avatar, nhưng trải nghiệm xã hội của phiên này chưa đủ để thành nơi tôi vào gặp bạn.
Play Together mạnh ở việc bạn biết ngay mình có thể khoe/chơi cùng người nào; ở đây thẻ cá có nền tốt cho khoe, nhưng tôi chưa đi hết một tương tác xã hội thật.
Stardew tạo đích ngày mai bằng nhiều nấc ngắn, không chỉ tiền mua món lớn; game này nên học cách đặt mục tiêu tiếp theo nhìn được, không cần bê lịch ngày hay farm sang.
Nhịp giữ/nhả câu có thể tạo kỹ năng riêng, nhưng nếu thắng chủ yếu vì đã quen đọc chữ thì chưa thành một minigame cảm ứng sướng tay.
Đây là so sánh cảm giác thiết kế, không phải benchmark tính năng hay hiệu năng giữa các game.

## 6. Đo kỹ thuật và giới hạn

### Giả lập

iPhone: 844x390, DPR 3, mobile/touch bật, user-agent iPhone.
Android nhỏ: 740x360, DPR 3, mobile/touch bật, user-agent Pixel/Android.
Màn dọc: 390x844, DPR 3, có lớp yêu cầu xoay.
Công cụ browser từng tự trả viewport/DPR về mặc định sau thao tác, nên đã chuyển sang CDP Emulation.setDeviceMetricsOverride và Page.captureScreenshot trực tiếp.
DPR được đọc lại trong trang, không suy ra từ cấu hình đã gửi.
Các ảnh 03 trở đi và 86-88 xác nhận kích thước vật lý tương ứng DPR 3.

### Tải lần đầu

Một lần vào bằng profile riêng trên bản thật đo được 10.539 ms, gồm goto chờ networkidle2 và chụp ảnh ngay sau đó.
Con số này không phải thời gian CDN tải thuần hay phép đo cold-cache chuẩn nhiều lần.
Lần mở trước trên browser dùng chung là 4.538 ms, nhưng đã có tiến trình Live của phiên khác, nên không dùng nó như tải lần đầu người mới.
Đường truyền desktop, không giới hạn 4G và không giả CPU điện thoại.

### Nhịp khung hình

Hai mẫu requestAnimationFrame 3 giây trong vòng câu/bắt cá: khoảng 32,66 và 33,52 nhịp/giây, p95 khoảng 33,4 ms.
Một mẫu 5 giây lúc kéo joystick trong nhà: khoảng 47 nhịp/giây, p95 khoảng 33,4 ms.
Đây là cadence rAF của Chromium headless trên Windows với --disable-gpu, không phải bộ đếm FPS render của game và không đại diện iPhone/Android thật.
Không gán lỗi tối ưu game từ các số này.
Cần đo thêm điện thoại vật lý, trong map ngoài trời đông người, có nhiệt và pin, trước khi chốt lag.

### JS, mạng và ảnh

Sau lần phục hồi cuối, browser.errors không ghi nhận exception JS không được bắt.
Console còn ghi lỗi mạng CHANNEL_ERROR socket closed 1006, Failed to fetch khi lưu mây, và Unauthorized cho kênh nhà `nha:thu:...`.
Có bảy dòng tải lỗi icon ở localhost: ban-do-40, viec-40, thong-tin-40, tui-40, bc-cuoi-40, noi-nhanh-40, moi-tep-40.
Server localhost đã được main khởi động lại giữa phiên, và runtime/trình duyệt cũng có gián đoạn, nên không kết luận bảy icon bị thiếu cố định trong bản phát hành.
Kiểm tra DOM ảnh sau cùng chỉ thấy một IMG src rỗng với naturalWidth 0; không dùng nó để tuyên bố ảnh game hỏng.
Ảnh Pixi/canvas không được kiểm hết bằng document.images.
Log lưu tại [console.json](console.json).
Không có log liên tục hoàn chỉnh của browser production ban đầu sau các lần công cụ bị khôi phục.
Nên kiểm riêng quyền kênh nhà và khả năng chat khách, vì phiên này có log Unauthorized nhưng chưa có đủ thử gửi/nhận để nói mất tính năng với mọi người.

### Chỗ chưa được chứng minh

Chưa phát được video TV, chưa gửi chat thành công, chưa tới Đồi Thông, chưa gặp Nước xoáy tự nhiên.
Không thử mua nâng nhà cấp 2/3 hoặc tất cả món nội thất; đã chứng minh vòng mua nhà, mua đồ, đặt đồ bằng TV nhỏ.
Không thử đăng ký tài khoản, không đánh giá quyền riêng tư và độ bền lưu tiến trình xuyên thiết bị.
Không nghe/đánh giá nhạc bằng tai trên điện thoại thật.
Không đánh giá tai thỏ Safari thật hay bàn phím ảo iOS thật chỉ từ Chromium user-agent.
Các giới hạn này không làm mất các lỗi bố cục và khó khám phá đã chụp, nhưng ngăn kết luận rộng về tính hoàn chỉnh của game.

## Kết lại

Phần hình và thế giới đáng giữ, không cần đổi thành một dashboard hiện đại.
Phần cần sửa ngay là để người chơi điện thoại thấy được thứ họ có thể bấm, hiểu được thao tác và biết mục tiêu kế tiếp.
Tôi sẽ rủ một bạn vào xem cảnh và khoe con cá đầu, nhưng chưa tự tin rủ cả nhóm vào chơi dài trước khi Tủ đồ, đường tới nhà và tương tác đồ nhỏ bớt khó chịu.
