// Localization (EN / VI) & Recruiter Playable Demo mode configuration.
// Default on soft 2D branch: English (`en`) + instant-play `DEMO` mode so foreign recruiters can open the link and play immediately.
// Switch language live via the EN/VI toggle or `?lang=vi` / `?lang=en`. Full legacy pixel mode: `?mem=0`.

const _q = new URLSearchParams(typeof location !== 'undefined' ? location.search : '');
export const MEM = _q.get('mem') !== '0';
export const DEMO = MEM && _q.get('full') !== '1';

const KHOA_LANG = 'xom-cau:lang';
function detectLang() {
  const ql = _q.get('lang');
  if (ql === 'en' || ql === 'vi') {
    try { localStorage.setItem(KHOA_LANG, ql); } catch { /* ignore */ }
    return ql;
  }
  try {
    const saved = localStorage.getItem(KHOA_LANG);
    if (saved === 'en' || saved === 'vi') return saved;
  } catch { /* ignore */ }
  return MEM ? 'en' : 'vi';
}

export const LANG = detectLang();
export const IS_EN = LANG === 'en';
export const tr = (en, vi) => (IS_EN ? en : vi);
export const fmtNum = (n) => Number(n || 0).toLocaleString(IS_EN ? 'en-US' : 'vi-VN');

export function setLang(next) {
  const l = next === 'vi' ? 'vi' : 'en';
  try { localStorage.setItem(KHOA_LANG, l); } catch { /* ignore */ }
  const u = new URL(location.href);
  if (u.searchParams.has('lang')) u.searchParams.set('lang', l);
  location.href = u.href;
}

// Curated 16-species demo pools for the two soft 2D playable maps (all verified in sinh-vat/du-lieu.json & rig.json).
export const DEMO_POOLS = {
  'bai-bien': [
    'ca-bong-cat', 'ca-bay-mau', 'ca-linh', 'ca-thoi-loi', 'ba-khia', 'tep-phat-sang',
    'ca-tai-tuong', 'ca-noc', 'tom-cang-xanh', 'cua-da-mat-sao',
    'bach-tuoc-con', 'ca-chep-hoa-rong', 'thuong-luong-con', 'ca-duoi-nuoc-ngot',
    'trai-dua', 'dien-thoai-vang',
  ],
  'lang-coi-xay': [
    'ca-long-tong', 'cua-cang-may-xuc', 'ech-ca-si',
    'ca-ro-dong', 'ca-chep', 'ca-loc', 'ca-lia-thia', 'rua-tai-do',
    'ca-koi', 'ca-hoi-van', 'ca-lang',
    'ca-ho', 'ca-tam', 'than-thac-bac', 'rong-may-suoi', 'ung-cao-su',
  ],
};

export const LOADING_TIPS_EN = [
  'Tip: Click anywhere on the water to walk over and cast your line automatically.',
  'Tip: Hold Space (or the Fish button) and release in the gold zone for a Perfect Cast!',
  'Tip: Small bobber nibbles are just teases — wait until the bobber sinks completely to hook!',
  'Tip: Press T anytime to open the Wardrobe and try on outfits, hats, expressions, pets, and vehicles.',
  'Tip: Press X to hop on your ride and cruise faster around the coast!',
  'Tip: Open the World Map (M) to travel between Sunny Beach and Watermill Village.',
];

export const AMBIENT_NAMES_EN = ['Alex', 'Maya', 'Sam', 'Chloe', 'Lucas', 'Emma', 'Noah', 'Mia', 'Leo', 'Zoe'];

const MAP_EN = {
  'bai-bien': {
    ten: 'Sunny Beach',
    mo: 'A breezy coastal cove with golden sand, crystal shallows, wooden piers, coral reefs, and tropical rift creatures.',
  },
  'lang-coi-xay': {
    ten: 'Watermill Village',
    mo: 'A cozy riverside hamlet with a wooden waterwheel, stone waterfalls, apple orchards, and rare freshwater legends.',
  },
  'ben-ong-ba': { ten: 'Riverside Pier', mo: 'Peaceful riverbank waters for beginner anglers.' },
  'pho-cau-son': { ten: 'Bridge Town', mo: 'Bustling lakeside shops and deep river channels.' },
  'doi-thong-thac-bac': { ten: 'Silver Falls Pines', mo: 'Cool mountain streams and misty waterfall pools.' },
  'le-hoi': { ten: 'Festival', mo: 'Seasonal catches.' },
  nha: { ten: 'My Home', mo: 'Your cozy personal getaway.' },
};

