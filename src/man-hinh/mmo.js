const root = document.querySelector('.world');
const pulling = root.dataset.state === 'pulling';
const asset = '../../03-asset-xu-ly/';
const icon = (name, alt = '') => `<img class="px" src="${asset}icon/${name}-20.png" alt="${alt}">`;
const sprite = (name, width, height, alt = '') => `<img class="px" width="${width * 2}" height="${height * 2}" src="${asset}tren-xuong/${name}.png" alt="${alt}">`;
// All positions are CSS pixels. Feet land on the four piers; tips use the measured native sprite coordinates.
const anglers = [
  {name:'[Cá Lóc] Tèo_SócTrăng', sprite:'tv-khan-ran', w:39, h:42, x:224, y:137, tip:[37,1], float:[303,183], label:[272,119], sub:'Cấp 12'},
  {name:'MậpCâuCá', sprite:'tv-ao-phao-cam', w:36, h:42, x:175, y:202, tip:[33,2], left:true, float:[217,151], label:[247,184]},
  {name:'thuthu01', sprite:'tv-non-la', w:39, h:42, x:388, y:141, tip:[36,2], float:[484,190], label:[416,120], you:true},
  {name:'Bé_Na', sprite:'tv-ao-hoa', w:40, h:42, x:306, y:202, tip:[38,1], left:true, float:[329,255], label:[358,184]},
  {name:'Út_Mít', sprite:'tv-ao-mua-xanh', w:39, h:42, x:562, y:144, tip:[36,2], float:[659,202], label:[590,124]},
  {name:'Na_CàMau', sprite:'tv-ao-ba-lo', w:37, h:42, x:491, y:206, tip:[35,1], left:true, float:[495,280], label:[538,187]},
  {name:'[Mưa Là Cá Lên] QuânBụi', sprite:'tv-nguoi-nhai', w:36, h:42, x:688, y:143, tip:[34,2], left:true, float:[666,179], label:[692,119], sub:'Người Dẫn Điện'},
  {name:'Sáu_SàiGòn', sprite:'tv-ao-mua-vang', w:38, h:42, x:756, y:213, tip:[36,1], float:[923,281], label:[773,208]},
  {name:'Ông Tư · NPC', sprite:'tv-ong-tu', w:40, h:38, x:292, y:260, tip:[38,1], left:true, float:[292,218], label:[319,244], npc:true}
];
const players = anglers.map(a => `<div class="actor ${a.left ? 'flipped' : ''}" style="left:${a.x}px;top:${a.y}px">${sprite(a.sprite,a.w,a.h,a.name)}</div><div class="nameplate ${a.you ? 'you' : ''} ${a.npc ? 'npc' : ''}" style="left:${a.label[0]}px;top:${a.label[1]}px">${a.name}${a.sub ? `<small>${a.sub}</small>` : ''}</div>`).join('');
const lines = anglers.map((a,i) => {
  const tx = a.x + (a.left ? a.w - 1 - a.tip[0] : a.tip[0]) * 2;
  const ty = a.y + a.tip[1] * 2;
  const [fx,fy] = a.float;
  const line = a.you && pulling ? `M${tx} ${ty} L${fx} ${fy+4}` : `M${tx} ${ty} Q${(tx+fx)/2+8} ${ty+10} ${fx} ${fy}`;
  return `<path class="line ${a.you ? 'your-line' : ''}" d="${line}"/><g><ellipse class="ripple" cx="${fx}" cy="${fy+2}" rx="10" ry="4" style="animation-delay:-${i*.2}s"/>${a.you && pulling ? '' : `<g class="bobber" style="animation-delay:-${i*.2}s"><path d="M${fx} ${fy-7}v4" stroke="#312b22"/><rect x="${fx-2}" y="${fy-4}" width="4" height="8" rx="1" fill="#fff5d8" stroke="#403328" stroke-width=".7"/><path d="M${fx-2} ${fy-4}h4v4h-4z" fill="#e45642"/></g>`}</g>`;
}).join('');
const walkers = [
  {name:'Hải_CầnThủ',sprite:'tv-hoc-sinh',w:18,h:36,x:540,y:250,delay:'-2s'},
  {name:'LongXuyên_Fisher',sprite:'tv-ao-dai',w:23,h:36,x:605,y:250,labelTop:-30,delay:'-7s'},
  {name:'Bảy_BếnTre',sprite:'tv-hoc-sinh',w:18,h:36,x:684,y:266,delay:'-5s'},
  {name:'Mận_MiềnTây',sprite:'tv-ao-dai',w:23,h:36,x:838,y:258,delay:'-1s'}
].map(a=>`<div class="actor walker" style="left:${a.x}px;top:${a.y}px;animation-delay:${a.delay}">${sprite(a.sprite,a.w,a.h,a.name)}<span class="nameplate" style="left:${a.w}px;top:${a.labelTop ?? -15}px">${a.name}</span></div>`).join('');
root.classList.toggle('pulling',pulling);
root.innerHTML = `
<img class="map px" width="960" height="540" src="${asset}x1/ban-do-xom-cau.png" alt="Bến Ao Làng lúc hoàng hôn, bốn cầu gỗ bên sông, sạp cá và giếng làng">
<div class="vignette"></div>
<div class="selection" style="left:394px;top:218px"></div>
${players}${walkers}
<div class="actor" style="left:436px;top:252px">${sprite('tv-ba-nam',26,35,'Bà Năm bán cá')}</div>
<div class="nameplate npc" style="left:450px;top:234px">Bà Năm · Chợ cá</div><span class="mission-mark" style="left:424px;top:252px">!</span>
<div class="actor" style="left:268px;top:302px">${sprite('tv-meo',15,17,'Mèo bên Ông Tư')}</div>
<div class="actor" style="left:723px;top:303px">${sprite('tv-cho',20,18,'Chó trên bờ cát')}</div>
<svg class="fishing-lines" viewBox="0 0 960 540" aria-label="Dây câu từ đầu cần xuống các phao trên sông">${lines}${pulling ? `<g><path class="fish-shadow" d="M467 191q13 -15 34 -1q-8 18 -31 9l-8 8v-16z"/><path class="splash" d="M480 185l-5 -9m13 10l4 -12m4 17l8 -5m-31 12l-8 3"/><ellipse class="ripple" cx="486" cy="195" rx="20" ry="9"/></g>` : ''}</svg>
<span class="water-spark" style="left:320px;top:159px">✧</span><span class="water-spark" style="left:638px;top:219px;animation-delay:-1s">✦</span><span class="water-spark" style="left:457px;top:178px;animation-delay:-1.5s">✧</span>
<div class="bubble" style="left:231px;top:84px">anh 4 lại nữa hả trời</div><div class="bubble" style="left:401px;top:85px;animation-delay:-3s">ai chỉ chỗ câu cá chép với</div><div class="bubble" style="left:612px;top:83px;animation-delay:-6s">kèo giải 20h nha ae</div>
<div class="catch-float" style="left:307px;top:339px">+ Cá Chép 1,8 kg</div><div class="catch-float rare" style="left:518px;top:370px;animation-delay:-1.5s">✦ HIẾM! Cá Rô Phi Công 2,1 kg ✦</div>
<header class="hud panel profile" aria-label="Thông tin người chơi"><div class="profile-head"><div class="avatar"><img class="px" src="${asset}x1/nv-non-la.png" alt=""></div><div><h1>thuthu01</h1><p class="rank">Cần Thủ Tập Sự · Cấp 7</p></div></div><div class="wallet"><span>${icon('xu','xu')}12.450</span><span>${icon('ngoc-trai','ngọc trai')}35</span></div><div class="meter"><i style="width:80%"></i><span>Sức câu 80/100</span></div><div class="meter durability"><i style="width:64%"></i><span>Độ bền cần 64/100</span></div><div class="meter ice"><i style="width:35%"></i><span>Thùng đá 7/20</span></div><div class="xp" role="progressbar" aria-label="Kinh nghiệm cấp 7" aria-valuenow="64" aria-valuemin="0" aria-valuemax="100"><i></i></div></header>
<nav class="hud toolbar" aria-label="Menu nhanh"><a class="square" href="03-can-cau.html" aria-label="Cần câu">${icon('can-cau')}</a><button class="square" type="button">Chat</button><button class="square mail" type="button" aria-label="Thư: 3 thư mới">✉<span class="badge">3</span></button><button class="square" type="button">Hội</button><button class="square" type="button" aria-label="Menu">☰</button></nav>
<div class="hud clock">17:42 · Nắng chiều</div>
<aside class="hud panel quest"><h2>Nhiệm vụ ngày <span>⌃</span></h2><p class="done">✓ Câu 5 con cá bất kỳ (5/5)</p><p>○ Câu 3 Cá Rô Đồng (1/3)</p><p>○ Bán cá cho Bà Năm</p><p class="event">Sự kiện: Mùa nước nổi · còn 2 ngày</p></aside>
<aside class="hud panel announcement">${icon('loa-phuong')}<div><p><b>LOA PHƯỜNG:</b> Anh 4 xóm trên bị công an dí vì đá gà, nhảy ao trốn làm động nước!</p><div class="effect">Cá cắn -50% · 42 giây</div></div></aside>
<aside class="hud panel area"><h2>Xóm Câu · Bến Ao Làng</h2><div class="minimap" role="img" aria-label="Bản đồ nhỏ với vị trí người chơi"><i style="left:36px;top:35px"></i><i style="left:42px;top:44px"></i><i class="me" style="left:66px;top:35px"></i><i style="left:59px;top:47px"></i><i style="left:94px;top:35px"></i><i style="left:88px;top:47px"></i><i style="left:123px;top:34px"></i><i style="left:130px;top:47px"></i><i style="left:92px;top:52px"></i><i style="left:105px;top:53px"></i><i style="left:115px;top:54px"></i><i style="left:143px;top:54px"></i></div><div class="population"><span>Kênh 1 · 126 người</span><em>● Ổn định</em></div></aside>
<aside class="hud panel tournament"><p>Giải câu 20h · còn 12:30</p><div><button type="button">Đăng ký</button><button type="button">Chi tiết</button></div></aside>
<section class="hud panel chatlog" aria-label="Chat thu gọn"><div class="chat-tabs"><span>Kênh chung · Hội · Hệ thống</span><span>−</span></div><p><b>[Kênh] Tèo_SócTrăng:</b> kèo giải 20h nha ae</p><p class="guild"><b>[Hội] Út_Mít:</b> ai có thính cho mượn</p><p class="system">[Hệ thống] Mùa nước nổi còn 2 ngày</p></section>
<button class="hud joystick" type="button" aria-label="Joystick di chuyển"></button><button class="hud run" type="button">Chạy</button>
<div class="hud news">Bé_Na vừa câu được <b>Cá Rô Phi Công 2,1 kg (Hiếm)!</b></div>
<nav class="hud baitbar" aria-label="Chọn mồi"><button class="bait active" type="button" aria-pressed="true"><kbd>1</kbd><small>x24</small>${icon('moi-giun')}Giun</button><button class="bait" type="button"><kbd>2</kbd><small>x10</small><i class="bait-art cam"></i>Cám</button><button class="bait" type="button"><kbd>3</kbd><small>x6</small><i class="bait-art tep"></i>Tép</button><button class="bait" type="button"><kbd>4</kbd><small>x2</small><i class="bait-art gia"></i>Mồi giả</button><button class="bait" type="button"><kbd>5</kbd><small>x1</small><i class="bait-art thinh"></i>Thính</button></nav>
<nav class="hud actions" aria-label="Thao tác nhân vật"><button class="action" type="button"><span class="sit" aria-hidden="true"></span>Ngồi</button><a class="action" href="03-can-cau.html">${icon('can-cau')}Đổi cần</a><button class="action" type="button">${icon('gio-ca')}Túi</button><a class="action" href="04-so-ca.html">${icon('so-ca')}Sổ Cá</a></nav>
<button class="round bait-button" type="button">Mồi</button><button class="round emote" type="button"><span>☺</span>Biểu cảm</button><a class="round cast" href="${pulling ? '08-ben-cau-mmo.html' : '09-keo-ca-mmo.html'}">${icon('can-cau')}${pulling ? 'KÉO!' : 'Quăng cần'}<small>SPACE</small></a>
${pulling ? `<section class="minigame" aria-label="Minigame kéo cá"><header><h2>Cá đang vùng vẫy!</h2><time>0:07</time></header><img class="unknown px" src="${asset}bong/ca-ro-dong.png" width="84" height="48" alt="Bóng cá chưa biết loài"><span class="unknown-label">???</span><div class="tension-wrap"><div class="tension" role="meter" aria-label="Lực căng dây" aria-valuenow="60" aria-valuemin="0" aria-valuemax="100"></div><div class="pull-progress" role="progressbar" aria-label="Tiến độ kéo cá lên" aria-valuenow="62" aria-valuemin="0" aria-valuemax="100"><i></i></div></div><p class="instruction">Giữ Space để kéo · thả tay khi dây đỏ</p></section>` : ''}
<footer class="shortcuts">WASD di chuyển · Space quăng/giật cần · E tương tác · 1-5 đổi mồi · Tab đổi cần · B túi · C Sổ Cá · Enter chat</footer>`;
// Keyboard action switches between the two supplied visual states, without simulating game mechanics.
document.addEventListener('keydown', event => {
  if (event.code === 'Space' && event.target === document.body) {
    event.preventDefault();
    root.querySelector('.cast').click();
  }
});
