# Việc PB4: Pixel B phase 4 - vài gương mặt, NPC và NPC động sang pixel, dọn đường vẽ mềm của người

Bạn là terminal đã làm PB1, PB2 (giữ pipeline nhan-vat/cong-cu/dung_pixel.py). Đọc thêm luật chung các terminal đang chạy: C:/Users/Administrator/AppData/Local/Temp/xomcau-spec/KN-chung.txt (KN1 Trời đổi, KN2 Sinh vật, KN3 Màn mở đầu đang sửa game; PB3 đang làm xe, thú: không sửa file của họ; file dùng chung đọc lại trước khi sửa, sửa nhỏ).

## Phạm vi
1. Gương mặt: người dùng chốt làm trước VÀI mặt: nam trẻ, nữ trẻ (đã có), người già (ông, bà: nếp nhăn, râu bạc cho ông), giang hồ (mặt ngầu, sẹo hoặc ria). Thiết kế tham khảo tai-lieu/thiet-ke/guong-mat.md và %TEMP%/guong-mat/mau-guong-mat.png, mau-npc.png. Mỗi mặt 5 hướng x các biểu cảm hiện có (bình thường, cười, ngạc nhiên...), cùng neo với thân pixel. Người chơi chọn mặt ở Tạo nhân vật và Tủ đồ (lớp `mat`) nếu hợp; NPC dùng mặt theo vai.
2. NPC (npc/du-lieu.json) và NPC động (npc/npc-dong.json): mọi bộ đồ riêng NPC (đồ không bán) sang pixel B (code trên mặt nạ khung nếu dáng thường; GPT Image 2 cho dáng lạ: áo công an, áo bà ba, đồ Anh Bảnh...), để mọi NPC, NPC động, người câu giả đều vẽ pixel 5 hướng; gán mặt (người già cho cụ Tám, cụ Chín, Ông Ba, bà Sáu...; giang hồ cho Anh Bảnh, Tư Chích, Ba Chọi...). Chỉ sửa trường trang phục/mặt của NPC trong JSON; lời thoại để KN3.
3. Dọn: khi mọi người đã pixel thì bỏ đường vẽ mềm của người trong rig-nhan-vat.js (huongVeNv, thayPixel nếu không còn món nào thiếu, ảnh mảnh mềm nhan-vat/anh/ không còn dùng, nhan-vat/xem ảnh duyệt cũ); KHÔNG xoá phần cá giơ tay (rig.json `ca`, KN2 đang dùng) và phần xe/thú (PB3). Ảnh GUI nhân vật (thẻ người chơi, chân dung NPC, thẻ share) ghép từ pixel.
4. Cập nhật AGENTS.md mục 3, 4, 5 (diễn viên người là pixel B; NPC pixel; ảnh chuẩn nhân vật đổi sang nhan-vat/xem/pixel-b*.png), nhan-vat/README.md, npc/README.md.
5. Quota: GPT Codex 7 ngày ~60%, dừng ở 80% và nhắn main. Có thể mở tối đa 3 subagent.

## Nghiệm thu
1536x776 DPR1.25 và 844x390 DPR3: mọi NPC ở 3 map + nhà + NPC động (?npcDong=<id>) vẽ pixel đúng bộ, đi 8 hướng; người câu giả ?nguoi=12; chọn mặt ở tạo nhân vật; không lỗi JS; ảnh chụp gửi main. Không commit. worker_done kèm số lượt sinh ảnh, quota cuối, chỗ còn yếu.
