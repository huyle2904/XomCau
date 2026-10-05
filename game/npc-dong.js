// NPC động (npc/npc-dong.json, thiết kế tai-lieu/thiet-ke/npc-dong.md, game/README.md mục NPC động): nhân vật mạng chế (Anh Bảnh
// chạy xe máy qua lối chính, năm người đi bộ ghé người chơi nói câu cửa miệng), Tư Chích chích điện người đang câu, Ba Chọi bị hai
// công an xã dí nhảy xuống nước làm nước động. Diễn viên rig mềm mặc bộ `tp` riêng, thêm vào map đang chạy như người đi lại (không
// chặn đường, không bấm nói chuyện được); canh.js gọi capNhatNguoi cho người có `dong`.
// Lịch theo giờ chung (su-kien.js bayGio): NPC ra ở mọi mốc (lechPhut + lechMapPhut[map]) + k x chuKyPhut, dài tối đa keoDaiGiay;
// một map một NPC động một lúc (lượt bắt đầu lúc NPC khác đang ra thì bỏ). Mọi máy cùng lịch; đường đi, hậu quả tính riêng từng
// máy, không gửi qua mạng: NPC đi tới người chơi của máy đó. Vào map giữa lượt thì NPC vẫn ra nếu lượt còn đủ dài.
// Hậu quả không bao giờ mất xu, cá trong giỏ, mồi, đồ hay tiến trình:
// - Bị giật (Tư Chích, `chich`): mất lượt câu đang dở (cauCa.huyCau giuMoi), khoá điều khiển khoaGiay, rung màn rungGiay (lệch
//   tối đa rungPx px thiết bị), run người (rig giatDien), loa phường; mỗi lượt giật một lần. Không giật người dưới cấp
//   capToiThieu hay đang làm chuỗi người mới, người đang cưỡi xe, đang mở hộp thoại: khi đó hắn giật người câu giả đang câu gần
//   người chơi nhất (chỉ để xem), không có ai thì chích cá một mình ở mép nước gần người chơi.
// - Nước động (Ba Chọi, `nuocDong`): phao rơi trong banKinh ô quanh chỗ nhảy trong `giay` giây thì thời gian chờ nhân heSoCho
//   (moc heSoCho của cau-ca.js, choi.js nhân vào); phao đang chờ trong vùng lúc nhảy thì cá chạy (cauCa.caChay); người câu giả
//   trong vùng thu cần nghỉ; mặt nước trong vùng gợn lăn tăn tới khi hết.
// ?npcDong=<id>[:giây] (thử): chỉ NPC đó ra, mỗi (giây + 20) giây một lượt dài `giây` (mặc định keoDaiGiay của nó).
import { DUONG } from './du-lieu.js';
import { TOC_DO_O } from './hinh-hoc-o.js';
import { huongTheo8, kep, laTrai, taoNgauNhien } from './hinh-hoc.js';
import { ganXe, thongSoXe } from './xe.js';

const MO = 0.5; // giây hiện dần ở cổng, mờ dần khi ra
const VAO_TRE = 5000; // ms: vào map trễ hơn chừng này sau lúc lượt bắt đầu thì lượt phải còn ít nhất CON_TOI_THIEU mới ra
const CON_TOI_THIEU = 20000;
const NHO_SU = 20000; // ms: người chơi vừa được cá, vừa sổng trong chừng này thì NPC nói câu theo chuyện đó
const BUOC_GIAT = ['nap', 'quang', 'cho', 'can', 'keo']; // bước câu bị mất khi bị giật (cá đã lên tay thì thôi)

