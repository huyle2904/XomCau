// Dữ liệu duyệt sinh vật mới cho trang 23-sinh-vat-xem.html.
// Tên và cỡ cm lấy từ rig.json (khai báo ở CA trong src/nhan_vat_manh.py); sheet, ô, cỡ x1 ở SINH_VAT_MOI trong
// src/xu_ly_sprite.py. Ở đây chỉ có phần chưa nằm trong code: độ hiếm, map, giá xu đề xuất, hành vi, câu meme.
// Đợt 3 chưa có trong rig.json cho tới khi chạy lại python src/nhan_vat_manh.py, nên ghi tạm `ten`, `cm` (đúng như CA)
// để trang dùng khi rig.json thiếu.
// Khi duyệt xong, main chép các dòng này sang LOAI trong gui-xem-truoc-man.js.

export const HIEM = {
  rac: ['Rác', '#9a8f7c'],
  thuong: ['Thường', '#b8b2a6'],
  kha: ['Khá', '#7cc36a'],
  hiem: ['Hiếm', '#4aa8e0'],
  quy: ['Quý', '#b27ae8'],
  'huyen-thoai': ['Huyền Thoại', '#f59e2e'],
  'than-thoai': ['Thần Thoại', '#ff4d6d'],
};

export const MAP = { 'ben-ong-ba': 'Bến Ông Ba', 'ao-lang': 'Ao Làng', 'bo-song': 'Bờ Sông' };

export const DOT = {
  0: 'Con cũ (để so)',
  1: 'Đợt 1: 10 con cho 3 map đầu',
  2: 'Đợt 2: 20 con ý tưởng mới',
  3: 'Đợt 3: 10 loài có thật',
};

