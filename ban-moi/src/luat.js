// Hằng số lưới và luật chơi của bản mới, lấy theo ban-moi/README.md (mục 1, 5). Mọi số đo tính bằng ô.
// Cỡ khung nhân vật, neo, đầu, nón, cá không ở đây: đọc từ JSON.

export const KHUNG = { w: 960, h: 540 }; // khung gốc; s = max(1, floor(min(W / 960, H / 540)))
export const TOC_DO = 126; // ô/giây (bằng 220 px/giây bản cũ)
export const TAM_CAU = 30; // chân cách mép nước không quá 30 ô là câu được
export const QUANG_GAN = 36; // phao rơi cách chân 36-96 ô
export const QUANG_XA = 96;
// hộp chân dùng để va chạm: ±6 ô ngang, ±3 ô dọc (bằng ±11, ±5 px bản cũ, 1 ô = 1,74 px)
export const CHAN_X = 6;
export const CHAN_Y = 3;
export const O_LUOI = 6; // cỡ ô lưới tìm đường A*