export async function taoNpcDong({ canh, nv, G, S, NV, VP, cauCa, xe, amThanh, query, bayGio, daVao, noi, chuBay, tenMap, ngheCau }) {
  const r = await fetch(DUONG.npcDong, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${r.status} npc-dong.json`);
  const D = await r.json();
  const ds = Object.entries(D.nhanVat).filter(([, d]) => d.lich).map(([id]) => id); // NPC có lịch riêng (công an đi theo Ba Chọi)

  // ---------- lịch ----------
  const ep = /^([a-z0-9-]+)(?::(\d+))?$/.exec(query.get('npcDong') || '');
  if (ep && !D.nhanVat[ep[1]]?.lich) console.warn(`?npcDong: không có NPC động "${ep[1]}" có lịch`);
  function lich(id, mapId) {
    const l = D.nhanVat[id].lich;
    if (ep) {
      if (ep[1] !== id) return null;
      const keo = (Number(ep[2]) || l.keoDaiGiay) * 1000;
      return { chuKy: keo + 20000, keoDai: keo, lech: 0 };
    }
    return { chuKy: l.chuKyPhut * 60000, keoDai: l.keoDaiGiay * 1000, lech: (l.lechPhut + (D.lechMapPhut[mapId] ?? 0)) * 60000 };
  }
  // lượt của `id` đang diễn lúc t (ms giờ chung): { batDau, ketThuc } hoặc null
  function lanDang(id, mapId, t) {
    const L = lich(id, mapId);
    if (!L) return null;
    const batDau = Math.floor((t - L.lech) / L.chuKy) * L.chuKy + L.lech;
    return t < batDau + L.keoDai ? { batDau, ketThuc: batDau + L.keoDai } : null;
  }
  // lượt được diễn trên map lúc t: lượt đang diễn bắt đầu sớm nhất, trừ khi lúc nó bắt đầu đã có NPC khác đang ra (bắt đầu trước,
  // hoặc cùng lúc mà đứng trước trong npc-dong.json)
  function chonLuot(mapId, t) {
    let tot = null;
    for (const id of ds) {
      const l = lanDang(id, mapId, t);
      if (l && (!tot || l.batDau < tot.batDau)) tot = { id, ...l };
    }
    if (!tot) return null;
    for (const id of ds) {
      if (id === tot.id) continue;
      const l = lanDang(id, mapId, tot.batDau);
      if (l && (l.batDau < tot.batDau || (l.batDau === tot.batDau && ds.indexOf(id) < ds.indexOf(tot.id)))) return null;
    }
    return tot;
  }

  // ---------- trạng thái ----------
  let luot = null; // lượt đang diễn trên map đang chạy
  const daDien = new Set(); // `${map}:${id}:${batDau}` đã diễn trên máy này
  const vung = []; // nước động: { map, x, y, r, het (ms giờ chung), heSo, t (giây từ lúc nhảy), boi, gon, hen }
  const hoQuang = []; // tia điện đang hiện: { tu(), den(), het (performance.now) }
  let khoaDen = 0; // performance.now: hết khoá điều khiển
  let rungDen = 0, rungPx = 0, dangRung = false;
  const suCau = { duoc: -1e9, song: -1e9 }; // performance.now lúc người chơi vừa được cá, vừa sổng hoặc đứt dây
  const u = () => canh.tl();
  const kc = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const trongMan = (x, y, le = 0) => {
    const k = canh.kh();
    return x > k.trai - le && x < k.phai + le && y > k.tren - le && y < k.duoi + le;
  };
  const thayToi = (q) => trongMan(q.nv.x, q.nv.y, -10);

  ngheCau((buoc) => {
    if (buoc === 'khoe') suCau.duoc = performance.now();
    else if (buoc === 'song' || buoc === 'dut') suCau.song = performance.now();
    else return;
    // NPC đang đứng gần thấy chuyện thì nói ngay câu theo chuyện đó
    const q = luot?.q;
    const k = q && D.nhanVat[q.idDong].noiKhi?.[buoc === 'khoe' ? 'duoc' : 'song'];
    if (k && !q.roi && thayToi(q) && kc(q.nv, nv) < 260 * u() && !q.daNoiChuyen) {
      q.daNoiChuyen = true;
      noi(q, k[Math.floor(luot.rng() * k.length)]);
    }
  });

  // ---------- diễn viên ----------
  function themDv(id, x, y, huong = 'xuong') {
    const d = D.nhanVat[id];
    const q = canh.T.M.themNguoi({
      id: `dong-${id}`, ten: d.ten, vai: d.vai, danhHieu: d.vai, tp: d.tp, x, y, huong, di: true, dong: true, kieuCan: d.kieuCan,
    }, false);
    Object.assign(q, { idDong: id, duong: [], toc: TOC_DO_O * (d.tocDo ?? 0.5), mo: 0, roi: false, dung: false, tuThe: null, vao: null });
    q.nhip = kep(d.tocDo ?? 0.5, 0.6, 1.5); // nhịp bước theo tốc độ: đi chậm bước chậm, chạy bước nhanh
    q.nv.alpha = 0;
    return q;
  }
  // chỗ đi được gần (x, y) nhất (tâm ô lưới A*), xe: chỗ xe đứng vừa
  function gan(x, y, ts = null) {
    if (ts) return canh.choXe(x, y, ts);
    const L = canh.T.M.luoi;
    const c = L.gan(x, y, 40);
    return c && L.tam(c.c, c.r);
  }
  // cổng gần (x, y) nhất (đường chim bay): { ngoai: giữa vùng cổng ở mép map (thường ngoài chỗ đi được), trong: chỗ đi được gần
  // nó nhất }. NPC hiện dần ở `ngoai` rồi đi thẳng vào `trong`; về thì đi tới `trong` rồi thẳng ra `ngoai`, mờ dần trên đoạn đó.
  function congGan(x, y, ts = null) {
    let tot = null;
    for (const c of canh.T.M.cong) {
      const p = { x: c.vung.x + c.vung.w / 2, y: c.vung.y + c.vung.h / 2 };
      const d = Math.hypot(p.x - x, p.y - y);
      if (!tot || d < tot.d) tot = { p, d };
    }
    const trong = tot && gan(tot.p.x, tot.p.y, ts);
    return trong && { ngoai: tot.p, trong };
  }
  // thêm diễn viên ở cổng `c`, đi vào chỗ đi được
  function vaoCong(id, c) {
    const q = themDv(id, c.ngoai.x, c.ngoai.y, huongTheo8(c.trong.x - c.ngoai.x, c.trong.y - c.ngoai.y));
    q.vao = c.trong;
    q.duong = [c.trong];
    return q;
  }
  // đường A* tới (x, y); chưa vào tới chỗ đi được (còn ở cổng) thì tính từ chỗ vào và đi qua đó trước
  function diToi(q, x, y) {
    const tu = q.vao || q.nv;
    const d = q.xeTS ? canh.timDuongXe(tu.x, tu.y, x, y, q.xeTS) : canh.timDuong(tu.x, tu.y, x, y);
    q.duong = q.vao ? [q.vao, ...(d || [])] : d || [];
    return !!d;
  }
  function veCong(q) {
    q.veCong = true;
    q.dung = false;
    q.tuThe = null;
    const c = congGan(q.nv.x, q.nv.y, q.xeTS);
    if (!c) {
      q.roi = true;
      return;
    }
    diToi(q, c.trong.x, c.trong.y);
    q.duong.push(c.ngoai);
    q.raCong = true;
  }
  // đi theo đường A* (đường đã làm thẳng, không chạm vật) với tốc độ q.toc; trả true khi đang đi
  function diTheoDuong(q, dt) {
    let con = q.toc * dt;
    let di = false;
    while (con > 1e-6 && q.duong.length) {
      const p = q.duong[0];
      const dx = p.x - q.nv.x, dy = p.y - q.nv.y;
      const d = Math.hypot(dx, dy);
      di = true;
      if (d <= con) {
        q.nv.position.set(p.x, p.y);
        con -= d;
        if (p === q.vao) q.vao = null;
        q.duong.shift();
        continue;
      }
      if (d > 0.5) q.nv.datHuong(huongTheo8(dx, dy));
      q.nv.position.set(q.nv.x + (dx / d) * con, q.nv.y + (dy / d) * con);
      con = 0;
    }
    q.x = q.nv.x;
    q.y = q.nv.y;
    if (!q.nhay) q.nv.zIndex = q.nv.y;
    return di;
  }
  // canh gọi mỗi khung cho người có `dong`: hiện dần, đi, tư thế, rig; trả true vì đã tự cập nhật
  function capNhatNguoi(q, dt, thay) {
    if (!q.dong) return false;
    if (!q.choXe) q.mo = kep(q.mo + (q.roi ? -dt : dt) / MO, 0, 1);
    q.nv.alpha = q.mo;
    const dangDi = !q.dung && !q.choXe && !q.nhay && diTheoDuong(q, dt);
    q.nv.batDau(q.tuThe || (dangDi ? 'di' : 'dung'));
    if (thay) q.nv.capNhat(dangDi && !q.nv.xe ? dt * q.nhip : dt);
    return true;
  }
  function boDv(L, q) {
    canh.boNguoi(q);
    L.dv.splice(L.dv.indexOf(q), 1);
  }

  // ---------- chọn câu nói ----------
  const vuaDuoc = () => performance.now() - suCau.duoc < NHO_SU;
  const vuaSong = () => performance.now() - suCau.song < NHO_SU;
  // câu khi tới chỗ người chơi: theo chuyện vừa xảy ra nếu NPC có câu cho chuyện đó, không thì lần lượt các câu `noi`; không lặp
  // lại câu vừa nói (null: hết câu mới)
  function cauToi(L, q) {
    const d = D.nhanVat[q.idDong];
    const k = d.noiKhi || {};
    const chuyen = vuaDuoc() && k.duoc ? k.duoc : vuaSong() && k.song ? k.song : null;
    let cau;
    if (chuyen && !q.daNoiChuyen) {
      q.daNoiChuyen = true;
      cau = chuyen[Math.floor(L.rng() * chuyen.length)];
    } else cau = d.noi[L.chiSo++ % d.noi.length];
    if (cau === q.cauTruoc) return null;
    q.cauTruoc = cau;
    return cau;
  }
  const noiNeuCo = (q, cau) => cau && noi(q, cau);

  // ---------- đi bộ ghé người chơi (diBo) ----------
  // Vào ở cổng gần người chơi, đi tới cạnh người chơi (đi theo khi người chơi đi chỗ khác), đứng quay mặt nói 1 tới 2 câu rồi về
  // cổng gần nhất; lượt sắp hết thì về luôn.
  function taoDiBo(id, M) {
    const c = congGan(nv.x, nv.y);
    if (!c) return null;
    const q = vaoCong(id, c);
    return { q, dv: [q], pha: 'toi', hen: 0, dich: null, t: 0, capNhat: capNhatDiBo };
  }
  // Chỗ đứng cạnh `ai` cách `cach` ô: ưu tiên ngang hai bên (phía NPC đang tới trước), rồi chéo dưới, chéo trên, rồi gần thẳng
  // dưới; chỗ phải đứng được, để không đứng thẳng sau lưng (thân che nhau, nhãn chồng nhau) khi hai bên là nước hay lan can.
  function choCanh(q, ai, cach) {
    const s = q.nv.x < ai.x ? -1 : 1;
    for (const [hx, hy] of [[s, 0], [-s, 0], [s, 0.5], [-s, 0.5], [s, -0.5], [-s, -0.5], [s * 0.5, 1], [-s * 0.5, 1]]) {
      const l = Math.hypot(hx, hy);
      const x = ai.x + (hx / l) * cach, y = ai.y + (hy / l) * cach * 0.8 + 3;
      if (canh.chanDiDuoc(x, y)) return { x, y };
    }
    return { x: ai.x + s * cach, y: ai.y + 3 };
  }
  // chỗ đứng cạnh người chơi (cách 46 ô: bóng nói không che tên người chơi)
  const canhNguoiChoi = (q) => choCanh(q, nv, 46);
  function capNhatDiBo(L, dt) {
    const q = L.q;
    if (q.roi || q.veCong) return;
    const conLai = (L.ketThuc - bayGio()) / 1000;
    if (L.pha === 'toi') {
      if (conLai < 14) return veCong(q);
      if ((L.hen -= dt) <= 0) {
        L.hen = 1;
        const p = canhNguoiChoi(q);
        if (!L.dich || kc(L.dich, p) > 30) {
          L.dich = p;
          diToi(q, p.x, p.y);
        }
      }
      if (!q.daChao && thayToi(q) && kc(q.nv, nv) < 220) {
        q.daChao = true;
        noiNeuCo(q, cauToi(L, q));
      }
      if (kc(q.nv, nv) < 60 && q.duong.length <= 1) {
        q.duong = [];
        q.dung = true;
        q.nv.datHuong(huongTheo8(nv.x - q.nv.x, nv.y - q.nv.y));
        L.pha = 'noi';
        L.t = 0;
        if (!q.daChao) {
          q.daChao = true;
          noiNeuCo(q, cauToi(L, q));
        }
      }
    } else if (L.pha === 'noi') {
      L.t += dt;
      q.nv.datHuong(huongTheo8(nv.x - q.nv.x, nv.y - q.nv.y));
      if (L.t > 4.8 && !L.cau2) {
        L.cau2 = true;
        noiNeuCo(q, cauToi(L, q));
      }
      if (L.t > 9.5 || kc(q.nv, nv) > 140 || conLai < 6) veCong(q);
    }
  }

  // ---------- chạy xe máy qua lối chính (chayXe) ----------
  // Đi theo tuyenXe của map (các mốc nối bằng A* trên lưới hộp xe), chào khi thấy người chơi; người chơi đứng gần đường thì dừng 3
  // giây nói một câu rồi bốc đầu nhẹ chạy tiếp; hết tuyến (cổng) thì mờ dần.
  function taoChayXe(id, M) {
    const d = D.nhanVat[id];
    const du = VP.xe.find((x) => x.id === d.xe);
    const tuyen = D.tuyenXe[M.id];
    if (!du || !tuyen) return null;
    const ts = thongSoXe(du);
    const moc = tuyen.map(([x, y]) => gan(x, y, ts)).filter(Boolean);
    const duong = [];
    let tu = moc[0];
    for (const p of moc.slice(1)) {
      const doan = canh.timDuongXe(tu.x, tu.y, p.x, p.y, ts);
      if (!doan?.length) continue;
      duong.push(...doan);
      tu = doan[doan.length - 1];
    }
    if (!moc.length || !duong.length) return null;
    // hiện ở mốc đầu (cổng, mép map) rồi chạy hết tuyến; mốc cuối (cổng) đi thẳng ra, mờ dần
    const dau = { x: tuyen[0][0], y: tuyen[0][1] }, cuoi = tuyen[tuyen.length - 1];
    const q = themDv(id, dau.x, dau.y, huongTheo8(moc[0].x - dau.x, moc[0].y - dau.y));
    Object.assign(q, { xeTS: ts, toc: TOC_DO_O * du.tocDo, nhip: 1, duong: [moc[0], ...duong, { x: cuoi[0], y: cuoi[1] }], choXe: true, raCong: true });
    ganXe(q.nv, du).then(() => { q.choXe = false; }, () => { q.roi = true; q.choXe = false; });
    return { q, dv: [q], pha: 'chay', t: 0, capNhat: capNhatChayXe };
  }
  function capNhatChayXe(L, dt) {
    const q = L.q;
    if (q.roi || q.choXe) return;
    const conLai = (L.ketThuc - bayGio()) / 1000;
    L.tg = (L.tg || 0) + dt;
    if (L.pha === 'chay') {
      if (!q.daChao && thayToi(q) && kc(q.nv, nv) < 420) {
        q.daChao = true;
        noi(q, D.nhanVat[q.idDong].noi[0]);
      }
      // dừng khi đã chạy vào trong map (không dừng ngay ở cổng lúc người chơi đứng gần cổng) và tuyến còn dài
      if (!L.daDung && L.tg > 2.5 && q.duong.length > 3 && thayToi(q) && kc(q.nv, nv) < 150 && conLai > 8) {
        L.daDung = true;
        L.pha = 'dung';
        L.t = 0;
        q.dung = true;
        L.chiSo = Math.max(L.chiSo, 1);
        noiNeuCo(q, cauToi(L, q));
      } else if (!q.duong.length || conLai < -10) q.roi = true;
    } else if (L.pha === 'dung') {
      L.t += dt;
      if (L.t > 3) {
        L.pha = 'boc';
        L.t = 0;
        q.dung = false;
      }
    } else if (L.pha === 'boc') {
      // bốc đầu: xoay cả người lẫn xe quanh chân, đầu xe (phía đang nhìn) nhấc lên trong 0,9 giây; hướng thẳng không thấy nên bỏ
      L.t += dt;
      const h = q.nv.huong;
      const ngang = h !== 'xuong' && h !== 'len';
      q.nv.rotation = ngang && L.t < 0.9 ? (laTrai(h) ? 1 : -1) * 0.16 * Math.sin((Math.PI * L.t) / 0.9) : 0;
      if (L.t >= 0.9) L.pha = 'chay';
    }
  }

  // ---------- chích điện (chichDien) ----------
  const duocGiat = (c) => BUOC_GIAT.includes(cauCa.cau.buoc) && !xe.dangCuoi() && !G.dangMo() && S.cap >= c.capToiThieu && !NV.dangHuongDan();
  // người bị nhắm: người chơi (đủ điều kiện) hoặc người câu giả đang câu gần người chơi nhất trong 500 ô
  function mucTieu(c) {
    if (duocGiat(c)) return { nguoiChoi: true, nv };
    let tot = null;
    for (const n of canh.T.M.npcs) {
      if (!n.gia || n.di || n.an || !n.phao || !['cho', 'can', 'keo'].includes(n.buoc)) continue;
      const d = kc(n.nv, nv);
      if (d < 500 && (!tot || d < tot.d)) tot = { n, d };
    }
    return tot && { n: tot.n, nv: tot.n.nv };
  }
  function taoChichDien(id, M) {
    const c = D.nhanVat[id].chich;
    const mt = mucTieu(c);
    const p = mt ? mt.nv : nv;
    const cg = congGan(p.x, p.y);
    if (!cg) return null;
    const q = vaoCong(id, cg);
    return { q, dv: [q], pha: 'toi', hen: 0, mt, t: 0, capNhat: capNhatChichDien };
  }
  function capNhatChichDien(L, dt) {
    const q = L.q;
    const d = D.nhanVat[q.idDong];
    const c = d.chich;
    if (q.roi || q.veCong) return;
    const conLai = (L.ketThuc - bayGio()) / 1000;
    if (L.pha === 'toi') {
      if (conLai < 12) return veCong(q);
      if ((L.hen -= dt) <= 0) {
        L.hen = 0.8;
        L.mt = mucTieu(c);
        // không ai để giật: ra mép nước gần người chơi chích cá một mình
        const dich = L.mt ? choCanh(q, L.mt.nv, c.tam) : canh.diemDungCau(nv.x, nv.y);
        if (dich && (!L.dich || kc(L.dich, dich) > 16)) {
          L.dich = dich;
          diToi(q, dich.x, dich.y);
        }
      }
      if (!q.daChao && thayToi(q) && kc(q.nv, L.mt?.nv || nv) < 140) {
        q.daChao = true;
        noi(q, d.noi[0]);
      }
      // tới chỗ đứng đã chọn cạnh người bị nhắm (cách `tam` ô; chỗ đó không tới được thì chỗ gần nhất tới được, cách tối đa 60 ô)
      const cach = L.mt && kc(q.nv, L.mt.nv);
      const toiCho = L.dich && (kc(q.nv, L.dich) < 8 || !q.duong.length);
      const toi = L.mt ? toiCho && cach <= 60 : toiCho && !q.duong.length;
      if (toi) {
        q.duong = [];
        q.dung = true;
        q.tuThe = 'cho';
        L.pha = 'chich';
        L.t = 0;
        const den = L.mt ? L.mt.nv : canh.T.M.nuocO.ganNhat(q.nv.x, q.nv.y) || q.nv;
        q.nv.datHuong(huongTheo8(den.x - q.nv.x, den.y - q.nv.y));
        L.den = { x: den.x, y: den.y };
      }
    } else if (L.pha === 'chich') {
      L.t += dt;
      if (L.t > 0.25 && !L.daChich) {
        L.daChich = true;
        chich(L, c, d);
      }
      if (L.t > 1.4) {
        L.pha = 'chay';
        q.toc = TOC_DO_O * (d.tocDoChay ?? 1.2);
        q.nhip = kep(d.tocDoChay ?? 1.2, 0.6, 1.5);
        if (L.mt) noi(q, d.noi[1]);
        veCong(q);
      }
    }
  }
  function chich(L, c, d) {
    const q = L.q;
    const M = canh.T.M;
    const het = performance.now() + 750;
    const tu = () => q.nv.ngonMin || { x: q.nv.x, y: q.nv.y - 50 * u() };
    amThanh.phat('chichDien');
    if (!L.mt) {
      // chích cá một mình: ba tia xuống mặt nước, gợn quanh chỗ chích
      const g = L.den;
      for (let i = 0; i < 3; i++) {
        const lech = { x: g.x + (i - 1) * 9, y: g.y + (i % 2) * 5 };
        hoQuang.push({ tu, den: () => lech, het });
        canh.gonNuoc(lech.x, lech.y, 1.4);
      }
      return;
    }
    const ai = L.mt.nv;
    hoQuang.push({ tu, den: () => ({ x: ai.x, y: ai.y - 48 * u() }), het });
    const dd = ai.dinhDau(canh.lopY);
    const loa = (ten) => G.docLoa(d.loa.replace('{map}', tenMap()).replace('{ten}', ten), { map: M.id });
    if (L.mt.nguoiChoi) {
      cauCa.huyCau({ giuMoi: true });
      canh.T.duong = [];
      nv.giatDien = c.khoaGiay;
      khoaDen = performance.now() + c.khoaGiay * 1000;
      rungDen = performance.now() + c.rungGiay * 1000;
      rungPx = c.rungPx;
      chuBay(dd.x, dd.y - 12 * u(), '<b>Bị giật tê người!</b> Mất lượt câu', 'nhat');
      loa(S.ten);
    } else {
      cauCa.nghiNguoiGia(L.mt.n, c.khoaGiay + 3);
      ai.giatDien = c.khoaGiay;
      if (trongMan(ai.x, ai.y)) chuBay(dd.x, dd.y - 12 * u(), 'Bị giật tê người!', 'nhat');
      loa(L.mt.n.ten);
    }
  }

  // ---------- bị công an dí, nhảy xuống nước (biDi) ----------
  // Chọn chỗ nhảy J: mép nước câu được cách người chơi 60 tới 200 ô (gần 110 ô và trong màn được ưu tiên), đi tới được từ cổng;
  // W: điểm rơi trên nước câu được ngay ngoài mép. Ba Chọi chạy từ cổng gần J tới J, nhảy theo vòng cung xuống W, rồi bơi đi (vệt
  // gợn); hai công an chạy theo sau, tới mép nước thì dừng nói một câu rồi về cổng.
  function chonChoNhay(cong) {
    const M = canh.T.M;
    const ung = [];
    for (let r = 60; r <= 200; r += 20) {
      for (let i = 0; i < 24; i++) {
        const a = (i / 24) * Math.PI * 2;
        const x = nv.x + Math.cos(a) * r, y = nv.y + Math.sin(a) * r * 0.8;
        if (!canh.ganNuoc(x, y)) continue;
        const g = M.nuocO.ganNhat(x, y);
        if (g) ung.push({ J: { x, y }, g, diem: Math.abs(r - 110) + (trongMan(x, y, -30) ? 0 : 300) });
      }
    }
    if (!ung.length) {
      const s = canh.diemDungCau(nv.x, nv.y);
      const g = s && M.nuocO.ganNhat(s.x, s.y);
      if (g) ung.push({ J: s, g, diem: 0 });
    }
    ung.sort((a, b) => a.diem - b.diem);
    for (const c of ung.slice(0, 8)) {
      const d = canh.timDuong(cong.trong.x, cong.trong.y, c.J.x, c.J.y);
      if (!d?.length) continue;
      const J = d[d.length - 1];
      const g = M.nuocO.ganNhat(J.x, J.y);
      if (!g) continue;
      const dx = g.x - J.x, dy = g.y - J.y, l = Math.hypot(dx, dy) || 1;
      const xa = { x: g.x + (dx / l) * 18, y: g.y + (dy / l) * 18 };
      const W = M.nuocO.cau(xa.x, xa.y) ? xa : g;
      if (kc(J, W) < 90) return { J, W, duong: d };
    }
    return null;
  }
  function taoBiDi(id, M) {
    const d = D.nhanVat[id];
    const cg0 = congGan(nv.x, nv.y);
    if (!cg0) return null;
    const nhay = chonChoNhay(cg0);
    const cg = nhay ? congGan(nhay.J.x, nhay.J.y) : cg0;
    const q = vaoCong(id, cg);
    if (nhay) {
      const d2 = canh.timDuong(cg.trong.x, cg.trong.y, nhay.J.x, nhay.J.y);
      q.duong = [cg.trong, ...(d2?.length ? d2 : nhay.duong)];
    } else diToi(q, nv.x + 60, nv.y);
    // công an vào sau 1,5 và 2,4 giây
    const theo = (d.theo || []).map((ci, i) => ({ id: ci, i, tre: 1.5 + 0.9 * i, lech: i ? 24 : -24, q: null }));
    return { q, dv: [q], pha: 'chay', t: 0, nhay, cong: cg, theo, capNhat: capNhatBiDi };
  }
  function capNhatBiDi(L, dt) {
    const q = L.q;
    const d = D.nhanVat[q.idDong];
    L.t += dt;
    L.tg = (L.tg || 0) + dt;
    const dich = L.nhay ? L.nhay.J : { x: nv.x, y: nv.y };
    for (const a of L.theo) {
      if (!a.q && L.tg >= a.tre && !L.xongTheo) {
        a.q = vaoCong(a.id, L.cong);
        L.dv.push(a.q);
        diToi(a.q, dich.x + a.lech, dich.y + 6);
      }
      const ca = a.q;
      if (!ca || ca.roi || ca.veCong) continue;
      // công an thứ nhất hô khi đang đuổi (thấy trên màn); người thứ hai nói khi đã đứng ở mép nước sau cú nhảy và bóng nói của
      // người thứ nhất đã tắt (4,6 giây), để hai bóng không đè nhau; đứng nhìn xuống nước 5 giây rồi về
      const luc = a.i === 0 ? thayToi(ca) : !ca.duong.length && L.pha !== 'chay' && performance.now() - (L.tHo || 0) > 4600;
      if (!ca.daChao && luc) {
        ca.daChao = true;
        if (a.i === 0) L.tHo = performance.now();
        noi(ca, D.nhanVat[a.id].noi[0]);
      }
      if (!ca.duong.length) {
        ca.dung = true;
        ca.tDung = (ca.tDung || 0) + dt;
        if (L.nhay) ca.nv.datHuong(huongTheo8(L.nhay.W.x - ca.nv.x, L.nhay.W.y - ca.nv.y));
        if (ca.tDung > 5 && L.pha !== 'chay' && (a.i === 0 || ca.daChao)) veCong(ca);
      }
    }
    if (L.pha === 'chay') {
      if (!q.daChao && thayToi(q)) {
        q.daChao = true;
        noi(q, d.noi[0]);
      }
      if (L.nhay && !L.daHo && kc(q.nv, L.nhay.J) < 70) {
        L.daHo = true;
        noi(q, d.noi[1]);
      }
      if (!q.duong.length) {
        if (!L.nhay) {
          L.pha = 've';
          veCong(q);
          return;
        }
        // nhảy: vòng cung 0,75 giây từ J xuống W, chúi người về phía nước, bóng dưới chân tắt
        L.pha = 'nhay';
        L.t = 0;
        q.nhay = true;
        q.dung = true;
        q.nv.children[0].visible = false;
        q.nv.datHuong(huongTheo8(L.nhay.W.x - L.nhay.J.x, L.nhay.W.y - L.nhay.J.y));
      }
    } else if (L.pha === 'nhay') {
      const { J, W } = L.nhay;
      const k = Math.min(1, L.t / 0.75);
      const yDat = J.y + (W.y - J.y) * k;
      q.nv.position.set(J.x + (W.x - J.x) * k, yDat - 34 * Math.sin(Math.PI * k));
      q.nv.zIndex = yDat;
      q.nv.rotation = (W.x >= J.x ? 1 : -1) * 0.9 * k;
      q.x = q.nv.x;
      q.y = yDat;
      if (k >= 1) {
        L.pha = 'boi';
        L.t = 0;
        q.mo = 0;
        q.nv.alpha = 0;
        q.roi = true;
        nuocDong(L, d);
      }
    } else if (L.pha === 'boi') {
      if (!L.dv.some((a) => a !== q)) L.xongTheo = true;
    }
    if ((L.ketThuc - bayGio()) / 1000 < -15) for (const a of L.dv) a.roi = true;
  }
  function nuocDong(L, d) {
    const M = canh.T.M;
    const nd = d.nuocDong;
    const { J, W } = L.nhay;
    const dx = W.x - J.x, dy = W.y - J.y, l = Math.hypot(dx, dy) || 1;
    vung.push({
      map: M.id, x: W.x, y: W.y, r: nd.banKinh, het: bayGio() + nd.giay * 1000, heSo: nd.heSoCho, t: 0, gon: [], hen: 0,
      boi: { x: W.x, y: W.y, vx: (dx / l) * 26, vy: (dy / l) * 26, t: 0, hen: 0.35 },
    });
    amThanh.phat('nhayNuoc');
    for (let i = 0; i < 6; i++) canh.gonNuoc(W.x + Math.cos(i) * 8, W.y + Math.sin(i) * 4, 1.6);
    const r = nd.banKinh;
    const pg = cauCa.cau.phaoGoc;
    if (cauCa.cau.buoc === 'cho' && pg && kc(pg, W) <= r) cauCa.caChay('Nước động, <b>cá chạy hết rồi!</b>');
    for (const n of M.npcs) {
      if (!n.gia || n.di || n.an || !n.dich || kc(n.dich, W) > r) continue;
      if (cauCa.nghiNguoiGia(n, 6 + L.rng() * 8) && trongMan(n.nv.x, n.nv.y)) {
        const dd = n.nv.dinhDau(canh.lopY);
        chuBay(dd.x, dd.y - 10 * u(), 'Cá chạy hết rồi!', 'nhat');
      }
    }
    G.docLoa(d.loa.replace('{map}', tenMap()), { map: M.id });
  }

  const TAO = { diBo: taoDiBo, chayXe: taoChayXe, chichDien: taoChichDien, biDi: taoBiDi };

  // ---------- mỗi khung (choi.js khiCapNhat) ----------
  function capNhat(dt) {
    const now = performance.now();
    capNhatRung(now);
    for (let i = hoQuang.length - 1; i >= 0; i--) if (now > hoQuang[i].het) hoQuang.splice(i, 1);
    const M = canh.T.M;
    if (luot && luot.M !== M) luot = null; // đổi map: diễn viên đã bị huỷ cùng map cũ
    const t = bayGio();
    for (let i = vung.length - 1; i >= 0; i--) {
      if (t >= vung[i].het) vung.splice(i, 1);
      else vung[i].t += dt;
    }
    if (!M?.o || M.nha || canh.T.chuyen || !daVao()) return; // nhà riêng (nha.js): NPC động không vào
    if (!luot) batDau(M, t);
    if (!luot) return;
    luot.capNhat(luot, dt);
    for (const q of [...luot.dv]) {
      if (q.raCong && q.duong.length <= 1) q.roi = true; // đoạn cuối từ chỗ đi được ra cổng: mờ dần
      if (q.roi && q.mo <= 0) boDv(luot, q);
    }
    if (!luot.dv.length && !luot.theo?.some((a) => !a.q && !luot.xongTheo)) luot = null;
  }
  function batDau(M, t) {
    const l = chonLuot(M.id, t);
    if (!l) return;
    const khoa = `${M.id}:${l.id}:${l.batDau}`;
    if (daDien.has(khoa)) return;
    daDien.add(khoa);
    if (t - l.batDau > VAO_TRE && l.ketThuc - t < CON_TOI_THIEU) return;
    const L = TAO[D.nhanVat[l.id].kieu]?.(l.id, M);
    if (!L) return;
    const rng = taoNgauNhien(l.batDau % 2147483647);
    luot = { ...L, id: l.id, M, ketThuc: l.ketThuc, rng, chiSo: Math.floor(rng() * D.nhanVat[l.id].noi.length) };
  }

  // ---------- rung màn: dời cả cảnh (#san) và lớp chữ trên cảnh (#the-gioi) nguyên px thiết bị ----------
  const san = document.getElementById('san');
  const lopChu = document.getElementById('the-gioi');
  const gui = document.getElementById('gui');
  function capNhatRung(now) {
    if (now < rungDen) {
      const dpr = window.devicePixelRatio || 1;
      const z = parseFloat(getComputedStyle(gui).zoom) || 1;
      const dx = Math.round((Math.random() * 2 - 1) * rungPx), dy = Math.round((Math.random() * 2 - 1) * rungPx);
      san.style.transform = `translate(${dx / dpr}px, ${dy / dpr}px)`;
      lopChu.style.transform = `translate(${dx / dpr / z}px, ${dy / dpr / z}px)`;
      dangRung = true;
    } else if (dangRung) {
      san.style.transform = '';
      lopChu.style.transform = '';
      dangRung = false;
    }
  }

  // ---------- tia điện ở lớp mịn (choi.js khiVeMin): đường gãy khúc vàng lõi trắng, đổi hình mỗi khung; tia lách tách quanh người đang
  // run vì bị giật ----------
  function zigzag(a, b, lech, so) {
    const pts = [a];
    const dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
    for (let i = 1; i < so; i++) {
      const k = i / so, m = (Math.random() * 2 - 1) * lech;
      pts.push({ x: a.x + dx * k - (dy / l) * m, y: a.y + dy * k + (dx / l) * m });
    }
    pts.push(b);
    return pts;
  }
  // nét viền nâu đậm như mọi hình trong game, thân vàng kim, lõi trắng; bề dày theo ô map (to cùng cỡ cảnh ở mọi màn); `to`: hệ số
  // bề dày (tia chính 1, tia lách tách 0,7)
  function veTia(MIN, pts, to = 1) {
    const g = MIN.g;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.beginPath();
    pts.forEach((p, i) => (i ? g.lineTo : g.moveTo).call(g, MIN.ox + MIN.k * p.x, MIN.oy + MIN.k * p.y));
    for (const [mau, w] of [['#3f2e2b', 2.6], ['#f0c254', 1.6], ['#fffbe6', 0.65]]) {
      g.strokeStyle = mau;
      g.lineWidth = Math.max(1, w * to * MIN.k);
      g.stroke();
    }
  }
  function dsMin(MIN, dsVe) {
    const M = canh.T.M;
    if (!M) return;
    const k = u();
    const hop = (pts) => [Math.min(...pts.map((p) => p.x)) - 4, Math.min(...pts.map((p) => p.y)) - 4, Math.max(...pts.map((p) => p.x)) + 4, Math.max(...pts.map((p) => p.y)) + 4];
    for (const h of hoQuang) {
      const a = h.tu(), b = h.den();
      const pts = zigzag(a, b, 4, Math.max(4, Math.round(kc(a, b) / 6)));
      dsVe.push({ z: Math.max(a.y, b.y) + 60, hop: hop(pts), ve: () => veTia(MIN, pts) });
    }
    for (const ai of [nv, ...M.npcs.map((n) => n.nv)]) {
      if (!(ai.giatDien > 0) || ai.destroyed || !ai.visible) continue;
      // quanh thân (giữa thân cao khoảng 50 px thế giới cũ trên chân): 4 tia ngắn hướng ra ngoài
      const c = { x: ai.x, y: ai.y - 50 * k };
      for (let i = 0; i < 4; i++) {
        const a0 = Math.random() * Math.PI * 2;
        const a = { x: c.x + Math.cos(a0) * 24 * k, y: c.y + Math.sin(a0) * 40 * k };
        const b = { x: a.x + Math.cos(a0) * 16 * k, y: a.y + Math.sin(a0) * 16 * k };
        const pts = zigzag(a, b, 3, 3);
        dsVe.push({ z: ai.y + 1, hop: hop(pts), ve: () => veTia(MIN, pts, 0.7) });
      }
    }
  }

  // ---------- mặt nước (canh.themVeNuoc): vòng gợn lớn lúc nhảy, gợn lăn tăn trong vùng nước động, vệt bơi đi ----------
  canh.themVeNuoc((g, dt) => {
    const M = canh.T.M;
    if (!M?.o || canh.T.chuyen) return;
    const t = bayGio();
    for (const v of vung) {
      if (v.map !== M.id) continue;
      if (!trongMan(v.x, v.y, v.r + 40)) continue;
      const nuoc = (x, y) => M.nuocO.trenNuoc(x, y);
      // cột nước toé lúc rơi (0,8 giây): bọt trắng khối 2-3 ô quanh chỗ rơi, nhấp nháy; rồi bốn vòng elip nở ra ngoài trong 1,6
      // giây, so le 0,3 giây, gạch trắng rồi xanh nhạt, nét 1 ô, chỉ trên mặt nước
      if (v.t < 0.8) {
        const n = Math.round(14 * (1 - v.t / 0.8));
        for (let i = 0; i < n; i++) {
          const a = Math.random() * Math.PI * 2, rr = 2 + Math.random() * 11;
          const x = Math.round(v.x + Math.cos(a) * rr), y = Math.round(v.y + Math.sin(a) * rr * 0.55 - Math.random() * 4);
          if (nuoc(x, y + 2)) g.rect(x, y, 2 + (i % 2), 2);
        }
        g.fill({ color: 0xf6f2e8 });
      }
      for (const tre of [0, 0.3, 0.6, 0.9]) {
        const p = (v.t - tre) / 1.6;
        if (p < 0 || p >= 1) continue;
        const rx = Math.round(8 + p * 48), ry = Math.round(4 + p * 23);
        const co = new Set();
        for (let a = 0; a < 300; a++) {
          if (a % 12 > 8) continue; // gạch đứt quãng
          const goc = (a / 300) * Math.PI * 2;
          const x = Math.round(v.x + rx * Math.cos(goc)), y = Math.round(v.y + ry * Math.sin(goc));
          if (co.has(x * 65536 + y) || !nuoc(x, y)) continue;
          co.add(x * 65536 + y);
          g.rect(x, y, 1, 1);
        }
        g.fill({ color: p < 0.6 ? 0xf6f2e8 : 0xb2e7f7 });
      }
      // nước động: gạch gợn ngắn 2-5 ô dày đặc trong vùng, trắng xen màu bùn nhạt (nước đục), thưa dần ở 20 giây cuối
      const con = (v.het - t) / 1000;
      const can = Math.round(40 * kep(con / 20, 0, 1));
      v.hen -= dt;
      while (v.hen <= 0 && v.gon.length < can) {
        v.hen += 0.03;
        const a = Math.random() * Math.PI * 2, rr = Math.sqrt(Math.random()) * v.r;
        const x = Math.round(v.x + Math.cos(a) * rr), y = Math.round(v.y + Math.sin(a) * rr * 0.6);
        const dai = 2 + Math.floor(Math.random() * 4);
        if (nuoc(x, y) && nuoc(x + dai, y)) v.gon.push({ x, y, dai, t: 0, tong: 0.8 + Math.random() * 0.9, bun: Math.random() < 0.45 });
      }
      if (v.hen < 0) v.hen = 0;
      for (let i = v.gon.length - 1; i >= 0; i--) {
        const s = v.gon[i];
        s.t += dt;
        if (s.t >= s.tong) {
          v.gon.splice(i, 1);
          continue;
        }
        const k = s.t / s.tong;
        const d = Math.max(1, Math.round(s.dai * Math.min(1, 2.4 * Math.min(k, 1 - k) + 0.25)));
        g.rect(s.x + ((s.dai - d) >> 1), s.y, d, 1).fill({ color: s.bun ? 0xd9c79c : k < 0.6 ? 0xf6f2e8 : 0xb2e7f7 });
      }
      // vệt bơi đi 4 giây: gợn tròn nhỏ mỗi 0,35 giây ở chỗ người đang bơi
      const b = v.boi;
      if (b && b.t < 4) {
        b.t += dt;
        const x = b.x + b.vx * b.t, y = b.y + b.vy * b.t;
        if ((b.hen -= dt) <= 0) {
          b.hen = 0.35;
          if (nuoc(x, y)) canh.gonNuoc(x, y, 1);
        }
      }
    }
  });

  return {
    capNhat, capNhatNguoi, dsMin,
    // hệ số thời gian chờ cá cắn cho phao tại `phao` (moc heSoCho của cau-ca.js): trong vùng nước động thì heSoCho của vùng
    heSoCho(phao) {
      const M = canh.T.M;
      if (!M || !phao) return 1;
      const t = bayGio();
      let k = 1;
      for (const v of vung) if (v.map === M.id && t < v.het && kc(phao, v) <= v.r) k = Math.max(k, v.heSo);
      return k;
    },
    khoa: () => performance.now() < khoaDen, // đang bị giật: bỏ qua phím, chạm, nút câu
    // Space, nút Nói cạnh NPC động (choi.js): chỉ người đi bộ, chạy xe còn trong map; chích điện, bị đuổi, công an thì không
    noiDuoc: (q) => !!q?.idDong && !q.roi && ['diBo', 'chayXe'].includes(D.nhanVat[q.idDong]?.kieu) && !!D.nhanVat[q.idDong].noi?.length,
    noiVoi(q) {
      const k = D.nhanVat[q.idDong].noi;
      noi(q, k[Math.floor(Math.random() * k.length)]);
    },
    // kiểm tra tự động: lượt đang diễn, vùng nước động
    trangThai: () => ({
      luot: luot && { id: luot.id, pha: luot.pha, dv: luot.dv.map((q) => ({ id: q.idDong, x: Math.round(q.nv.x), y: Math.round(q.nv.y), mo: q.mo })) },
      vung: vung.map((v) => ({ map: v.map, x: Math.round(v.x), y: Math.round(v.y), r: v.r, con: Math.round((v.het - bayGio()) / 1000) })),
      khoa: performance.now() < khoaDen,
    }),
    lich: (mapId = canh.T.M?.id, t = bayGio()) => chonLuot(mapId, t),
  };
}
