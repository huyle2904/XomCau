// Ảnh pixel B của diễn viên ngoài rig người (xe, thú cưng): lọc theo cỡ hiện như locPixel của rig-nhan-vat.js. Mỗi px sprite từ
// 1 px thiết bị trở lên thì nearest, nhỏ hơn (góc nhìn Xa ở s = 1) thì tuyến tính để co đều. canh.js gọi locTheoCo khi đổi s.
const ds = new Set();
let kieu = 'nearest';

export function dangKyPixel(source) {
  source.autoGenerateMipmaps = false;
  source.scaleMode = kieu;
  ds.add(source);
}

export function locTheoCo(pxThietBiMoiPx) {
  kieu = pxThietBiMoiPx >= 1 - 1e-6 ? 'nearest' : 'linear';
  for (const s of ds) if (s.scaleMode !== kieu) s.scaleMode = kieu;
}
