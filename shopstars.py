import asyncio
import hashlib
import logging
import random
from datetime import datetime
import aiosqlite
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, PreCheckoutQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, LabeledPrice

# ---------- КОНФИГ ----------
API_TOKEN = "8226041722:AAEzmEfnLaJWHQ0Tkia72pTBYAaaHMEc6UQ"
ADMIN_ID = [8950790565, 7774684451, 8198455481]
GIFT_OWNER_ID = 7774684451
DB_PATH = "botdonate10.db"

PAYMENT_DETAILS = {
    "telcell": "Telcell ID / Հեռախոսահամար՝ +374 91 021120",
    "card": "Քարտի համար՝4374 6901 0076 5120\nՍտացող՝ \"L.B.\"",
}
AMD_PRICES = {
    "Թույլ": 1000,
    "Միջին": 2000,
    "VIP": 3000
}
STAR_RATE_AMD = 10  # 1 աստղ = 10 դրամ

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

user_states = {}
user_brands = {}
user_deposits = {}
user_pending_cfg = {}   # {user_id: {"service_name": str, "status_level": str}}
user_receipt_ctx = {}   # {user_id: {...}}
pending_receipts = {}   # {receipt_id: {...}}

nazad = "5314444424418192113"
about = "5334544901428229844"
spisok = "5366574705937499149"
patm = "5262838597060422237"
b = "5224257782013769471"
pop = "6278323815369937397"
prov = "5438532996036571707"
buy = "5321344937919260235"
nastr = "6084468095643027253"
shop = "6298804341151107148"
donat = "5471952986970267163"
roz = "5449800250032143374"
chroz = "5443038326535759644"
otziv = "5467538555158943525"
hast = "5206607081334906820"
chex = "5210952531676504517"

# ---------- СПИСОК БРЕНДОВ ----------
BRANDS = ["Samsung", "iPhone", "Redmi", "ZTE", "OPPO", "OnePlus", "Realme", "Huawei", "Honor", "Tecno"]

# ---------- СПИСКИ МОДЕЛЕЙ ----------
MODELS = {
    "Samsung": [
        "Galaxy A15", "Galaxy A25", "Galaxy A35", "Galaxy A55",
        "Galaxy A54", "Galaxy A53", "Galaxy A34", "Galaxy A33",
        "Galaxy A14", "Galaxy A13", "Galaxy A12", "Galaxy A11",
        "Galaxy M14", "Galaxy M13", "Galaxy M12", "Galaxy M33", "Galaxy M23",
        "Galaxy S24 Ultra", "Galaxy S24", "Galaxy S23 Ultra", "Galaxy S23",
        "Galaxy S22 Ultra", "Galaxy Z Flip5", "Galaxy Z Fold5", "Galaxy Z Flip4"
    ],
    "iPhone": [
        "iPhone 16 Pro Max", "iPhone 16 Pro", "iPhone 16",
        "iPhone 15 Pro Max", "iPhone 15 Pro", "iPhone 15",
        "iPhone 14 Pro Max", "iPhone 14 Pro", "iPhone 14",
        "iPhone 13 Pro Max", "iPhone 13 Pro", "iPhone 13",
        "iPhone 12 Pro Max", "iPhone 12 Pro", "iPhone 12",
        "iPhone 11 Pro Max", "iPhone 11 Pro", "iPhone 11",
        "iPhone SE 2022", "iPhone SE 2020", "iPhone XR",
        "iPhone XS Max", "iPhone XS", "iPhone X", "iPhone 8 Plus"
    ],
    "Redmi": [
        "Redmi Note 13 Pro+", "Redmi Note 13 Pro", "Redmi Note 13",
        "Redmi Note 12 Pro+", "Redmi Note 12 Pro", "Redmi Note 12",
        "Redmi Note 11 Pro+", "Redmi Note 11 Pro", "Redmi Note 11",
        "Redmi Note 10 Pro", "Redmi Note 10", "Redmi Note 9 Pro", "Redmi Note 9",
        "Redmi Note 8 Pro", "Redmi Note 8", "Redmi Note 7 Pro", "Redmi Note 7",
        "Redmi 13C", "Redmi 12C", "Redmi 10C", "Redmi 9C",
        "Redmi 8A", "Redmi 7A", "Redmi K70 Pro", "Redmi K60 Pro"
    ],
    "ZTE": [
        "ZTE Nubia Red Magic 9 Pro", "ZTE Nubia Red Magic 9",
        "ZTE Nubia Red Magic 8 Pro", "ZTE Nubia Red Magic 8",
        "ZTE Nubia Z70 Ultra", "ZTE Nubia Z60 Ultra", "ZTE Nubia Z50 Ultra",
        "ZTE Nubia Z40 Pro", "ZTE Axon 50 Ultra", "ZTE Axon 40 Ultra",
        "ZTE Axon 30 Ultra", "ZTE Axon 20", "ZTE Blade V70", "ZTE Blade V60",
        "ZTE Blade V50", "ZTE Blade V40", "ZTE Blade V30", "ZTE Blade A73",
        "ZTE Blade A72", "ZTE Blade A71", "ZTE Blade A51", "ZTE Blade A31",
        "ZTE Blade A21", "ZTE Blade A11", "ZTE Blade A7"
    ],
    "OPPO": [
        "Oppo Find X7 Ultra", "Oppo Find X7 Pro", "Oppo Find X6 Pro", "Oppo Find X6",
        "Oppo Find N3 Flip", "Oppo Find N3", "Oppo Reno 12 Pro", "Oppo Reno 12",
        "Oppo Reno 11 Pro", "Oppo Reno 11", "Oppo Reno 10 Pro+", "Oppo Reno 10 Pro",
        "Oppo Reno 10", "Oppo Reno 9 Pro", "Oppo Reno 9", "Oppo Reno 8 Pro",
        "Oppo Reno 8", "Oppo Reno 7 Pro", "Oppo Reno 7", "Oppo Reno 6 Pro",
        "Oppo Reno 6", "Oppo A98", "Oppo A78", "Oppo A58", "Oppo A38"
    ],
    "OnePlus": [
        "OnePlus 12", "OnePlus 12R", "OnePlus 11", "OnePlus 11R",
        "OnePlus 10 Pro", "OnePlus 10T", "OnePlus 10R", "OnePlus 9 Pro",
        "OnePlus 9", "OnePlus 9R", "OnePlus 8 Pro", "OnePlus 8T", "OnePlus 8",
        "OnePlus 7 Pro", "OnePlus 7T", "OnePlus 7", "OnePlus 6T", "OnePlus 6",
        "OnePlus Nord 3", "OnePlus Nord 2T", "OnePlus Nord 2",
        "OnePlus Nord CE 3", "OnePlus Nord CE 2", "OnePlus Nord CE",
        "OnePlus Open"
    ],
    "Realme": [
        "Realme GT 7 Pro", "Realme GT 7", "Realme GT 6 Pro", "Realme GT 6",
        "Realme GT Neo 6", "Realme GT Neo 5", "Realme GT Neo 3", "Realme GT Neo 2",
        "Realme GT Master Edition", "Realme 12 Pro+", "Realme 12 Pro", "Realme 12",
        "Realme 11 Pro+", "Realme 11 Pro", "Realme 11", "Realme 10 Pro+",
        "Realme 10 Pro", "Realme 10", "Realme 9 Pro+", "Realme 9 Pro", "Realme 9",
        "Realme C55", "Realme C53", "Realme C33", "Realme Narzo 60 Pro"
    ],
    "Huawei": [
        "Huawei Pura 70 Ultra", "Huawei Pura 70 Pro", "Huawei Pura 70",
        "Huawei P60 Pro", "Huawei P60", "Huawei P50 Pro", "Huawei P50",
        "Huawei Mate 60 Pro+", "Huawei Mate 60 Pro", "Huawei Mate 60",
        "Huawei Mate 50 Pro", "Huawei Mate 50", "Huawei Mate 40 Pro", "Huawei Mate 40",
        "Huawei Mate X5", "Huawei Mate X3", "Huawei Mate X2", "Huawei nova 12 Pro",
        "Huawei nova 12", "Huawei nova 11 Pro", "Huawei nova 11", "Huawei nova 10 Pro",
        "Huawei nova 10", "Huawei Y9a", "Huawei Y7a"
    ],
    "Honor": [
        "Honor Magic6 Pro", "Honor Magic6", "Honor Magic6 Lite",
        "Honor Magic5 Pro", "Honor Magic5", "Honor Magic5 Lite",
        "Honor Magic4 Pro", "Honor Magic4", "Honor Magic4 Lite",
        "Honor Magic3 Pro", "Honor Magic3", "Honor Magic3 Lite",
        "Honor 100 Pro", "Honor 100", "Honor 90 Pro", "Honor 90",
        "Honor 80 Pro", "Honor 80", "Honor 70 Pro", "Honor 70",
        "Honor X50", "Honor X40", "Honor X30", "Honor Play 40",
        "Honor Play 30"
    ],
    "Tecno": [
        "Tecno Phantom V Fold", "Tecno Phantom X2 Pro", "Tecno Camon 30 Premier",
        "Tecno Camon 20 Pro", "Tecno Pova 6 Pro", "Tecno Pova 5 Pro",
        "Tecno Spark 20 Pro+", "Tecno Spark 20", "Tecno Spark 10 Pro", "Tecno Pop 8"
    ]
}