// dot 0 = con cũ có sẵn, chỉ để xếp cạnh mà so phong cách
export const SINH_VAT = [
  { id: 'ca-ro-dong', dot: 0, hiem: 'thuong', map: 'ao-lang' },
  { id: 'ca-chep', dot: 0, hiem: 'kha', map: 'ao-lang' },
  { id: 'ca-tre-trau', dot: 0, hiem: 'hiem', map: 'ao-lang' },
  { id: 'ca-loc', dot: 0, hiem: 'kha', map: 'bo-song' },
  { id: 'ca-ro-phi-cong', dot: 0, hiem: 'hiem', map: 'ao-lang' },
  { id: 'dep-to-ong', dot: 0, hiem: 'rac', map: 'ao-lang' },

  { id: 'ca-long-tong', dot: 1, hiem: 'thuong', map: 'ben-ong-ba', gia: 10, hanhVi: 'Rỉa mồi lăng tăng, phao giật liên tục.', meme: 'Nhỏ xíu mà đông như kiến, câu hoài không hết.' },
  { id: 'ca-lia-thia', dot: 1, hiem: 'hiem', map: 'ben-ong-ba', gia: 300, hanhVi: 'Cắn câu xong còn quẫy đòi đánh tiếp.', meme: 'Thấy gương là lao vào đánh, kể cả gương chiếu hậu.' },
  { id: 'ca-sac-ran', dot: 1, hiem: 'thuong', map: 'ao-lang', gia: 50, hanhVi: 'Ăn mồi chậm, phao nghiêng từ từ.', meme: 'Phơi khô nướng than, nhậu với bạn hiền.' },
  { id: 'non-la-thung', dot: 1, hiem: 'rac', map: 'ao-lang', gia: 8, hanhVi: 'Kéo lên nặng nước.', meme: 'Đội lên vẫn thấy trời, theo nghĩa đen.' },
  { id: 'ca-linh', dot: 1, hiem: 'thuong', map: 'bo-song', gia: 60, hanhVi: 'Đi theo đàn, cắn liên tục.', meme: 'Mùa nước nổi về, kéo theo cả nồi lẩu bông điên điển.' },
  { id: 'ca-tra', dot: 1, hiem: 'kha', map: 'bo-song', gia: 220, hanhVi: 'Kéo dai sức, lượn vòng dưới đáy.', meme: 'Ăn tạp, lớn nhanh, xuất khẩu đi khắp thế giới.' },
  { id: 'tom-cang-xanh', dot: 1, hiem: 'hiem', map: 'bo-song', gia: 480, hanhVi: 'Kẹp mồi chạy giật lùi.', meme: 'Tập tạ bằng chính hai cái càng của mình.' },
  { id: 'ca-ho', dot: 1, hiem: 'quy', map: 'bo-song', gia: 2500, hanhVi: 'Kéo cực mạnh, cần yếu là đứt dây.', meme: 'Ông hoàng sông Mê Kông, cần cùi đừng mơ.' },
  { id: 'banh-xe-dap', dot: 1, hiem: 'rac', map: 'bo-song', gia: 15, hanhVi: 'Kéo lên quay vòng vòng.', meme: 'Xe đạp của ông nội, giờ chỉ còn cái bánh.' },
  { id: 'luc-binh', dot: 1, hiem: 'rac', map: 'bo-song', gia: 3, hanhVi: 'Mắc lưỡi, kéo nhẹ tênh.', meme: 'Trôi từ thượng nguồn về, mang theo hai con ốc.' },

  { id: 'nong-noc', dot: 2, hiem: 'thuong', map: 'ben-ong-ba', gia: 8, hanhVi: 'Rỉa mồi lia lịa, kéo lên còn ngoe nguẩy đuôi.', meme: 'Chưa kịp thành ếch đã thành chiến tích.' },
  { id: 'ech-ca-si', dot: 2, hiem: 'kha', map: 'ben-ong-ba', gia: 120, hanhVi: 'Kêu ộp ộp làm phao rung theo nhịp.', meme: 'Đêm nào cũng hát karaoke, cả xóm thuộc lời.' },
  { id: 'oc-buou-vang', dot: 2, hiem: 'thuong', map: 'ben-ong-ba', gia: 15, hanhVi: 'Bám lưỡi nằm im, kéo lên nặng trịch.', meme: 'Phá lúa giỏi hơn phá đảo game.' },
  { id: 'ca-cuong', dot: 2, hiem: 'hiem', map: 'ben-ong-ba', gia: 350, hanhVi: 'Kéo lên còn chĩa càng dọa người câu.', meme: 'Chết đến đít vẫn còn cay.' },
  { id: 'bich-tra-da', dot: 2, hiem: 'rac', map: 'ben-ong-ba', gia: 6, hanhVi: 'Kéo nhẹ, lắc nghe đá kêu lóc cóc.', meme: 'Trà đá vỉa hè, giờ thành trà đá đáy ao.' },
  { id: 'ca-tram-co', dot: 2, hiem: 'thuong', map: 'ao-lang', gia: 60, hanhVi: 'Chỉ cắn mồi rau, kéo đều tay.', meme: 'Ăn chay trường, mê nhất rau muống luộc.' },
  { id: 'ca-vang-mat-loi', dot: 2, hiem: 'kha', map: 'ao-lang', gia: 140, hanhVi: 'Bơi lờ đờ, nhìn mồi rất lâu mới cắn.', meme: 'Trốn khỏi bể kính nhà giàu, ra ao làng sống tự do.' },
  { id: 'rua-tai-do', dot: 2, hiem: 'hiem', map: 'ao-lang', gia: 450, hanhVi: 'Kéo nặng, giữa chừng rụt đầu vào mai đứng im.', meme: 'Được phóng sinh xong, chiếm luôn cái ao.' },
  { id: 'ca-koi', dot: 2, hiem: 'quy', map: 'ao-lang', gia: 1500, hanhVi: 'Chê mồi rẻ, nhả mồi giun mấy lần mới chịu cắn.', meme: 'Một con bằng cả mảnh vườn, đeo dây chuyền ba cây vàng.' },
  { id: 'ca-chep-hoa-rong', dot: 2, hiem: 'huyen-thoai', map: 'ao-lang', gia: 8888, hanhVi: 'Kéo vọt lên như muốn bay, hay gặp dịp ông Táo về trời.', meme: 'Lỡ chuyến bay chầu trời, kẹt lại ao làng đợi năm sau.' },
  { id: 'heo-dat', dot: 2, hiem: 'rac', map: 'ao-lang', gia: 600, hanhVi: 'Kéo lên nghe leng keng tiền xu.', meme: 'Đập ra được ba đồng xu và một tờ vé số trật.' },
  { id: 'cap-long', dot: 2, hiem: 'rac', map: 'ao-lang', gia: 25, hanhVi: 'Kéo nặng, va đáy kêu loảng xoảng.', meme: 'Cơm trưa của ai đó, nay thành cơm nguội đáy ao.' },
  { id: 'ca-thoi-loi', dot: 2, hiem: 'thuong', map: 'bo-song', gia: 55, hanhVi: 'Nhảy tưng tưng trên bùn, phao giật lên xuống.', meme: 'Cá mà lên bờ chạy bộ mỗi sáng.' },
  { id: 'ba-khia', dot: 2, hiem: 'thuong', map: 'bo-song', gia: 45, hanhVi: 'Kẹp mồi bò ngang, kéo lệch một bên.', meme: 'Muối ba khía Cà Mau, ăn hết nồi cơm.' },
  { id: 'ca-noc', dot: 2, hiem: 'kha', map: 'bo-song', gia: 160, hanhVi: 'Kéo lên là phồng tròn như trái banh.', meme: 'Hơi tí là phồng má, đừng ăn kẻo hối hận.' },
  { id: 'ca-lang', dot: 2, hiem: 'kha', map: 'bo-song', gia: 200, hanhVi: 'Kéo dai sức, quẫy đuôi đỏ tung nước.', meme: 'Lẩu cá lăng, nhậu tới sáng.' },
  { id: 'ca-sau-hoa-ca', dot: 2, hiem: 'quy', map: 'bo-song', gia: 2200, hanhVi: 'Há miệng đớp mạnh, giằng co rất lâu.', meme: 'Kéo lên là khóc, toàn nước mắt cá sấu.' },
  { id: 'thuong-luong-con', dot: 2, hiem: 'than-thoai', map: 'bo-song', gia: 19999, hanhVi: 'Lôi dây vòng quanh cả bến, cần yếu bị kéo tuột tay.', meme: 'Ngày xưa đòi người qua sông, giờ chỉ dám đòi mồi.' },
  { id: 'non-bao-hiem', dot: 2, hiem: 'rac', map: 'bo-song', gia: 18, hanhVi: 'Kéo lên đầy bùn, nặng như cá to.', meme: 'Đội đúng luật, chỉ tiếc rơi xuống sông.' },
  { id: 'trai-dua', dot: 2, hiem: 'rac', map: 'bo-song', gia: 10, hanhVi: 'Nổi lềnh bềnh, kéo nhẹ tênh.', meme: 'Trôi từ Bến Tre lên, mang theo cả mùa hè.' },

  { id: 'ca-bay-mau', dot: 3, hiem: 'thuong', map: 'ben-ong-ba', ten: 'Cá Bảy Màu', cm: [2, 5], gia: 12, hanhVi: 'Rỉa mồi lăng xăng từng chút, phao chỉ rung khẽ.', meme: 'Nhỏ bằng ngón tay mà đuôi sặc sỡ như váy đi hội, lại còn ăn lăng quăng giúp xóm bớt muỗi.' },
  { id: 'ca-lim-kim', dot: 3, hiem: 'thuong', map: 'ben-ong-ba', ten: 'Cá Lìm Kìm', cm: [5, 12], gia: 25, hanhVi: 'Bơi sát mặt nước, đớp mồi nổi rồi vọt đi.', meme: 'Hàm dưới dài như cây kim may, chuyên rình côn trùng rơi xuống mặt nước.' },
  { id: 'ca-me-vinh', dot: 3, hiem: 'kha', map: 'ben-ong-ba', ten: 'Cá Mè Vinh', cm: [15, 35], gia: 140, hanhVi: 'Mê mồi rau, cám; cắn xong lao ngang khá khỏe.', meme: 'Vảy bạc vây cam, ăn rau là chính, kho tộ là đưa cơm.' },
  { id: 'ca-dieu-hong', dot: 3, hiem: 'kha', map: 'ao-lang', ten: 'Cá Diêu Hồng', cm: [20, 40], gia: 160, hanhVi: 'Đớp mồi dứt khoát, kéo khỏe, hay vùng lên mặt nước.', meme: 'Rô phi đỏ lai tạo, hấp xì dầu là món quen của nhà hàng.' },
  { id: 'ca-huong', dot: 3, hiem: 'kha', map: 'ao-lang', ten: 'Cá Hường', cm: [10, 25], gia: 130, hanhVi: 'Chúi mõm rỉa rêu, phao nhấp nhẹ liên tục.', meme: 'Môi dày chu ra như đòi hôn, thật ra là đang cạo rêu bám đá.' },
  { id: 'ba-ba', dot: 3, hiem: 'hiem', map: 'ao-lang', ten: 'Ba Ba', cm: [20, 50], gia: 420, hanhVi: 'Ngậm mồi rồi ghì xuống bùn, kéo nặng và lì.', meme: 'Mai mềm như da, mũi dài như ống thở, đã cắn là khó nhả.' },
  { id: 'ca-that-lat', dot: 3, hiem: 'kha', map: 'bo-song', ten: 'Cá Thát Lát Cườm', cm: [20, 40], gia: 200, hanhVi: 'Ăn mồi về đêm, kéo uốn lượn như dải lụa nhờ vây hậu môn dài.', meme: 'Chả cá thát lát quết dẻo, đặc sản Hậu Giang.' },
  { id: 'ca-chach-lau', dot: 3, hiem: 'hiem', map: 'bo-song', ten: 'Cá Chạch Lấu', cm: [30, 70], gia: 380, hanhVi: 'Rúc hang đá ven sông, cắn mồi rồi chui ngược vào hang.', meme: 'Dài như lươn mà đầy gai lưng, cầm không khéo là bị chích tay.' },
  { id: 'ca-bong-tuong', dot: 3, hiem: 'hiem', map: 'bo-song', ten: 'Cá Bống Tượng', cm: [20, 50], gia: 450, hanhVi: 'Nằm im phục mồi dưới đáy, đớp cái phập rồi lại đứng yên như đá.', meme: 'Lười bơi nhất sông mà là loài bống to nhất, hấp gừng là món đãi khách.' },
  { id: 'ca-leo', dot: 3, hiem: 'quy', map: 'bo-song', ten: 'Cá Leo', cm: [50, 150], gia: 1800, hanhVi: 'Săn mạnh về đêm, đớp mồi rồi kéo xé dây chạy dài.', meme: 'Miệng rộng tới dưới mắt, răng nhọn chi chít, hung thần của khúc sông.' },
];