export const tMap = (id, fallback = '') => (IS_EN ? (MAP_EN[id]?.ten || fallback || id) : (fallback || id));
export const tMapDesc = (id, fallback = '') => (IS_EN ? (MAP_EN[id]?.mo || fallback) : fallback);

const HIEM_EN = {
  rac: 'Junk',
  thuong: 'Common',
  kha: 'Uncommon',
  hiem: 'Rare',
  quy: 'Epic',
  'huyen-thoai': 'Legendary',
  'than-thoai': 'Mythic',
};
export const tHiem = (h, fallback = '') => (IS_EN ? (HIEM_EN[h] || fallback || h) : (fallback || h));

const MAT_EN = {
  '': 'Auto',
  'binh-thuong': 'Normal',
  vui: 'Happy',
  'tap-trung': 'Focused',
  'ngac-nhien': 'Surprised',
  keo: 'Straining',
  buon: 'Sad',
  nam: 'Bright',
  nu: 'Sweet',
  ong: 'Elder M',
  ba: 'Elder F',
  ngau: 'Cool',
};
export const tMat = (id, fallback = '') => (IS_EN ? (MAT_EN[id] ?? fallback ?? id) : (fallback || id));

const EMOTE_EN = {
  'vay-tay': 'Wave',
  cuoi: 'Happy',
  tim: 'Love',
  wow: 'Wow',
  buon: 'Sad',
  'khoe-ca': 'Show Catch',
};
export const tEmote = (id, fallback = '') => (IS_EN ? (EMOTE_EN[id] || fallback || id) : (fallback || id));

const DO_EN = {
  // Hair
  'toc-ngan': 'Short Chestnut',
  'toc-duoi-ngua': 'Side Ponytail',
  'toc-ong-ba': 'Silver Short',
  'toc-bui': 'Dark Bun',
  'toc-bui-bac': 'Silver Bun',
  'toc-no-hong': 'Dark Ponytail',
  'toc-xoan': 'Honey Messy',
  'toc-mai-bang': 'Sleek Bob',
  // Tops
  'ao-luffy': 'Coral Vest',
  'ao-gile-cau': 'Olive Angler Vest',
  'ao-ba-lo-trang': 'Cream T-Shirt',
  'ao-ba-lo-xanh': 'Sky Blue T-Shirt',
  'ao-thun-ca': 'Teal T-Shirt',
  'ao-so-mi-hoa-vang': 'Sunny T-Shirt',
  'ao-kiem-lam': 'Forest Ranger Vest',
  'ao-thun-xam': 'Charcoal T-Shirt',
  'vay-hoa': 'Sky Pinafore Dress',
  'ao-dai-xanh-ngoc': 'Mint Pinafore',
  'vay-yem-hong': 'Peach Pinafore',
  'ao-dai-do': 'Coral Pinafore',
  'ao-ba-ba-tim': 'Lavender Pinafore',
  'ao-thun-tap-de': 'Caramel Apron Dress',
  'ao-khoac-gio': 'Teal Windbreaker',
  'ao-khoac-da-ngoai': 'Sunset Jacket',
  'ao-dong-phuc-xanh': 'Ocean Jacket',
  'ao-so-mi-caro': 'Crimson Jacket',
  'ao-so-mi-hoa-do': 'Coral Windbreaker',
  'ao-khoac-da-nau': 'Leather Jacket',
  'ao-so-mi-trang': 'Sand Cream Jacket',
  'ao-tap-trang': 'Ivory Jacket',
  // Bottoms
  'quan-luffy': 'Cuffed Denim Shorts',
  'quan-dui-xanh': 'Blue Shorts',
  'quan-jean': 'Indigo Shorts',
  'quan-dui-do': 'Coral Shorts',
  'quan-dai-den': 'Charcoal Shorts',
  'quan-tay-xam': 'Slate Shorts',
  'quan-short-kaki': 'Cargo Khaki Shorts',
  'quan-dui-kaki': 'Sand Khaki Shorts',
  'quan-tap-trang': 'Cream Cargo Shorts',
  // Shoes
  'dep-rom-vang': 'Leather Sandals',
  'dep-lao-xanh': 'Teal Sandals',
  'dep-lao-do': 'Coral Sandals',
  'dep-lao-hong': 'Rose Sandals',
  'dep-to-ong': 'Cream Sandals',
  'giay-the-thao': 'Coral Sneakers',
  'giay-da-den': 'Dark Sneakers',
  'giay-vai-den': 'Charcoal Sneakers',
  // Hats
  'mu-rom-luffy': 'Red-Band Straw Hat',
  'mu-rom': 'Green-Band Straw Hat',
  'mu-tai-beo': 'Olive Bucket Hat',
  'mu-luoi-trai-xanh': 'Sky Baseball Cap',
  'mu-luoi-trai-reu': 'Moss Baseball Cap',
  'mu-len': 'Mustard Beanie',
};
export const tDo = (id, fallback = '') => (IS_EN ? (DO_EN[id] || fallback || id) : (fallback || id));