# ---------- БАЗА ДАННЫХ ----------
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance INTEGER DEFAULT 0,
            card_balance INTEGER DEFAULT 0,
            telcell_balance INTEGER DEFAULT 0
        )""")
        async with db.execute("PRAGMA table_info(users)") as cur:
            cols = [row[1] for row in await cur.fetchall()]
        if "card_balance" not in cols:
            await db.execute("ALTER TABLE users ADD COLUMN card_balance INTEGER DEFAULT 0")
        if "telcell_balance" not in cols:
            await db.execute("ALTER TABLE users ADD COLUMN telcell_balance INTEGER DEFAULT 0")

        await db.execute("""CREATE TABLE IF NOT EXISTS processed_gifts (
            gift_key TEXT PRIMARY KEY,
            user_id INTEGER,
            stars INTEGER,
            created_at TEXT
        )""")
        await db.execute("""CREATE TABLE IF NOT EXISTS balance_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            tx_type TEXT,
            amount INTEGER,
            partner_desc TEXT,
            created_at TEXT
        )""")
        await db.execute("""CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            service_name TEXT,
            stars_spent INTEGER,
            status TEXT,
            service_status TEXT,
            created_at TEXT
        )""")
        await db.execute("""CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            price INTEGER,
            service_status TEXT DEFAULT 'Թույլ'
        )""")
        await db.commit()

# ---------- УТИЛИТЫ ----------
async def safe_answer(callback: CallbackQuery, text: str | None = None, show_alert: bool = False):
    try:
        await callback.answer(text=text, show_alert=show_alert)
    except Exception:
        pass

def _model_seed(service_name: str, status_level: str) -> int:
    key = f"{service_name.strip().lower()}::{status_level.strip().lower()}".encode("utf-8")
    digest = hashlib.md5(key).hexdigest()
    return int(digest[:8], 16)

def _pick_in_range(seed: int, salt: int, low: int, high: int) -> int:
    if high <= low:
        return low
    mixed = (seed ^ (salt * 2654435761)) & 0xFFFFFFFF
    return low + (mixed % (high - low + 1))

def _calc_model_offset(service_name: str) -> int:
    clean = service_name.strip().lower()
    char_sum = sum(ord(ch) * (idx + 1) for idx, ch in enumerate(clean))
    # Հստակ թվաբանական կշիռ (-10-ից +10)՝ առանց random-ի և hash-ի
    return (char_sum % 21) - 10

def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))

def generate_config_text(service_name: str, status_level: str, footer_note: str) -> str:
    offset = _calc_model_offset(service_name)

    tier_base = {
        "Թույլ": {
            "abzor": 148,
            "kolim": 142,
            "x2": 138,
            "x4": 132,
            "sniper": 115,
            "achq": 144,
            "knopka": 45,
            "dpi": 460,
        },
        "Միջին": {
            "abzor": 172,
            "kolim": 166,
            "x2": 162,
            "x4": 156,
            "sniper": 138,
            "achq": 168,
            "knopka": 52,
            "dpi": 560,
        },
        "VIP": {
            "abzor": 192,
            "kolim": 186,
            "x2": 182,
            "x4": 176,
            "sniper": 158,
            "achq": 190,
            "knopka": 58,
            "dpi": 660,
        },
    }

    base = tier_base.get(status_level, tier_base["Թույլ"])

    abzor = _clamp(base["abzor"] + offset, 100, 200)
    kolim = _clamp(base["kolim"] + offset, 100, 200)
    x2 = _clamp(base["x2"] + (offset // 2), 100, 200)
    x4 = _clamp(base["x4"] + (offset // 2), 100, 200)
    sniper = _clamp(base["sniper"] + (offset // 2), 100, 200)
    achq = _clamp(base["achq"] + offset, 100, 200)
    knopka = _clamp(base["knopka"] + (offset // 3), 37, 62)

    is_iphone = "iphone" in service_name.lower()
    dpi = None if is_iphone else _clamp(base["dpi"] + (offset * 5), 400, 720)

    return (
        f"<tg-emoji emoji-id='5325903646272002998'>📱</tg-emoji> {service_name}\n"
        f"Նաստր: {status_level}\n\n"
        f"Обзор: {abzor}\n"
        f"Коллиматор: {kolim}\n"
        f"2x Прицел: {x2}\n"
        f"4x Прицел: {x4}\n"
        f"Снайперский Прицел: {sniper}\n"
        f"Свободный Обзор: {achq}\n\n"
        f"Кнопка: {knopka}\n"
        f"DPI: {dpi if dpi is not None else 'iPhone (չկա dpi)'}\n\n"
        f"{footer_note}"
    )

def format_user_balance_text(stars_balance: int, card_amd: int, telcell_amd: int) -> str:
    return (
        f"<tg-emoji emoji-id='5224257782013769471'>💰</tg-emoji> <b>Ձեր բալանսը`</b>\n"
        f"Քարտ՝ {card_amd} դրամ\n"
        f"Telcell՝ {telcell_amd} դրամ\n"
        f"Աստղեր՝ {stars_balance} <tg-emoji emoji-id='5954135079662916434'>⭐️</tg-emoji>"
    )

def gift_key(g: dict) -> str:
    sender = (g.get("sender_user") or {}).get("id", 0)
    gift_id = (g.get("gift") or {}).get("id", "")
    return f"{sender}:{gift_id}:{g.get('send_date', 0)}"

async def collect_owner_gifts() -> list:
    return []

async def check_gift_donation(user_id: int) -> dict:
    res = {"credited": 0, "stars": 0, "unique": 0}
    gifts = await collect_owner_gifts()
    for g in gifts:
        if (g.get("sender_user") or {}).get("id") != user_id:
            continue
        if g.get("type") != "regular":
            res["unique"] += 1
            continue
        key = gift_key(g)
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT 1 FROM processed_gifts WHERE gift_key = ?", (key,)) as cur:
                if await cur.fetchone():
                    continue
            stars = int((g.get("gift") or {}).get("star_count") or 0)
            if stars <= 0:
                continue
            await db.execute(
                "INSERT INTO processed_gifts (gift_key, user_id, stars, created_at) VALUES (?,?,?,?)",
                (key, user_id, stars, datetime.now().isoformat())
            )
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (stars, user_id))
            await db.execute(
                "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
                (user_id, "Դոնատ նվերներով", stars, f"{stars} աստղ", datetime.now().isoformat())
            )
            await db.commit()
            res["credited"] += stars
            res["stars"] += stars
    return res

def channels_kb():
    return ReplyKeyboardMarkup(
        resize_keyboard=True,
        keyboard=[
            [KeyboardButton(text="Ալիք` Aleksanyan FF Shop", style="primary", icon_custom_emoji_id=shop),
             KeyboardButton(text="Ալիք` Aleksanyan DONAT", style="primary", icon_custom_emoji_id=donat)],
            [KeyboardButton(text="Ալիք` Aleksanyan Розыгрыш", style="primary", icon_custom_emoji_id=roz),
             KeyboardButton(text="Չատ` Чат Aleksanyan FF Shop", style="primary", icon_custom_emoji_id=chroz)],
            [KeyboardButton(text="Ալիք` отзывы Aleksanyan FF SHOP", style="primary", icon_custom_emoji_id=otziv)]
        ]
    )

# ---------- ЛОГИКА ПОКУПКИ ----------
async def try_purchase_service(user_id: int, service_name: str, service_status: str = "Թույլ") -> dict:
    status_prices = {"Թույլ": 150, "Միջին": 200, "VIP": 250}
    price = status_prices.get(service_status, 150)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO users (user_id, balance) VALUES (?, 0)", (user_id,))
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)) as cur:
            row = await cur.fetchone()
        balance = row[0] if row else 0

        if balance >= price:
            await db.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (price, user_id))
            await db.execute(
                "INSERT INTO purchases (user_id, service_name, stars_spent, status, service_status, created_at) VALUES (?,?,?,?,?,?)",
                (user_id, service_name, price, "Հաջողված", service_status, datetime.now().isoformat())
            )
            await db.commit()
            return {"status": "success", "service": service_name, "status_level": service_status}
        else:
            return {"status": "pending", "needed": price - balance, "status_level": service_status}

async def add_all_services():
    async with aiosqlite.connect(DB_PATH) as db:
        for brand, models in MODELS.items():
            for model in models:
                service_name = f"{brand} {model}"
                await db.execute(
                    "INSERT OR IGNORE INTO services (name, price) VALUES (?, ?)",
                    (service_name, 150)
                )
        await db.commit()

# ---------- МЕНЮ ----------
def main_menu_kb():
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="Ցուցակ", callback_data="buy_service", style="success", icon_custom_emoji_id=spisok)
    )
    kb.row(
        InlineKeyboardButton(text="Բալանս", callback_data="check_balance", style="success", icon_custom_emoji_id=b),
        InlineKeyboardButton(text="Պատմություն", callback_data="history_menu", style="danger", icon_custom_emoji_id=patm)
    )
    kb.row(InlineKeyboardButton(text="Մեր մասին", callback_data="about", style="primary", icon_custom_emoji_id=about))
    return kb.as_markup()

@router.message(F.text == "/start")
async def start_cmd(message: Message):
    clean_username = message.from_user.username.lower() if message.from_user.username else None
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?,?)",
            (message.from_user.id, clean_username)
        )
        if clean_username:
            await db.execute(
                "UPDATE users SET username = ? WHERE user_id = ?",
                (clean_username, message.from_user.id)
            )
        await db.commit()
    await message.answer("<tg-emoji emoji-id='5217822164362739968'>👑</tg-emoji> Բարի գալուստ, ընտրի՜ր։", reply_markup=main_menu_kb(), parse_mode="html")

# ---------- КОМАНДА /addb ----------
@router.message(F.text.startswith("/addb"))
async def add_balance_cmd(message: Message):
    if message.from_user.id not in ADMIN_ID:
        await message.answer("⛔️ Չկա իրավունք։")
        return

    try:
        _, data = message.text.split(" ", 1)
        user_id_str, amount_str = data.split(";")
        user_id = int(user_id_str.strip())
        amount = int(amount_str.strip())
    except Exception:
        await message.answer("⚠️ Օրինակ` /addb user_id;amount")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)) as cur:
            row = await cur.fetchone()

        if not row:
            await message.answer(f"❗ {user_id} չկա։")
            return

        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        await db.commit()

    await message.answer(f"✅ {user_id} + {amount}:")

# ---------- КОМАНДА /addstars @username|id amount ----------
@router.message(F.text.startswith("/addstars"))
async def add_stars_cmd(message: Message):
    if message.from_user.id not in ADMIN_ID:
        await message.answer("⛔️ Չկա իրավունք։")
        return

    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("⚠️ Օրինակ՝ /addstars @Edo_Hakobyan 100 կամ /addstars 7774684451 100")
        return

    target_raw, amount_raw = parts[1].strip(), parts[2].strip()
    try:
        amount = int(amount_raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❗ Քանակը պետք է լինի դրական ամբողջ թիվ, օրինակ՝ 100։")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        if target_raw.isdigit():
            target_user_id = int(target_raw)
            async with db.execute("SELECT user_id, username FROM users WHERE user_id = ?", (target_user_id,)) as cur:
                row = await cur.fetchone()
            if not row:
                await db.execute(
                    "INSERT INTO users (user_id, username, balance) VALUES (?, NULL, 0)",
                    (target_user_id,)
                )
        else:
            clean_username = target_raw.lstrip("@").lower()
            if not clean_username:
                await message.answer("❗ Սխալ @username կամ ID։")
                return
            async with db.execute("SELECT user_id FROM users WHERE LOWER(username) = ?", (clean_username,)) as cur:
                row = await cur.fetchone()
            if not row:
                await message.answer(f"❗ @{clean_username} օգտատերը բազայում չի գտնվել (պետք է բոտում /start արած լինի կամ օգտագործվի ID-ն)։")
                return
            target_user_id = row[0]

        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, target_user_id)
        )
        await db.execute(
            "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
            (target_user_id, "Ադմինի լիցքավորում", amount, f"Admin {message.from_user.id}", datetime.now().isoformat())
        )
        await db.commit()

    await message.answer(f"✅ {target_raw} (ID: {target_user_id}) օգտատիրոջ բալանսին ավելացավ +{amount} ⭐️")

# ---------- ТЕСТОВАЯ КОМАНДА /teststars ----------
@router.message(F.text.startswith("/teststars"))
async def test_stars_cmd(message: Message):
    if message.from_user.id not in ADMIN_ID:
        await message.answer("⛔️ Չկա իրավունք։")
        return

    parts = message.text.split()
    amount = 500
    if len(parts) > 1:
        try:
            amount = int(parts[1])
            if amount <= 0:
                raise ValueError
        except ValueError:
            await message.answer("❗ Գրեք դրական թիվ, օրինակ՝ /teststars 500")
            return

    user_id = message.from_user.id
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, balance) VALUES (?, ?, 0)",
            (user_id, message.from_user.username.lower() if message.from_user.username else None)
        )
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id)
        )
        await db.execute(
            "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
            (user_id, "Փորձնական աստղեր", amount, "Test", datetime.now().isoformat())
        )
        await db.commit()

    await message.answer(f"✅ Փորձնական բալանսին ավելացավ +{amount} ⭐️")

# ---------- ABOUT ----------
@router.callback_query(F.data == "about")
async def about_info(callback: CallbackQuery):
    await callback.message.answer(
        "Ընտրիր ներքևում`",
        reply_markup=channels_kb(),
        parse_mode="html"
    )
    await safe_answer(callback)

# ---------- КАНАЛЫ ----------
channel_map = {
    "Ալիք` Aleksanyan FF Shop": {
        "url": "https://t.me/Aleksanyanffshop",
        "photo": "https://imgur.com/a/2shllGI"
    },
    "Ալիք` Aleksanyan DONAT": {
        "url": "https://t.me/AleksanyanDONAT",
        "photo": "https://imgur.com/a/e1OJrgv"
    },
    "Ալիք` Aleksanyan Розыгрыш": {
        "url": "https://t.me/AleksanyanNverner",
        "photo": "https://imgur.com/a/PAmYARn"
    },
    "Չատ` Чат Aleksanyan FF Shop": {
        "url": "https://t.me/AleksanyanChat",
        "photo": "https://imgur.com/a/2shllGI"
    },
    "Ալիք` отзывы Aleksanyan FF SHOP": {
        "url": "https://t.me/Aleksanyanffshopp",
        "photo": "https://imgur.com/a/n06xwWS"
    }
}

@router.message(F.text.in_(channel_map.keys()))
async def channel_info(message: Message):
    data = channel_map.get(message.text)
    if not data:
        await message.answer("❗️ Канал не найден")
        return

    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="Տեսնել", url=data["url"], style="success"))
    kb.row(
        InlineKeyboardButton(
            text="Հետ",
            callback_data="main_menu",
            style="primary",
            icon_custom_emoji_id=nazad
        )
    )

    await message.answer_photo(photo=data["photo"], reply_markup=kb.as_markup())

# ---------- ИСТОРИЯ ----------
@router.callback_query(F.data == "history_menu")
async def history_menu(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="Լիցքավորումներ", callback_data="history_deposits", style="success", icon_custom_emoji_id=pop),
        InlineKeyboardButton(text="Գնումներ", callback_data="history_purchases", style="danger", icon_custom_emoji_id=b)
    )
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="main_menu", style="primary", icon_custom_emoji_id=nazad))
    await callback.message.edit_text("Պատմություն", reply_markup=kb.as_markup())
    await safe_answer(callback)

@router.callback_query(F.data == "history_deposits")
async def history_deposits(callback: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT tx_type, amount, partner_desc, created_at FROM balance_history WHERE user_id = ? ORDER BY id DESC LIMIT 10",
            (callback.from_user.id,)
        ) as cur:
            history = await cur.fetchall()
    if not history:
        await callback.message.edit_text("❗️ Լիցքավորումներ չկան։")
    else:
        lines = ["<tg-emoji emoji-id='5224257782013769471'>💰</tg-emoji> <b>Լիցքավորումներ`</b>"]
        for tx_type, amount, desc, created_at in history:
            lines.append(f"{created_at} | {tx_type} | +{amount} | {desc}")
        await callback.message.edit_text("\n".join(lines), parse_mode="HTML")
    await safe_answer(callback)

@router.callback_query(F.data == "history_purchases")
async def history_purchases(callback: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT service_name, stars_spent, status, service_status, created_at FROM purchases WHERE user_id = ? ORDER BY id DESC LIMIT 10",
            (callback.from_user.id,)
        ) as cur:
            purchases = await cur.fetchall()

    if not purchases:
        await callback.message.edit_text("❗️Գնումներ չկան։")
    else:
        lines = ["<tg-emoji emoji-id='5359681227592854334'>❤️</tg-emoji> <b>Գնումներ`</b>"]
        for name, spent, status, service_status, created_at in purchases:
            try:
                dt = datetime.fromisoformat(created_at)
                formatted_date = dt.strftime("%H:%M:%S, %d.%m.%y")
            except Exception:
                formatted_date = created_at
            lines.append(f"{formatted_date} | {name} | -{spent} | {service_status} | {status}")
        await callback.message.edit_text("\n".join(lines), parse_mode="HTML")

    await safe_answer(callback)

# ---------- ДОНАТ ПОДАРКОМ ----------
@router.callback_query(F.data == "donate_gift")
async def donate_gift_menu(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="Ես ուղարկել եմ", callback_data="gift_check"))
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="main_menu", style="primary", icon_custom_emoji_id=nazad))
    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5954135079662916434'>⭐️</tg-emoji> Դոնատ նվերով\n\n"
        f"1. Ուղարկիր նվեր <a href='tg://user?id={GIFT_OWNER_ID}'>վաճառողին</a>.\n"
        f"2. Սեղմիր «Ես ուղարկել եմ»:",
        reply_markup=kb.as_markup(), parse_mode="HTML"
    )
    await safe_answer(callback)

# ---------- ПРОВЕРКА БАЛАНСА ----------
@router.callback_query(F.data == "check_balance")
async def check_balance(callback: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT balance, card_balance, telcell_balance FROM users WHERE user_id = ?",
            (callback.from_user.id,)
        ) as cur:
            row = await cur.fetchone()
    stars_balance = row[0] if row else 0
    card_amd = row[1] if row and row[1] is not None else 0
    telcell_amd = row[2] if row and row[2] is not None else 0

    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text="Լիցքավորել",
            callback_data="deposit_stars",
            style="success",
            icon_custom_emoji_id=pop
        ),
        InlineKeyboardButton(
            text="Հետ",
            callback_data="main_menu",
            style="primary",
            icon_custom_emoji_id=nazad
        )
    )
    await callback.message.edit_text(
        format_user_balance_text(stars_balance, card_amd, telcell_amd),
        reply_markup=kb.as_markup(),
        parse_mode="html"
    )
    await safe_answer(callback)

@router.callback_query(F.data == "gift_check")
async def gift_check_cb(callback: CallbackQuery):
    wait = await callback.message.edit_text("🔎 Նվերների ստուգում...")
    res = await check_gift_donation(callback.from_user.id)
    if "error" in res:
        await wait.edit_text(f"❗️ Խնդիր` {res['error']}")
        await safe_answer(callback)
        return
    if res["credited"] == 0:
        await wait.edit_text("❗️ Նոր նվերներ չի գտնվել։")
    else:
        await wait.edit_text(
            f"Գտնվեց {res['stars']} <tg-emoji emoji-id='5954135079662916434'>⭐️</tg-emoji>!\nԲալանսը լիցքավորվեց։",
            parse_mode="HTML"
        )
    await safe_answer(callback)

# ---------- МЕНЮ ПОКУПОК ----------
@router.callback_query(F.data == "buy_service")
async def buy_service_menu(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    for brand in BRANDS:
        kb.button(text=brand, callback_data=f"brand_{brand}", style="danger")
    kb.adjust(3)
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="main_menu", style="primary", icon_custom_emoji_id=nazad))

    await callback.message.edit_text(
        "<tg-emoji emoji-id='5325903646272002998'>📱</tg-emoji> Ընտրիր բրենդը:",
        reply_markup=kb.as_markup(),
        parse_mode="html"
    )
    await safe_answer(callback)

def build_model_confirm_kb(status_level: str):
    amd_price = AMD_PRICES.get(status_level, 1000)
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="Ստուգել բալանս", callback_data="check_balance", style="danger", icon_custom_emoji_id=prov),
        InlineKeyboardButton(text="Գնել (⭐️)", callback_data="buy_cfg", style="success", icon_custom_emoji_id=buy)
    )
    kb.row(
        InlineKeyboardButton(text=f"💳 Telcell / Քարտ ({amd_price} դր.)", callback_data="pay_direct_menu", style="success")
    )
    kb.row(
        InlineKeyboardButton(text=f"Նաստր: {status_level}", callback_data="chg_st", style="danger", icon_custom_emoji_id=nastr)
    )
    kb.row(
        InlineKeyboardButton(text="Հետ", callback_data="buy_service", style="primary", icon_custom_emoji_id=nazad)
    )
    return kb.as_markup()

@router.callback_query(F.data == "chg_st")
async def change_model_status(callback: CallbackQuery):
    pending = user_pending_cfg.get(callback.from_user.id)
    if not pending:
        await safe_answer(callback, "❗ Նախ ընտրեք մոդելը։", show_alert=True)
        return

    current_status = pending.get("status_level", "Թույլ")
    next_status = {"Թույլ": "Միջին", "Միջին": "VIP", "VIP": "Թույլ"}.get(current_status, "Թույլ")
    pending["status_level"] = next_status

    await callback.message.edit_reply_markup(reply_markup=build_model_confirm_kb(next_status))
    await safe_answer(callback, f"Նաստր {pending['service_name']} փոխվեց՝ {next_status}")

# ---------- ВЫБОР БРЕНДА ----------
@router.callback_query(F.data.startswith("brand_"))
async def brand_selected(callback: CallbackQuery):
    brand = callback.data.replace("brand_", "")
    user_brands[callback.from_user.id] = brand
    user_states[callback.from_user.id] = "await_model"

    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="buy_service", style="primary", icon_custom_emoji_id=nazad))

    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5325903646272002998'>📱</tg-emoji> Դուք ընտրեցիք {brand}։\n\n<tg-emoji emoji-id='5402594127042847701'>💬</tg-emoji> Գրեք ձեր մոդելը`",
        reply_markup=kb.as_markup(), parse_mode="html"
    )
    await safe_answer(callback)

# ---------- ЛЕЦКВОРУМ / ВВОД СУММЫ ----------
@router.callback_query(F.data == "deposit_stars")
async def deposit_stars(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="⭐️ Աստղերով", callback_data="dep_method_stars", style="success"),
        InlineKeyboardButton(text="💳 Քարտով", callback_data="dep_method_card", style="primary")
    )
    kb.row(
        InlineKeyboardButton(text="📲 Telcell", callback_data="dep_method_telcell", style="primary")
    )
    kb.row(
        InlineKeyboardButton(text="Հետ", callback_data="check_balance", style="primary", icon_custom_emoji_id=nazad)
    )
    await callback.message.edit_text(
        "<tg-emoji emoji-id='5224257782013769471'>💰</tg-emoji> Ընտրեք լիցքավորման եղանակը՝",
        reply_markup=kb.as_markup(),
        parse_mode="html"
    )
    await safe_answer(callback)

@router.callback_query(F.data == "dep_method_stars")
async def dep_method_stars(callback: CallbackQuery):
    await callback.message.edit_text("<tg-emoji emoji-id='5402594127042847701'>💬</tg-emoji> Գրեք աստղերի քանակը։", parse_mode="html")
    user_states[callback.from_user.id] = "await_amount"
    await safe_answer(callback)

@router.callback_query(F.data.in_({"dep_method_card", "dep_method_telcell"}))
async def dep_method_amd(callback: CallbackQuery):
    method = "card" if callback.data == "dep_method_card" else "telcell"
    method_label = "Քարտ" if method == "card" else "Telcell"
    user_receipt_ctx[callback.from_user.id] = {"mode": "deposit", "method": method}
    user_states[callback.from_user.id] = "await_amd_deposit_amount"
    await callback.message.edit_text(
        f"💳 Լիցքավորում՝ <b>{method_label}</b>\n\nԳրեք փոխանցվող գումարը դրամով (օրինակ՝ 1000)։",
        parse_mode="html"
    )
    await safe_answer(callback)

# ---------- ПРЯМАЯ ОПЛАТА НАСТРОЙКИ ЧЕРЕЗ TELCELL / КАРТУ ----------
@router.callback_query(F.data == "pay_direct_menu")
async def pay_direct_menu(callback: CallbackQuery):
    pending = user_pending_cfg.get(callback.from_user.id)
    if not pending:
        await safe_answer(callback, "❗ Նախ ընտրեք մոդելը։", show_alert=True)
        return

    status_level = pending.get("status_level", "Թույլ")
    amd_price = AMD_PRICES.get(status_level, 1000)

    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="💳 Վճարել Քարտով", callback_data="direct_pay_card", style="success"),
        InlineKeyboardButton(text="📲 Վճարել Telcell-ով", callback_data="direct_pay_telcell", style="success")
    )
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="buy_service", style="primary", icon_custom_emoji_id=nazad))

    await callback.message.edit_text(
        f"📱 Մոդել՝ <b>{pending['service_name']}</b>\n"
        f"⚙️ Մակարդակ՝ <b>{status_level}</b>\n"
        f"💵 Գումար՝ <b>{amd_price} դրամ</b>\n\n"
        f"Ընտրեք վճարման եղանակը՝",
        reply_markup=kb.as_markup(),
        parse_mode="html"
    )
    await safe_answer(callback)

@router.callback_query(F.data.in_({"direct_pay_card", "direct_pay_telcell"}))
async def direct_pay_details(callback: CallbackQuery):
    pending = user_pending_cfg.get(callback.from_user.id)
    if not pending:
        await safe_answer(callback, "❗ Նախ ընտրեք մոդելը։", show_alert=True)
        return

    method = "card" if callback.data == "direct_pay_card" else "telcell"
    method_label = "Քարտ" if method == "card" else "Telcell"
    status_level = pending.get("status_level", "Թույլ")
    amd_price = AMD_PRICES.get(status_level, 1000)
    details_text = PAYMENT_DETAILS[method]

    user_receipt_ctx[callback.from_user.id] = {
        "mode": "direct",
        "method": method,
        "amount_amd": amd_price,
        "service_name": pending["service_name"],
        "status_level": status_level
    }
    user_states[callback.from_user.id] = "await_receipt_photo"

    await callback.message.edit_text(
        f"💳 <b>{method_label} փոխանցում</b>\n\n"
        f"{details_text}\n"
        f"Գումար՝ <b>{amd_price} դրամ</b>\n"
        f"Ծառայություն՝ <b>{pending['service_name']} ({status_level})</b>\n\n"
        f"📸 Փոխանցելուց հետո ուղարկեք վճարման <b>չեկի նկարը (սքրինշոթը)</b> այստեղ։",
        parse_mode="html"
    )
    await safe_answer(callback)

# ---------- ВВОД МОДЕЛИ, СУММЫ И ЧЕКА ----------
@router.message(F.photo)
async def handle_receipt_photo(message: Message):
    state = user_states.get(message.from_user.id)
    ctx = user_receipt_ctx.get(message.from_user.id)

    if state != "await_receipt_photo" or not ctx:
        return

    photo = message.photo[-1]
    receipt_id = f"rcp_{message.from_user.id}_{int(datetime.now().timestamp())}_{random.randint(100, 999)}"
    pending_receipts[receipt_id] = {
        "user_id": message.from_user.id,
        "username": message.from_user.username,
        "full_name": message.from_user.full_name,
        **ctx
    }
    user_states.pop(message.from_user.id, None)
    user_receipt_ctx.pop(message.from_user.id, None)

    method_label = "Քարտ" if ctx["method"] == "card" else "Telcell"
    mode_label = "Բալանսի լիցքավորում" if ctx["mode"] == "deposit" else f"Նաստր՝ {ctx['service_name']} ({ctx['status_level']})"
    user_tag = f"@{message.from_user.username}" if message.from_user.username else f"ID {message.from_user.id}"

    admin_kb = InlineKeyboardBuilder()
    admin_kb.row(
        InlineKeyboardButton(text="✅ Հաստատել", callback_data=f"rcp_ok:{receipt_id}", style="success"),
        InlineKeyboardButton(text="❌ Մերժել", callback_data=f"rcp_no:{receipt_id}", style="danger")
    )

    caption = (
        f"🔔 <b>Նոր վճարման չեկ!</b>\n"
        f"👤 Օգտատեր՝ {message.from_user.full_name} ({user_tag}, ID: <code>{message.from_user.id}</code>)\n"
        f"💳 Եղանակ՝ <b>{method_label}</b>\n"
        f"💵 Գումար՝ <b>{ctx['amount_amd']} դրամ</b>\n"
        f"📌 Նպատակ՝ <b>{mode_label}</b>"
    )

    for admin_id in ADMIN_ID:
        try:
            await bot.send_photo(
                chat_id=admin_id,
                photo=photo.file_id,
                caption=caption,
                reply_markup=admin_kb.as_markup(),
                parse_mode="html",
                disable_notification=False
            )
        except Exception as e:
            logging.warning(f"Failed to send receipt to admin {admin_id}: {e}")

    await message.answer("✅ Չեկը ուղարկվեց ադմինին։ Հաստատելուն պես բոտը կտրամադրի ծառայությունը կամ կլիցքավորի բալանսը։")

@router.message()
async def universal_input(message: Message):
    if not message.text:
        return

    state = user_states.get(message.from_user.id)

    if state == "await_model":
        brand = user_brands.get(message.from_user.id)
        if not brand:
            return
        model = message.text.strip()
        service_name = f"{brand} {model}"
        user_pending_cfg[message.from_user.id] = {
            "service_name": service_name,
            "status_level": "Թույլ"
        }
        user_states.pop(message.from_user.id, None)

        await message.answer(
            f"Սեղմեք «Գնել», որպեսզի գնել «{service_name}»-ի նաստրը։",
            reply_markup=build_model_confirm_kb("Թույլ")
        )

    elif state == "await_amount":
        try:
            amount = int(message.text.strip())
            if amount <= 0:
                raise ValueError
        except Exception:
            await message.answer("❗ Գրեք թիվ։")
            return

        user_deposits[message.from_user.id] = {"step": "confirm", "amount": amount}
        user_states.pop(message.from_user.id, None)

        kb = InlineKeyboardBuilder()
        kb.row(
            InlineKeyboardButton(text="Հաստատել", callback_data="confirm_deposit", style="success", icon_custom_emoji_id=hast),
            InlineKeyboardButton(text="Չեղարկել", callback_data="main_menu", style="primary", icon_custom_emoji_id=chex)
        )
        await message.answer(
            f"Դուք ցանկանում եք լիցքավորել {amount} <tg-emoji emoji-id='5954135079662916434'>⭐️</tg-emoji>?",
            reply_markup=kb.as_markup(),
            parse_mode="html"
        )

    elif state == "await_amd_deposit_amount":
        try:
            amount_amd = int(message.text.strip())
            if amount_amd <= 0:
                raise ValueError
        except Exception:
            await message.answer("❗ Գրեք գումարը դրամով (դրական թիվ, օրինակ՝ 1000)։")
            return

        ctx = user_receipt_ctx.get(message.from_user.id)
        if not ctx:
            return
        ctx["amount_amd"] = amount_amd
        method_label = "Քարտ" if ctx["method"] == "card" else "Telcell"
        details_text = PAYMENT_DETAILS[ctx["method"]]
        user_states[message.from_user.id] = "await_receipt_photo"

        await message.answer(
            f"💳 <b>{method_label} փոխանցում</b>\n\n"
            f"{details_text}\n"
            f"Գումար՝ <b>{amount_amd} դրամ</b>\n\n"
            f"📸 Փոխանցելուց հետո ուղարկեք վճարման <b>չեկի նկարը (սքրինշոթը)</b> այստեղ։",
            parse_mode="html"
        )

# ---------- АДМИН ПОДТВЕРЖДАЕТ / ОТКЛОНЯЕТ ЧЕК ----------
@router.callback_query(F.data.startswith("rcp_ok:"))
async def approve_receipt_cb(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_ID:
        await safe_answer(callback, "⛔️ Չկա իրավունք։", show_alert=True)
        return

    receipt_id = callback.data.split(":", 1)[1]
    rec = pending_receipts.pop(receipt_id, None)
    if not rec:
        await safe_answer(callback, "❗ Չեկն արդեն մշակվել է կամ հնացել։", show_alert=True)
        return

    target_user_id = rec["user_id"]
    method = rec["method"]
    method_label = "Քարտ" if method == "card" else "Telcell"
    amount_amd = rec["amount_amd"]
    clean_username = rec["username"].lower() if rec.get("username") else None

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, balance, card_balance, telcell_balance) VALUES (?, ?, 0, 0, 0)",
            (target_user_id, clean_username)
        )

        if rec["mode"] == "deposit":
            stars_to_add = amount_amd // STAR_RATE_AMD
            if method == "card":
                await db.execute(
                    "UPDATE users SET card_balance = COALESCE(card_balance, 0) + ?, balance = balance + ? WHERE user_id = ?",
                    (amount_amd, stars_to_add, target_user_id)
                )
            else:
                await db.execute(
                    "UPDATE users SET telcell_balance = COALESCE(telcell_balance, 0) + ?, balance = balance + ? WHERE user_id = ?",
                    (amount_amd, stars_to_add, target_user_id)
                )

            await db.execute(
                "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
                (target_user_id, f"Լիցքավորում ({method_label})", amount_amd, f"{amount_amd} դրամ", datetime.now().isoformat())
            )
            await db.commit()

            try:
                await bot.send_message(
                    chat_id=target_user_id,
                    text=(
                        f"✅ Ձեր <b>{method_label}</b> փոխանցումը (<b>{amount_amd} դրամ</b>) հաստատվեց։\n"
                        f"Բալանսին ավելացավ՝ <b>{amount_amd} դրամ</b> ({method_label}) և <b>+{stars_to_add} ⭐️</b>"
                    ),
                    parse_mode="html"
                )
            except Exception as e:
                logging.warning(f"Failed to notify user {target_user_id}: {e}")

        elif rec["mode"] == "direct":
            service_name = rec["service_name"]
            status_level = rec["status_level"]
            if method == "card":
                await db.execute(
                    "UPDATE users SET card_balance = COALESCE(card_balance, 0) + ? WHERE user_id = ?",
                    (amount_amd, target_user_id)
                )
            else:
                await db.execute(
                    "UPDATE users SET telcell_balance = COALESCE(telcell_balance, 0) + ? WHERE user_id = ?",
                    (amount_amd, target_user_id)
                )

            await db.execute(
                "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
                (target_user_id, f"Վճարում ({method_label})", amount_amd, f"{service_name} ({status_level})", datetime.now().isoformat())
            )
            await db.execute(
                "INSERT INTO purchases (user_id, service_name, stars_spent, status, service_status, created_at) VALUES (?,?,?,?,?,?)",
                (target_user_id, service_name, 0, f"Հաջողված ({method_label})", status_level, datetime.now().isoformat())
            )
            await db.commit()

            cfg_msg = generate_config_text(
                service_name=service_name,
                status_level=status_level,
                footer_note=f"✅ Վճարումը ({method_label}՝ {amount_amd} դրամ) հաստատվեց։ Ահա ձեր նաստրոյկան։"
            )
            try:
                await bot.send_message(chat_id=target_user_id, text=cfg_msg, parse_mode="html")
            except Exception as e:
                logging.warning(f"Failed to send config to user {target_user_id}: {e}")

    try:
        new_caption = (callback.message.caption or "") + f"\n\n✅ <b>ՀԱՍՏԱՏՎԱԾ Է</b> (ադմին ID: {callback.from_user.id})"
        await callback.message.edit_caption(caption=new_caption, parse_mode="html")
    except Exception:
        pass
    await safe_answer(callback, "✅ Հաստատվեց")

@router.callback_query(F.data.startswith("rcp_no:"))
async def reject_receipt_cb(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_ID:
        await safe_answer(callback, "⛔️ Չկա իրավունք։", show_alert=True)
        return

    receipt_id = callback.data.split(":", 1)[1]
    rec = pending_receipts.pop(receipt_id, None)
    if not rec:
        await safe_answer(callback, "❗ Չեկն արդեն մշակվել է կամ հնացել։", show_alert=True)
        return

    try:
        await bot.send_message(
            chat_id=rec["user_id"],
            text="❌ Ձեր ուղարկած վճարման չեկը մերժվեց։ Եթե վճարել եք, կապ հաստատեք ադմինի հետ կամ նորից ուղարկեք հստակ չեկը։"
        )
    except Exception:
        pass

    try:
        new_caption = (callback.message.caption or "") + f"\n\n❌ <b>ՄԵՐԺՎԱԾ Է</b> (ադմին ID: {callback.from_user.id})"
        await callback.message.edit_caption(caption=new_caption, parse_mode="html")
    except Exception:
        pass
    await safe_answer(callback, "❌ Մերժվեց")

@router.callback_query(F.data == "buy_cfg")
async def buy_service_action(callback: CallbackQuery):
    pending = user_pending_cfg.get(callback.from_user.id)
    if not pending:
        await safe_answer(callback, "❗ Նախ ընտրեք մոդելը։", show_alert=True)
        return

    service_name = pending["service_name"]
    current_status = pending.get("status_level", "Թույլ")

    result = await try_purchase_service(callback.from_user.id, service_name, current_status)

    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="Հետ", callback_data="buy_service", style="primary", icon_custom_emoji_id=nazad))

    if result["status"] == "success":
        config_text = generate_config_text(
            service_name=service_name,
            status_level=result["status_level"],
            footer_note=f"✅ «{service_name}» ({result['status_level']}) հաջողությամբ գնված է!"
        )
    elif result["status"] == "pending":
        config_text = f"\n\n❗️ Անբավարար աստղեր` {result['needed']} (պահանջվում է {result['status_level']} գին)"
    else:
        config_text = f"\n\n⚠️ Խնդիր` {result.get('msg', 'Անհայտ սխալ')}"

    await callback.message.edit_text(config_text, reply_markup=kb.as_markup(), parse_mode="html")
    await safe_answer(callback)

@router.callback_query(F.data == "confirm_deposit")
async def confirm_deposit(callback: CallbackQuery):
    amount = user_deposits.get(callback.from_user.id, {}).get("amount")
    if not amount:
        await safe_answer(callback, "❗ Խնդիր:")
        return

    prices = [LabeledPrice(label="Լիցքավորել բալանսը", amount=amount)]
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Լիցքավորում",
        description=f"Լիցքավորել {amount} ⭐️",
        payload="deposit-stars",
        provider_token="",
        currency="XTR",
        prices=prices
    )
    await safe_answer(callback)

@router.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_invoice_payment(message: Message):
    user_id = message.from_user.id
    stars = message.successful_payment.total_amount

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, balance, card_balance, telcell_balance) VALUES (?, ?, 0, 0, 0)",
            (user_id, message.from_user.username.lower() if message.from_user.username else None)
        )
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (stars, user_id))
        await db.execute(
            "INSERT INTO balance_history (user_id, tx_type, amount, partner_desc, created_at) VALUES (?,?,?,?,?)",
            (user_id, "Invoice XTR", stars, f"{stars} ⭐️", datetime.now().isoformat())
        )
        await db.commit()

    await message.answer(f"✅ Լիցքավորումը հաջողվեց! Ձեր բալանսը ավելացավ {stars} ⭐️")

# ---------- НАЗАД В ГЛАВНОЕ МЕНЮ ----------
@router.callback_query(F.data == "main_menu")
async def back_to_main(callback: CallbackQuery):
    await callback.message.answer(
        "<tg-emoji emoji-id='5366574705937499149'>🔹</tg-emoji> Գլխավոր մենյու`",
        reply_markup=main_menu_kb(),
        parse_mode="html"
    )
    await safe_answer(callback)

# ---------- ЗАПУСК ----------
async def main():
    await init_db()
    await add_all_services()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