const CAN_EN = {
  'can-tre': {
    ten: 'Bamboo Rod',
    hop: 'All calm waters',
    net: 'Lucky Hook: +4% chance for Rare+ fish',
    netKhoa: '',
    nguon: 'Starter Rod',
  },
  'can-may': {
    ten: 'Spinning Rod',
    hop: 'Deep coast & fast currents',
    net: 'Smooth Drag: Easier reeling against strong fighters',
    netKhoa: '',
    nguon: '5,000 coins',
  },
  'can-nam-cham': {
    ten: 'Magnet Rod',
    hop: 'Treasure & quirky catches',
    net: 'Treasure Pull: Attracts shiny rare relics & rift finds',
    netKhoa: '',
    nguon: '12,000 coins',
  },
  'can-khuong-tu-nha': {
    ten: 'Jade Dragon Rod',
    hop: 'Legendary & Mythic waters',
    net: 'Auto-Hook: Automatically sets the hook the instant a fish bites!',
    netKhoa: '',
    nguon: 'Special Rod',
  },
  'skin-can-neon': {
    ten: 'Neon Wave Skin',
    ghiChu: 'Vibrant cyberpunk pink & cyan cosmetic rod finish',
    nguon: '8,000 coins',
  },
  'skin-can-xuong-kraken': {
    ten: 'Kraken Bone Skin',
    ghiChu: 'Carved bone & purple tentacle cosmetic rod finish',
    nguon: '10,000 coins',
  },
};
export const tCan = (id, field, fallback = '') => (IS_EN ? (CAN_EN[id]?.[field] ?? fallback) : fallback);

const CHISO_EN = {
  'Sức kéo': 'Reel Power',
  'Độ bền': 'Durability',
  'Tầm quăng': 'Cast Range',
  'Độ nhạy': 'Hook Window',
};
export const tChiSo = (ten) => (IS_EN ? (CHISO_EN[ten] || ten) : ten);

const MOI_EN = {
  giun: { ten: 'Earthworms', ghiChu: 'Reliable everyday bait for coastal & river fish.' },
  cam: { ten: 'Golden Bran', ghiChu: 'Sweet aroma that draws Uncommon & schooling fish.' },
  tep: { ten: 'Live Shrimp', ghiChu: 'Top pick for Rare, Epic & big predatory catches.' },
  'banh-mi': { ten: 'Milk Bread', ghiChu: 'Soft fragrant bait loved by Koi & Mythic carp.' },
  dau: { ten: 'Sweet Strawberry', ghiChu: 'Specialty berry bait for cold-water & Rift legends.' },
};
export const tMoi = (id, field, fallback = '') => (IS_EN ? (MOI_EN[id]?.[field] ?? fallback) : fallback);

const VL_EN = {
  'vay-ca': { ten: 'Fish Scale', ghiChu: 'Used to upgrade fishing rods. Earned by releasing fish.' },
  'day-cuoc': { ten: 'Tangled Line', ghiChu: 'Craft material found while fishing.' },
};
export const tVatLieu = (id, field, fallback = '') => (IS_EN ? (VL_EN[id]?.[field] ?? fallback) : fallback);

const THU_EN = {
  'meo-muop': { ten: 'Tabby Cat', moTa: 'Cheerful little tabby that trots beside you and jumps when you catch a fish.' },
  'cho-vang': { ten: 'Golden Pup', moTa: 'Playful puppy that follows your footsteps and digs up extra earthworms.' },
  'vit-con': { ten: 'Sunny Duckling', moTa: 'Waddles happily along the shore and splashes right into the water.' },
  'ga-con': { ten: 'Fluffy Chick', moTa: 'Tiny bouncy companion that pecks around and collects shiny fish scales.' },
};
export const tThu = (id, field, fallback = '') => (IS_EN ? (THU_EN[id]?.[field] ?? fallback) : fallback);

const XE_EN = {
  'xe-dap': { ten: 'Mint Bicycle', moTa: 'Cozy basket bicycle for breezy coastal rides.' },
  'xe-cub': { ten: 'Classic Cub', moTa: 'Retro mint moped built for relaxing village roads.' },
  'xe-dream': { ten: 'Vintage Cruiser', moTa: 'Reliable burgundy commuter bike with classic charm.' },
  'xe-may': { ten: 'Red Scooter', moTa: 'Zippy red-and-cream scooter for exploring the shore.' },
  'xe-air-blade': { ten: 'Sport Scooter', moTa: 'Sharp crimson ride with extra speed on main roads.' },
  'xe-sh': { ten: 'City Scooter', moTa: 'Sleek charcoal cruiser for smooth island touring.' },
  vf3: { ten: 'Mini EV', moTa: 'Compact olive-green electric car with cozy style.' },
  'sieu-xe': { ten: 'Amber Supercar', moTa: 'Blazing fast sports coupe for maximum cruising speed.' },
};
export const tXe = (id, field, fallback = '') => (IS_EN ? (XE_EN[id]?.[field] ?? fallback) : fallback);

// Curated English names, flavor text, behavior & habitats for all 32 demo species + fallback formatter for any other species.
const CA_EN = {
  // Sunny Beach pool
  'ca-bong-cat': {
    ten: 'Sand Goby',
    noi: 'Sunny Beach Shallows',
    hanhVi: 'Gentle nibbles, easy to reel in.',
    meme: 'Lounging on golden sand like it booked a five-star beach resort.',
    goiY: 'Found in the bright sandy shallows of Sunny Beach.',
  },
  'ca-bay-mau': {
    ten: 'Rainbow Guppy',
    noi: 'Sunny Beach Cove',
    hanhVi: 'Quick light darts, gentle pull.',
    meme: 'Small enough for a teacup, dressed like it owns the runway.',
    goiY: 'Swims near calm shorelines at Sunny Beach.',
  },
  'ca-linh': {
    ten: 'Silver Minnow',
    noi: 'Sunny Beach',
    hanhVi: 'Nibbles briskly in lively schools.',
    meme: 'Never travels alone — if you see one, twenty friends are watching.',
    goiY: 'Common catch anywhere along Sunny Beach.',
  },
  'ca-thoi-loi': {
    ten: 'Sprinter Mudskipper',
    noi: 'Sunny Beach Tide',
    hanhVi: 'Bouncy little tugs with sudden hops.',
    meme: 'Skipped fin day, never skipped leg day.',
    goiY: 'Hangs out right along the wet tide line at Sunny Beach.',
  },
  'ba-khia': {
    ten: 'Coral Fiddler Crab',
    noi: 'Sunny Beach Rocks',
    hanhVi: 'Steady sideways scuttle on the line.',
    meme: 'Waves one giant claw like it is directing beach traffic.',
    goiY: 'Pinches bait near coastal rocks at Sunny Beach.',
  },
  'tep-phat-sang': {
    ten: 'Starlight Shrimp',
    noi: 'Sunny Beach Rift',
    hanhVi: 'Swift glowing zigzags.',
    meme: 'No flashlight needed — this little rift critter brings its own glow.',
    goiY: 'A glowing rift critter shimmering in Sunny Beach waters.',
  },
  'ca-tai-tuong': {
    ten: 'Giant Gourami',
    noi: 'Sunny Beach Pier',
    hanhVi: 'Heavy steady pull with calm pauses.',
    meme: 'Big name, big appetite, still falls for a tiny worm.',
    goiY: 'Cruises deeper water near the wooden pier.',
  },
  'ca-noc': {
    ten: 'Pufferfish',
    noi: 'Sunny Beach Reef',
    hanhVi: 'Puffs up mid-reel for sudden bursts of drag!',
    meme: 'Gets mildly inconvenienced and immediately turns into a spiky beach ball.',
    goiY: 'Try Golden Bran or Live Shrimp near the reef.',
  },
  'tom-cang-xanh': {
    ten: 'Titan Blue Prawn',
    noi: 'Sunny Beach Reef',
    hanhVi: 'Strong rhythmic tail-snaps.',
    meme: 'Flexes its bright blue claws before even biting the hook.',
    goiY: 'Loves Live Shrimp in deeper Sunny Beach waters.',
  },
  'cua-da-mat-sao': {
    ten: 'Star-Eye Rock Crab',
    noi: 'Sunny Beach Reef',
    hanhVi: 'Stubborn clenching pulls — watch line tension!',
    meme: 'Has literal stars in its eyes and zero plans to let go of your hook.',
    goiY: 'Rare rift crab lurking by the rocky coast.',
  },
  'bach-tuoc-con': {
    ten: 'Baby Rift Octopus',
    noi: 'Aqua Rift Current',
    hanhVi: 'Tricky bursts of ink-jet speed!',
    meme: 'Eight arms, zero chill, and way too curious about shiny bobbers.',
    goiY: 'Epic rift creature — use Live Shrimp or Milk Bread!',
  },
  'ca-chep-hoa-rong': {
    ten: 'Dragon-Scale Carp',
    noi: 'Aqua Rift Deep',
    hanhVi: 'Fierce golden surges — release when tension turns red!',
    meme: 'Halfway through leaping the mythic waterfall and stopped for a snack.',
    goiY: 'Legendary rift catch — a Perfect Cast boosts your odds!',
  },
  'thuong-luong-con': {
    ten: 'Baby Sea Serpent',
    noi: 'Aqua Rift Abyss',
    hanhVi: 'Relentless mythic thrashing — master the tension bar!',
    meme: 'Looks fierce, secretly just wants someone to admire its whiskers.',
    goiY: 'Mythic rift legend of Sunny Beach. Bring a strong rod!',
  },
  'ca-duoi-nuoc-ngot': {
    ten: 'Giant Manta Ray',
    noi: 'Sunny Beach Deep',
    hanhVi: 'Massive gliding dives that test your rod durability.',
    meme: 'Glides like an underwater magic carpet — heavy as a sofa.',
    goiY: 'Mythic deep-water giant. Spinning Rod recommended!',
  },
  'trai-dua': {
    ten: 'Drifting Coconut',
    noi: 'Sunny Beach',
    hanhVi: 'Bobs calmly like a floating treasure.',
    meme: 'Free tropical refreshment — no straw included.',
    goiY: 'Occasionally drifts onto hooks at Sunny Beach.',
  },
  'dien-thoai-vang': {
    ten: 'Golden Brick Phone',
    noi: 'Sunny Beach',
    hanhVi: 'Dead weight, indestructible.',
    meme: 'Dropped overboard years ago — still has 94% battery left.',
    goiY: 'A shiny quirky relic washed into the cove.',
  },
  // Watermill Village pool
  'ca-long-tong': {
    ten: 'Brook Minnow',
    noi: 'Watermill Stream',
    hanhVi: 'Quick playful nibbles.',
    meme: 'Tiny, fast, and always first in line for breakfast.',
    goiY: 'Swims everywhere in Watermill Village streams.',
  },
  'cua-cang-may-xuc': {
    ten: 'Excavator Crab',
    noi: 'Watermill Creek',
    hanhVi: 'Clunky heavy tugs.',
    meme: 'Certified to dig riverbanks without a permit.',
    goiY: 'Common quirky rift crab in Watermill Village.',
  },
  'ech-ca-si': {
    ten: 'Opera Frog',
    noi: 'Watermill Pond',
    hanhVi: 'Bouncy rhythmic tugs.',
    meme: 'Never leaves home without its microphone and a dramatic solo.',
    goiY: 'Sings along the grassy ponds of Watermill Village.',
  },
  'ca-ro-dong': {
    ten: 'Meadow Perch',
    noi: 'Watermill Stream',
    hanhVi: 'Lively darting pulls.',
    meme: 'Spiky fins, cozy smile, classic countryside catch.',
    goiY: 'Found all along the sunlit village stream.',
  },
  'ca-chep': {
    ten: 'Golden Carp',
    noi: 'Watermill Millpond',
    hanhVi: 'Smooth strong pulls.',
    meme: 'A prized village classic — fetches double coins everywhere!',
    goiY: 'Loves Golden Bran and Milk Bread in the millpond.',
  },
  'ca-loc': {
    ten: 'River Snakehead',
    noi: 'Watermill Creek',
    hanhVi: 'Sudden ambush strikes!',
    meme: 'Waits motionless in the weeds like an underwater ninja.',
    goiY: 'Strikes boldly near reeds and bridge pillars.',
  },
  'ca-lia-thia': {
    ten: 'Champion Betta',
    noi: 'Watermill Lotus Pond',
    hanhVi: 'Feisty rapid dashes.',
    meme: 'Tiny fish with main-character energy and boxing gloves.',
    goiY: 'Spotted in calm sunlit pockets of Watermill Village.',
  },
  'rua-tai-do': {
    ten: 'Stubborn Red-Eared Turtle',
    noi: 'Watermill Pond',
    hanhVi: 'Slow immovable anchor.',
    meme: 'Refuses to hurry for anyone, including your fishing line.',
    goiY: 'Sunbathes near the millpond banks.',
  },
  'ca-koi': {
    ten: 'Royal Koi',
    noi: 'Watermill Bridge',
    hanhVi: 'Graceful wide sweeps.',
    meme: 'Wears shimmering gold scales like it owns the entire village.',
    goiY: 'Rare beauty — try Milk Bread near the wooden bridge.',
  },
  'ca-hoi-van': {
    ten: 'Rainbow Trout',
    noi: 'Watermill Waterfall',
    hanhVi: 'Energetic leaps and strong bursts!',
    meme: 'Swims upstream purely for the cardio.',
    goiY: 'Loves cool rushing water below the waterfall.',
  },
  'ca-lang': {
    ten: 'Redtail Catfish',
    noi: 'Watermill Deep Pool',
    hanhVi: 'Deep powerful bottom pulls.',
    meme: 'Whiskers longer than most fishing rods.',
    goiY: 'Hides in deep cool pools of Watermill Village.',
  },
  'ca-ho': {
    ten: 'Giant Barb',
    noi: 'Watermill Lake',
    hanhVi: 'Heavy surging stamina test!',
    meme: 'So round and colossal it barely fits on a souvenir postcard.',
    goiY: 'Epic river giant — bring a Spinning Rod!',
  },
  'ca-tam': {
    ten: 'Ancient Sturgeon',
    noi: 'Watermill Waterfall',
    hanhVi: 'Armored unstoppable runs.',
    meme: 'Been swimming since dinosaurs roamed and still unimpressed.',
    goiY: 'Epic cold-water titan — Sweet Strawberry bait works wonders!',
  },
  'than-thac-bac': {
    ten: 'Silver Falls Spirit',
    noi: 'Watermill Rift Falls',
    hanhVi: 'Radiant surges that push your rod to the limit!',
    meme: 'Born from waterfall mist and moonlight — sparkles even in a bucket.',
    goiY: 'Legendary rift guardian of Watermill Village.',
  },
  'rong-may-suoi': {
    ten: 'Cloudstream Dragon',
    noi: 'Watermill Rift',
    hanhVi: 'Mythic tempest pulls — release the instant tension turns red!',
    meme: 'Drifts down from mountain clouds whenever someone casts a Perfect Cast.',
    goiY: 'Mythic jewel of Watermill Village!',
  },
  'ung-cao-su': {
    ten: 'Lonely Rain Boot',
    noi: 'Watermill Stream',
    hanhVi: 'Soggy wobble.',
    meme: 'Left boot only — the right boot is still on vacation.',
    goiY: 'Quirky riverside junk catch.',
  },
};

const titleCaseId = (id) => String(id || '').split('-').map((w) => (w ? w[0].toUpperCase() + w.slice(1) : '')).join(' ');
export const tCa = (id, field, fallback = '') => {
  if (!IS_EN) return fallback;
  const e = CA_EN[id];
  if (e && e[field] != null) return e[field];
  if (field === 'ten') return titleCaseId(id);
  if (field === 'noi') return 'Coastal Waters';
  if (field === 'hanhVi') return 'Lively swimmer with playful tugs.';
  if (field === 'meme') return 'A charming catch from the Aqua Rift waters!';
  if (field === 'goiY') return 'Keep casting in these waters to discover it!';
  return fallback;
};
