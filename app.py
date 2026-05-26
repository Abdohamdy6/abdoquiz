from flask import Flask, render_template, jsonify, request, send_from_directory
import json
import re
import os
import random
import uuid
import urllib.request as urllib_req
import urllib.error
import time
from pathlib import Path

# ==========================================
# قاموس عربي←إنجليزي مشترك (lineup + topten)
# ==========================================
SHARED_HARD_NAMES = {
    "الدرفيلد": "alderweireld",
    "الدرويلد": "alderweireld",
    "الدرفيرلد": "alderweireld",
    "الديرفيلد": "alderweireld",
    "فان بيرسي": "van persie",
    "فان بيرسى": "van persie",
    "فيرتونغن": "vertonghen",
    "فيرتونجن": "vertonghen",
    "دي بروين": "de bruyne",
    "دي برويني": "de bruyne",
    "دي برين": "de bruyne",
    "ازار": "hazard",
    "هازار": "hazard",
    "ايزار": "hazard",
    "لوكاكو": "lukaku",
    "لوكاكيو": "lukaku",
    "كومباني": "kompany",
    "فيتسيل": "witsel",
    "ويتسيل": "witsel",
    "دنبيلي": "dembele",
    "دمبيلي": "dembele",
    "دومبيلي": "dembele",
    "كيان": "tielemans",
    "تيليمانس": "tielemans",
    "كاستاني": "castagne",
    "كارسداورب": "carsdalorp",
    "كيميتش": "kimmich",
    "كيميش": "kimmich",
    "جوريتزكا": "goretzka",
    "جوريتسكا": "goretzka",
    "جوريتشكا": "goretzka",
    "نويير": "neuer",
    "نوير": "neuer",
    "ميولر": "muller",
    "مولر": "muller",
    "ميلر": "muller",
    "ليفاندوفسكي": "lewandowski",
    "ليفاندوفسكى": "lewandowski",
    "ليفا": "lewandowski",
    "ليفاندوفسك": "lewandowski",
    "ريبيري": "ribery",
    "ريبري": "ribery",
    "روبن": "robben",
    "روبين": "robben",
    "هوميلس": "hummels",
    "هوميلز": "hummels",
    "بوتينج": "boateng",
    "بواتينج": "boateng",
    "شفاينشتايغر": "schweinsteiger",
    "شفاينشتيجر": "schweinsteiger",
    "كروس": "kroos",
    "توني كروس": "kroos",
    "درازلر": "draxler",
    "دراكسلر": "draxler",
    "سانيه": "sane",
    "ساني": "sane",
    "هافرتز": "havertz",
    "هافيرتز": "havertz",
    "وارنر": "werner",
    "ويرنر": "werner",
    "شولتس": "schulz",
    "زيلكه": "selke",
    "زيملر": "simmler",
    "فولاند": "volland",
    "جنابري": "gnabry",
    "كلوسه": "klose",
    "كلوزه": "klose",
    "بالاك": "ballack",
    "فريدريش": "friedrich",
    "رودريجو": "rodrygo",
    "رودريغو": "rodrygo",
    "رودري": "rodri",
    "فاييخو": "vallejo",
    "فاسكيز": "vazquez",
    "فازكويز": "vazquez",
    "كوندي": "kounde",
    "كونديه": "kounde",
    "جافي": "gavi",
    "بيدري": "pedri",
    "يامال": "yamal",
    "لامين": "yamal",
    "لامين يامال": "yamal",
    "جريزمان": "griezmann",
    "جريزمن": "griezmann",
    "انطوان": "griezmann",
    "انطوان جريزمان": "griezmann",
    "فيني": "vinicius",
    "فينيسيوس": "vinicius",
    "فينيشيوس": "vinicius",
    "اسينسيو": "asensio",
    "اسينثيو": "asensio",
    "موراتا": "morata",
    "فيران": "ferran torres",
    "فيران توريس": "ferran torres",
    "اولمو": "olmo",
    "داني اولمو": "olmo",
    "ياماسا": "yamasaki",
    "فيرمينو": "firmino",
    "فيرمينيو": "firmino",
    "ميليتاو": "militao",
    "ميليتاوف": "militao",
    "ديبالا": "dybala",
    "دي بالا": "dybala",
    "فابينيو": "fabinho",
    "اليسون": "alisson",
    "ثياغو": "thiago",
    "رافينيا": "raphinha",
    "ريتشارليسون": "richarlison",
    "ريتشارلسون": "richarlison",
    "فريد": "fred",
    "كاسيميرو": "casemiro",
    "ويليان": "willian",
    "كوتينيو": "coutinho",
    "كوتينهو": "coutinho",
    "مبابي": "mbappe",
    "كيليان": "mbappe",
    "كيلي": "mbappe",
    "بنزيمة": "benzema",
    "بنزيما": "benzema",
    "جيرو": "giroud",
    "بوغبا": "pogba",
    "كانتي": "kante",
    "انتي": "kante",
    "زيدان": "zidane",
    "تريزيجيه": "trezeguet",
    "فارانه": "varane",
    "فاران": "varane",
    "لوريس": "lloris",
    "ديمبيلي": "dembele",
    "كومان": "koeman",
    "ماتيدي": "matuidi",
    "ليمار": "lemar",
    "نزو": "enzo fernandez",
    "سيسوكو": "sissoko",
    "اوسمان": "dembele",
    "فيراتي": "verratti",
    "فيراتى": "verratti",
    "إيمسي": "immobile",
    "ايموبيلي": "immobile",
    "بيلوتي": "belotti",
    "باراتشي": "barella",
    "باريلا": "barella",
    "كيسا": "chiesa",
    "بوتاتشي": "bonucci",
    "بونوتشي": "bonucci",
    "كيليني": "chiellini",
    "دوناروما": "donnarumma",
    "توري": "totti",
    "بيرلو": "pirlo",
    "دي روسي": "de rossi",
    "كاساني": "cassano",
    "فيولا": "viola",
    "زانيولو": "zaniolo",
    "بيتاني": "veretout",
    "راشفورد": "rashford",
    "ساكا": "saka",
    "بوكايو": "saka",
    "ماونت": "mount",
    "مونت": "mount",
    "سانشو": "sancho",
    "سانتشو": "sancho",
    "ستيرلينج": "sterling",
    "هندرسون": "henderson",
    "ميلنر": "milner",
    "لينجارد": "lingard",
    "تريبيير": "trippier",
    "ووكر": "walker",
    "ماجواير": "maguire",
    "ماكواير": "maguire",
    "شو": "shaw",
    "بيلينجهام": "bellingham",
    "فودين": "foden",
    "فيل فودين": "foden",
    "جيمس": "james",
    "ريس جيمس": "james",
    "فان ديك": "van dijk",
    "فيرجيل": "van dijk",
    "دي ليخت": "de ligt",
    "دي ليت": "de ligt",
    "دي يونج": "de jong",
    "دي يونغ": "de jong",
    "دي بيك": "van de beek",
    "فان دي بيك": "van de beek",
    "ستيجن": "ter stegen",
    "بيبي": "depay",
    "ديباي": "depay",
    "ميمفيس": "depay",
    "رابهيلوت": "raphael varane",
    "هالاند": "haaland",
    "إيرلينج": "haaland",
    "اريكسن": "eriksen",
    "إريكسن": "eriksen",
    "إريكسون": "eriksen",
    "سبالتي": "spaletti",
    "لينهارت": "lindelof",
    "ليندلوف": "lindelof",
    "فورسبرغ": "forsberg",
    "ايكسن": "eksen",
    "بيرج": "berg",
    "فلاهوفيتش": "vlahovic",
    "فلاهوفيش": "vlahovic",
    "زيليتسكي": "zinchenko",
    "زاليتسكي": "zinchenko",
    "جوانتيك": "jovic",
    "ميليفوييفيتش": "milivojevic",
    "لازوفيتش": "lazovic",
    "تاديتش": "tadic",
    "بيوانيتش": "brekalo",
    "بيريسيتش": "perisic",
    "بريسيتش": "perisic",
    "مودريتش": "modric",
    "مودريش": "modric",
    "راكيتيتش": "rakitic",
    "راكيتيش": "rakitic",
    "ماندزوكيتش": "mandzukic",
    "ماندزوكيش": "mandzukic",
    "سريتش": "srna",
    "جيوكريش": "djokovic",
    "جيوكريس": "djokovic",
    "أوبامايانج": "aubameyang",
    "أوباميانج": "aubameyang",
    "أوبامياك": "aubameyang",
    "اونانا": "onana",
    "أندريه أونانا": "onana",
    "محرز": "mahrez",
    "منير": "munir",
    "بولاهي": "brahimi",
    "سليماني": "slimani",
    "فيكير": "fekir",
    "زيلالي": "zelalem",
    "توريه": "toure",
    "يايا توريه": "yaya توريه",
    "دروجبا": "drogba",
    "إيسكو": "isco",
    "ايتو": "eto o",
    "إيتو": "eto o",
    "مانه": "mane",
    "ساديو": "mane",
    "ديالو": "diallo",
    "مينيه": "mendy",
    "كوليبالي": "koulibaly",
    "فناندي": "fanende",
    "ميسي": "messi",
    "ليونيل": "messi",
    "ليو": "messi",
    "رونالدو": "ronaldo",
    "كريستيانو": "ronaldo",
    "cr7": "ronaldo",
    "نيمار": "neymar",
    "جونيور": "neymar",
    "سواريز": "suarez",
    "كافاني": "cavani",
    "دي ماريا": "di maria",
    "انخيل": "di maria",
    "أنخيل": "di maria",
    "فالكاو": "falcao",
    "الوحش": "falcao",
    "اجويرو": "aguero",
    "كون": "aguero",
    "الكون": "aguero",
    "روني": "rooney",
    "واين": "rooney",
    "بيل": "bale",
    "جاريث": "bale",
    "اوزيل": "ozil",
    "مسعود": "ozil",
    "لامبارد": "lampard",
    "جيرارد": "gerrard",
    "ستيفن": "gerrard",
    "تشافي": "xavi",
    "شافي": "xavi",
    "تشابي": "xavi",
    "اينيستا": "iniesta",
    "اندريس": "iniesta",
    "بويول": "puyol",
    "هنري": "henry",
    "تيري": "henry",
    "انري": "henry",
    "زلاتان": "ibrahimovic",
    "ابراهيموفيتش": "ibrahimovic",
    "جونزالو": "higuain",
    "هيجاين": "higuain",
    "هيغاين": "higuain",
    "ديدييه": "drogba",
    "دروقبا": "drogba",
    "اتو": "eto o",
    "سامويل": "eto o",
    "توريس": "torres",
    "فيرناندو": "torres",
    "شيفتشينكو": "shevchenko",
    "كاكا": "kaka",
    "رونالدينيو": "ronaldinho",
    "تيفيز": "tevez",
    "اوين": "owen",
    "مايكل": "owen",
    "روبن فان بيرسي": "van persie",
    "راهيم": "sterling",
    "كيفن": "de bruyne",
    "ايدن": "hazard",
    "روملو": "lukaku",
    "يوشوا": "kimmich",
    "ليون": "goretzka",
    "مانويل": "neuer",
    "توماس": "muller",
    "روبرت": "lewandowski",
    "ماتس": "hummels",
    "جيروم": "boateng",
    "مبابى": "mbappe",
    "كريم": "benzema",
    "زين الدين": "zidane",
    "بول": "pogba",
    "نجولو": "kante",
    "ارلينج": "haaland",
    "باو": "pedri",
    "لوكا": "modric",
    "توني": "kroos",
    "جود": "bellingham",
    "فيل": "foden",
    "ماركوس": "rashford",
    "جادون": "sancho",
    "باولو": "dybala",
    "جيانلويجي": "donnarumma",
    "ليوناردو": "bonucci",
    "فرينكي": "de jong",
    "ماتيس": "de ligt",
    "دوسان": "vlahovic",
    "اوسيمهن": "osimhen",
    "فيكتور": "osimhen",
    "جريزمانه": "griezmann",
    "صلاح": "salah",
    "سالاح": "salah",
    "محمد صلاح": "salah",
    "كلوب": "klopp",
    "يورجن": "klopp",
    "يورغن": "klopp",
    "بيب": "guardiola",
    "جوارديولا": "guardiola",
    "مورينيو": "mourinho",
    "الخاص": "mourinho",
    "انشيلوتي": "ancelotti",
    "كارلو": "ancelotti",
    "فيرجسون": "ferguson",
    "سير أليكس": "ferguson",
    "ارسين": "wenger",
    "وينجر": "wenger",
    "سيميوني": "simeone",
    "دييجو": "simeone",
    "فليك": "flick",
    "هانسي": "flick",
    "ناجلسمان": "nagelsmann",
    "يوليان": "nagelsmann",
    "كونتي": "conte",
    "انتونيو": "conte",
    "سولشر": "solskjaer",
    "اولي": "solskjaer",
    "ريال": "real madrid",
    "الريال": "real madrid",
    "برشا": "barcelona",
    "برشلونة": "barcelona",
    "بارسا": "barcelona",
    "بايرن": "bayern munich",
    "بايرن ميونيخ": "bayern munich",
    "ليفربول": "liverpool",
    "مانشستر سيتي": "manchester city",
    "سيتي": "manchester city",
    "مانشستر يونايتد": "manchester united",
    "يونايتد": "manchester united",
    "مان يو": "manchester united",
    "تشيلسي": "chelsea",
    "تشيلسى": "chelsea",
    "ارسنال": "arsenal",
    "الارسنال": "arsenal",
    "يوفنتوس": "juventus",
    "يوفي": "juventus",
    "باريس": "paris saint-germain",
    "باريس سان جيرمان": "paris saint-germain",
    "بسج": "paris saint-germain",
    "ميلان": "ac milan",
    "انتر": "inter milan",
    "انتر ميلان": "inter milan",
    "اتلتيكو": "atletico madrid",
    "الاتلتيكو": "atletico madrid",
    "دورتموند": "borussia dortmund",
    "بروسيا": "borussia dortmund",
    "نابولي": "napoli",
    "روما": "roma",
    "توتنهام": "tottenham",
    "ليستر": "leicester",
}

from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient

app = Flask(__name__)

BASE_DIR = Path(__file__).parent
QUESTIONS_DIR = BASE_DIR / "questions"

# ==========================================
# إعدادات قاعدة البيانات MongoDB
# ==========================================
MONGO_URI = os.environ.get("MONGO_URI")

if not MONGO_URI:
    raise ValueError("CRITICAL ERROR: MONGO_URI is missing from Vercel Environment Variables!")

client = MongoClient(MONGO_URI)
db = client["hamdy_quiz_db"]
users_col = db["users"]
used_q_col = db["used_questions"]


def smart_load_json(filepath):
    encodings = ['utf-8-sig', 'utf-8', 'cp1256', 'iso-8859-6']
    content = None
    for enc in encodings:
        try:
            with open(filepath, encoding=enc) as f:
                content = f.read()
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if content is None:
        raise ValueError(f"Could not read file: {filepath}")

    content = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) if m.group(1) else '', content)
    content = re.sub(r'("(?:\\.|[^"\\])*")|/\*.*?\*/', lambda m: m.group(1) if m.group(1) else '', content, flags=re.DOTALL)
    content = re.sub(r',\s*([}\]])', r'\1', content)
    content = content.lstrip('\ufeff')

    return json.loads(content)


def get_user_by_token():
    token = request.headers.get("Authorization")
    if not token:
        return None
    return users_col.find_one({"token": token})


# ==========================================
# Routes: Auth
# ==========================================
@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username", "").strip()
    password = data.get("password", "")
    
    if not username or not password:
        return jsonify({"error": "يرجى إدخال اسم المستخدم وكلمة المرور"}), 400
        
    if users_col.find_one({"username": username}):
        return jsonify({"error": "اسم المستخدم موجود بالفعل"}), 400
        
    token = str(uuid.uuid4())
    users_col.insert_one({
        "username": username,
        "password": generate_password_hash(password),
        "token": token
    })
    return jsonify({"token": token, "username": username})


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username", "").strip()
    password = data.get("password", "")
    
    user = users_col.find_one({"username": username})
    if user and check_password_hash(user["password"], password):
        token = str(uuid.uuid4())
        users_col.update_one({"_id": user["_id"]}, {"$set": {"token": token}})
        return jsonify({"token": token, "username": username})
        
    return jsonify({"error": "بيانات الدخول غير صحيحة"}), 400


# ==========================================
# Routes: Game Logic
# ==========================================
def get_categories_structure(user_id):
    structure = {}
    if not QUESTIONS_DIR.exists():
        return structure

    used_doc = used_q_col.find_one({"user_id": user_id})
    used = used_doc.get("used", {}) if used_doc else {}

    for folder in sorted(QUESTIONS_DIR.iterdir()):
        if folder.is_dir():
            group_name = folder.name
            structure[group_name] = []
            for json_file in sorted(folder.glob("*.json")):

                if json_file.stem == "tiki_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name": "XO - Football ⚽",
                        "file": file_key,
                        "possible_games": 999,
                        "is_tiki": True,
                        "questions": [{"type": "tiki"}]
                    })
                    continue

                # ── TRAVLE: travle_data.json ──────────────────────────────────
                if json_file.stem == "travle_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_tr = smart_load_json(json_file)
                        tr_used_doc = used_q_col.find_one({"user_id": user_id})
                        tr_used = tr_used_doc.get("used", {}) if tr_used_doc else {}
                        tr_used_set = set(tr_used.get(file_key, []))
                        tr_available = [i for i in range(len(raw_tr)) if i not in tr_used_set]
                        possible_games = max(len(tr_available) // 4, 0)
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "🧭 Travle",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_travle": True,
                        "questions": [{"type": "travle", "points": 600}] * 4
                    })
                    continue

                # ── TRAVLE-SPECIAL: travle_special_data.json ─────────────────────────
                if json_file.stem == "travle_special_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_trs = smart_load_json(json_file)
                        trs_used_doc = used_q_col.find_one({"user_id": user_id})
                        trs_used = trs_used_doc.get("used", {}) if trs_used_doc else {}
                        trs_used_set = set(trs_used.get(file_key, []))
                        trs_available = [i for i in range(len(raw_trs)) if i not in trs_used_set]
                        possible_games = max(len(trs_available) // 4, 0)
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "🧭🔥 Travle - Special",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_travle_special": True,
                        "questions": [{"type": "travle_special", "points": 600}] * 4
                    })
                    continue

                # ── GUESS THE NUMBER: guess_number_data.json ─────────────────────────
                if json_file.stem == "guess_number_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_gn = smart_load_json(json_file)
                        gn_used_doc = used_q_col.find_one({"user_id": user_id})
                        gn_used = gn_used_doc.get("used", {}) if gn_used_doc else {}
                        gn_used_set = set(gn_used.get(file_key, []))
                        gn_available = [i for i in range(len(raw_gn)) if i not in gn_used_set]
                        possible_games = max(len(gn_available) // 4, 0)
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "🔢 Guess Number",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_guess_number": True,
                        "questions": [{"type": "guess_number", "points": 500}] * 4
                    })
                    continue

                # ── XO-GEOGRAPHY: xo_geography.json ──────────────────────────────────
                if json_file.stem == "xo_geography":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_geo     = smart_load_json(json_file)
                        cat_display = raw_geo.get("category", "🌍 XO-Geography") if isinstance(raw_geo, dict) else "🌍 XO-Geography"
                        num_rounds  = len(raw_geo.get("questions", [{}])) if isinstance(raw_geo, dict) else 1
                        num_rounds  = max(num_rounds, 1)
                    except Exception:
                        cat_display = "🌍 XO-Geography"
                        num_rounds  = 1
                    # Remaining boards = total - used
                    try:
                        with open(GEOGRID_BOARDS_PATH, encoding="utf-8") as _f:
                            all_boards = json.load(_f)
                        geo_used_doc = used_q_col.find_one({"user_id": user_id})
                        geo_used     = geo_used_doc.get("used_geo_boards", []) if geo_used_doc else []
                        possible_games = max(len(all_boards) - len(geo_used), 0)
                    except Exception:
                        possible_games = 776  # fallback = total boards in file
                    structure[group_name].append({
                        "name": cat_display,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_xo_geography": True,
                        "questions": [{"type": "xo_geography"} for _ in range(num_rounds)]
                    })
                    continue

                # ── RACE GUESSER: race_guesser.json ──────────────────────────────────
                if json_file.stem == "race_guesser":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_rg      = smart_load_json(json_file)
                        rg_qs       = raw_rg.get("questions", []) if isinstance(raw_rg, dict) else raw_rg
                        # possible_games = how many 6-race rounds remain from race_guess_final.json
                        try:
                            with open(RACE_DATA_PATH, encoding="utf-8") as _f:
                                all_races   = json.load(_f)
                            rg_used_doc = used_q_col.find_one({"user_id": user_id})
                            rg_used     = rg_used_doc.get("used_race", []) if rg_used_doc else []
                            available   = len(all_races) - len(rg_used)
                            possible_games = max(available // 6, 0)
                        except Exception:
                            possible_games = 30  # fallback
                        cat_display = raw_rg.get("category", "🧬 خمّن العرق") if isinstance(raw_rg, dict) else "🧬 خمّن العرق"
                    except Exception:
                        possible_games = 30
                        cat_display    = "🧬 خمّن العرق"
                    structure[group_name].append({
                        "name": cat_display,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_race_guesser": True,
                        "questions": [{"type": "race_guesser"}]
                    })
                    continue

                # ── GEO GUESSER: final_merged_locations.json ──────────────────────────
                if json_file.stem == "final_merged_locations":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_gg = smart_load_json(json_file)
                        total = len(raw_gg) if isinstance(raw_gg, list) else 0
                        gg_used_doc = used_q_col.find_one({"user_id": user_id})
                        gg_used = gg_used_doc.get("used", {}) if gg_used_doc else {}
                        gg_used_set = set(gg_used.get(file_key, []))
                        gg_available = [i for i in range(total) if i not in gg_used_set]
                        possible_games = max(len(gg_available) // 6, 1)  # reset-safe
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "🌍 Geo Guesser",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_geo_guesser": True,
                        "questions": [{"type": "geo_guesser"}]
                    })
                    continue

                # ── SQUAD PHOTO: squads_cloudinary.json ──────────────────────────
                if json_file.stem == "squads_cloudinary":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_sq = smart_load_json(json_file)
                        sq_used_doc = used_q_col.find_one({"user_id": user_id})
                        sq_used = sq_used_doc.get("used", {}) if sq_used_doc else {}
                        sq_used_set = set(sq_used.get(file_key, []))
                        sq_available = [i for i in range(len(raw_sq)) if i not in sq_used_set]
                        possible_games = len(sq_available) // 2
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "صورة التشكيلة 📸⚽",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_squad_photo": True,
                        "questions": [{"type": "squad_photo"}]
                    })
                    continue

                # ── GUESS WORK: movie_questions.json / show_questions.json ──────────
                if json_file.stem in ("movie_questions", "show_questions"):
                    subtype  = "movie" if json_file.stem == "movie_questions" else "show"
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_gw      = smart_load_json(json_file)
                        gw_data     = raw_gw if isinstance(raw_gw, list) else raw_gw.get("questions", [])
                        gw_used_doc = used_q_col.find_one({"user_id": user_id})
                        gw_used     = gw_used_doc.get("used", {}) if gw_used_doc else {}
                        gw_used_set = set(gw_used.get(file_key, []))
                        gw_avail    = [i for i in range(len(gw_data)) if i not in gw_used_set]
                        possible_games = len(gw_avail) // 4
                    except Exception:
                        possible_games = 999
                    emoji    = "🎬" if subtype == "movie" else "📺"
                    cat_name = f"خمن الفيلم {emoji}" if subtype == "movie" else f"خمن المسلسل {emoji}"
                    structure[group_name].append({
                        "name":              cat_name,
                        "file":              file_key,
                        "possible_games":    possible_games,
                        "is_guess_work":     True,
                        "guess_work_subtype": subtype,
                        "questions":         [{"type": "guess_work"}]
                    })
                    continue

                # Dynamic: أي فايل اسمه topten*_data.json يتعامل معاه كـ topten category
                if json_file.stem.startswith("topten") and json_file.stem.endswith("_data"):
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_tt = smart_load_json(json_file)
                        # بيدعم format قديم (array) أو جديد (dict فيه "name" و "questions")
                        if isinstance(raw_tt, dict):
                            tt_display_name = raw_tt.get("name", "Top Ten 🔢")
                            tt_data = raw_tt.get("questions", [])
                        else:
                            tt_display_name = "Football Top Ten ⚽🔢"
                            tt_data = raw_tt
                        tt_used_doc = used_q_col.find_one({"user_id": user_id})
                        tt_used = tt_used_doc.get("used", {}) if tt_used_doc else {}
                        tt_used_set = set(tt_used.get(file_key, []))
                        tt_available = [i for i in range(len(tt_data)) if i not in tt_used_set]
                        possible_games = len(tt_available) // 3
                    except:
                        tt_display_name = "Top Ten 🔢"
                        possible_games = 999
                    structure[group_name].append({
                        "name": tt_display_name,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_topten": True,
                        "questions": [{"type": "topten"}]
                    })
                    continue

                # ── KNOW ME: أي فايل اسمه know_me*.json أو deeerby_score_it*.json ────────────────
                if json_file.stem.startswith("know_me") or json_file.stem.startswith("deeerby_score_it"):
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_km = smart_load_json(json_file)
                        # دعم format جديد (dict فيه "name" و "questions") أو قديم (array)
                        if isinstance(raw_km, dict):
                            km_display_name = raw_km.get("name", "تعرفني ولا لا؟ 🧠")
                            km_data = raw_km.get("questions", [])
                        else:
                            km_display_name = "تعرفني ولا لا؟ 🧠"
                            km_data = raw_km
                        subjects = {}
                        for item in km_data:
                            key = f"{item['subject_name']}||{item.get('date_fetched', '')}||{item['level']}"
                            if key not in subjects:
                                subjects[key] = item["level"]
                        level1_keys = [k for k, v in subjects.items() if v == 1]
                        level2_keys = [k for k, v in subjects.items() if v == 2]
                        km_used_doc = used_q_col.find_one({"user_id": user_id})
                        km_used = km_used_doc.get("used_km", {}) if km_used_doc else {}
                        used_km_set = set(km_used.get(file_key, []))
                        avail_l1 = [k for k in level1_keys if k not in used_km_set]
                        avail_l2 = [k for k in level2_keys if k not in used_km_set]
                        possible_games = min(len(avail_l1) // 2, len(avail_l2) // 2) if (len(avail_l1) >= 2 and len(avail_l2) >= 2) else 0
                    except Exception as km_e:
                        print(f"know_me load error: {km_e}")
                        km_display_name = "تعرفني ولا لا؟ 🧠"
                        possible_games = 999
                    structure[group_name].append({
                        "name": km_display_name,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_know_me": True,
                        "questions": [{"type": "know_me"}]
                    })
                    continue

                # ── MCQ: أي فايل اسمه mcq*.json ─────────────────────────────────
                if json_file.stem.startswith("mcq"):
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_mcq = smart_load_json(json_file)
                        if isinstance(raw_mcq, dict):
                            mcq_display_name = raw_mcq.get("name", "MCQ ⚡")
                            mcq_data = raw_mcq.get("questions", [])
                        else:
                            mcq_display_name = "MCQ ⚡"
                            mcq_data = raw_mcq
                        mcq_used_doc = used_q_col.find_one({"user_id": user_id})
                        mcq_used = mcq_used_doc.get("used", {}) if mcq_used_doc else {}
                        mcq_used_set = set(mcq_used.get(file_key, []))
                        mcq_available = [i for i in range(len(mcq_data)) if i not in mcq_used_set]
                        possible_games = len(mcq_available) // 40
                    except Exception as mcq_e:
                        print(f"mcq load error: {mcq_e}")
                        mcq_display_name = "MCQ ⚡"
                        possible_games = 999
                    structure[group_name].append({
                        "name": mcq_display_name,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_mcq": True,
                        "questions": [{"type": "mcq"}]
                    })
                    continue

                # ── CRIME GUESS: crime_guess.json ────────────────────────────────
                if json_file.stem.startswith("crime_guess"):
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_cg = smart_load_json(json_file)
                        cg_data = raw_cg if isinstance(raw_cg, list) else raw_cg.get("questions", [])
                        cg_used_doc = used_q_col.find_one({"user_id": user_id})
                        cg_used = cg_used_doc.get("used", {}) if cg_used_doc else {}
                        cg_used_set = set(cg_used.get(file_key, []))
                        cg_available = [i for i in range(len(cg_data)) if i not in cg_used_set]
                        possible_games = len(cg_available) // 20
                    except Exception as cg_e:
                        print(f"crime_guess load error: {cg_e}")
                        possible_games = 999
                    structure[group_name].append({
                        "name": "LinkedIn أم Interpol؟ 🔍",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_crime": True,
                        "questions": [{"type": "crime"}]
                    })
                    continue

                # ── TAMTHEEL: أي فايل اسمه tamtheel*.json ─────────────────────────
                if json_file.stem.startswith("tamtheel"):
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_tm = smart_load_json(json_file)
                        all_tm = raw_tm.get("questions", []) if isinstance(raw_tm, dict) else []
                        tm_used_doc = used_q_col.find_one({"user_id": user_id})
                        tm_used = tm_used_doc.get("used", {}) if tm_used_doc else {}
                        tm_used_set = set(tm_used.get(file_key, []))
                        av200 = [i for i, q in enumerate(all_tm) if q.get("points") == 200 and i not in tm_used_set]
                        av400 = [i for i, q in enumerate(all_tm) if q.get("points") == 400 and i not in tm_used_set]
                        av600 = [i for i, q in enumerate(all_tm) if q.get("points") == 600 and i not in tm_used_set]
                        possible_games = min(len(av200) // 2, len(av400) // 2, len(av600) // 2)
                    except Exception as tm_e:
                        print(f"tamtheel load error: {tm_e}")
                        possible_games = 999
                    structure[group_name].append({
                        "name": "التمثيل 🎭",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_tamtheel": True,
                        "questions": [{"type": "tamtheel"}]
                    })
                    continue

                # ── CITY GUESSER: cityguesser_data.json ──────────────────────
                if json_file.stem == "cityguesser_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_cg = smart_load_json(json_file)
                        total  = len(raw_cg) if isinstance(raw_cg, list) else 0
                        cg_used_doc = used_q_col.find_one({"user_id": user_id})
                        cg_used     = cg_used_doc.get("used", {}) if cg_used_doc else {}
                        cg_used_set = set(cg_used.get(file_key, []))
                        cg_available = [i for i in range(total) if i not in cg_used_set]
                        possible_games = max(len(cg_available) // 6, 1)
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name":            "🏙️ City Guesser",
                        "file":            file_key,
                        "possible_games":  possible_games,
                        "is_city_guesser": True,
                        "questions":       [{"type": "city_guesser"}]
                    })
                    continue

                # ── TIMEGUSSER: timeguessr_data.json ─────────────────────────
                if json_file.stem == "timeguessr_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_tg      = smart_load_json(json_file)
                        tg_used_doc = used_q_col.find_one({"user_id": user_id})
                        tg_used     = tg_used_doc.get("used", {}) if tg_used_doc else {}
                        tg_used_set = set(tg_used.get(file_key, []))
                        tg_available = [i for i in range(len(raw_tg)) if i not in tg_used_set]
                        possible_games = max(len(tg_available) // 6, 0)
                    except Exception:
                        possible_games = 136  # 820 entries / 6
                    structure[group_name].append({
                        "name":            "⏳ TimeGusser",
                        "file":            file_key,
                        "possible_games":  possible_games,
                        "is_time_guesser": True,
                        "questions":       [{"type": "time_guesser"}]
                    })
                    continue

                # ── CONTEXTINHO: contextinho_data.json ────────────────────
                if json_file.stem == "contextinho_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        ctxi_index = _ctxi_load_index()
                        ctxi_used_doc = used_q_col.find_one({"user_id": user_id})
                        ctxi_used_set = set(ctxi_used_doc.get("used_contextinho", []) if ctxi_used_doc else [])
                        ctxi_available = len([e for e in ctxi_index if e["puzzle"] not in ctxi_used_set])
                        possible_games = ctxi_available // 4
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name": "🧠 Contextinho",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_contextinho": True,
                        "questions": [{"type": "contextinho", "points": 0}] * 4
                    })
                    continue


                # ── POSSESSION PLAY: possession_data.json ─────────────────────
                if json_file.stem == "possession_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name": "⚽ Possession Play",
                        "file": file_key,
                        "possible_games": 999,
                        "is_possession": True,
                        "questions": [{"type": "possession", "points": 600}] * 2
                    })
                    continue

                # ── BINGO: bingo_data.json ──────────────────────────────────
                if json_file.stem == "bingo_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name": "🎯 بينجو كرة القدم",
                        "file": file_key,
                        "possible_games": 999,
                        "is_bingo": True,
                        "questions": [{"type": "bingo", "points": 0}] * 4
                    })
                    continue

                # ── GEO BINGO: geo_bingo_data.json ──────────────────────────
                if json_file.stem == "geo_bingo_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name": "🌍 بينجو الجغرافيا",
                        "file": file_key,
                        "possible_games": 999,
                        "is_geo_bingo": True,
                        "questions": [{"type": "geo_bingo", "points": 0}] * 4
                    })
                    continue

                # ── GLOBLE: globle_data.json ────────────────────────────────
                if json_file.stem == "globle_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_gl = smart_load_json(json_file)
                        gl_data = raw_gl.get("questions", []) if isinstance(raw_gl, dict) else raw_gl
                        gl_used_doc = used_q_col.find_one({"user_id": user_id})
                        gl_used = gl_used_doc.get("used", {}) if gl_used_doc else {}
                        gl_used_set = set(gl_used.get(file_key, []))
                        gl_available = [i for i in range(len(gl_data)) if i not in gl_used_set]
                        possible_games = len(gl_available) // 4
                    except Exception:
                        possible_games = 999
                    gl_display = raw_gl.get("name", "🌍 Globle") if isinstance(raw_gl, dict) else "🌍 Globle"
                    structure[group_name].append({
                        "name": gl_display,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_globle": True,
                        "questions": [{"type": "globle", "points": 0}] * 4
                    })
                    continue

                # ── CHRONO EXPLORER: chrono_explorer_data.json ──────────────────────
                if json_file.stem == "chrono_explorer_data":
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        ce_folder = BASE_DIR / "static" / "chrono_explorer"
                        ce_files  = list(ce_folder.glob("*.geojson")) if ce_folder.exists() else []
                        ce_ids    = []
                        for cf in ce_files:
                            try:
                                raw_cf = smart_load_json(cf)
                                fid = raw_cf.get("id") or (raw_cf.get("properties") or {}).get("id") or cf.stem
                                ce_ids.append(fid)
                            except Exception:
                                ce_ids.append(cf.stem)
                        ce_used_doc  = used_q_col.find_one({"user_id": user_id})
                        ce_used_set  = set(ce_used_doc.get("used_chrono_explorer", []) if ce_used_doc else [])
                        ce_available = [fid for fid in ce_ids if fid not in ce_used_set]
                        possible_games = len(ce_available) // 4
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name":                 "⏰ Chrono Explorer",
                        "file":                 file_key,
                        "possible_games":       possible_games,
                        "is_chrono_explorer":   True,
                        "questions":            [{"type": "chrono_explorer", "points": 0}] * 4
                    })
                    continue

                # ── ECG MASTERY: ecg_game.json ────────────────────────────────────
                # البيانات (105 حالة) embedded في cardiac-ecg-game.html.
                # الـ JSON هو trigger بس — نتتبع الـ used IDs في ecg_used_ids بالـ user doc.
                if json_file.stem == "ecg_game":
                    ECG_TOTAL_CONDITIONS  = 105
                    ECG_BUTTONS_PER_GAME  = 4
                    try:
                        ecg_user_doc  = users_col.find_one({"_id": user_id}) if user_id else None
                        ecg_used_cnt  = len(ecg_user_doc.get("ecg_used_ids", []) if ecg_user_doc else [])
                        ecg_remaining = ECG_TOTAL_CONDITIONS - ecg_used_cnt
                        if ecg_remaining < ECG_BUTTONS_PER_GAME:
                            ecg_remaining = ECG_TOTAL_CONDITIONS   # reset لما يخلص الـ pool
                        possible_games = ecg_remaining // ECG_BUTTONS_PER_GAME
                    except Exception:
                        possible_games = ECG_TOTAL_CONDITIONS // ECG_BUTTONS_PER_GAME  # 26
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name":           "❤️ ECG Mastery",
                        "file":           file_key,
                        "possible_games": possible_games,
                        "is_ecg_game":    True,
                        "questions":      [{"type": "ecg_game", "points": 0}] * ECG_BUTTONS_PER_GAME
                    })
                    continue

                # ── ACUTE ABDOMEN: abdomen_game.json ─────────────────────────────
                # البيانات (100 حالة) embedded في Acute_abdomen.html.
                # الـ JSON هو trigger بس — نتتبع الـ used IDs في abdomen_used_ids.
                if json_file.stem == "abdomen_game":
                    ABD_TOTAL_CASES      = 190
                    ABD_BUTTONS_PER_GAME = 2
                    try:
                        abd_user_doc  = users_col.find_one({"_id": user_id}) if user_id else None
                        abd_used_cnt  = len(abd_user_doc.get("abdomen_used_ids", []) if abd_user_doc else [])
                        abd_remaining = ABD_TOTAL_CASES - abd_used_cnt
                        if abd_remaining < ABD_BUTTONS_PER_GAME:
                            abd_remaining = ABD_TOTAL_CASES   # reset لما يخلص الـ pool
                        possible_games = abd_remaining // ABD_BUTTONS_PER_GAME
                    except Exception:
                        possible_games = ABD_TOTAL_CASES // ABD_BUTTONS_PER_GAME  # 50
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name":             "🫁 Medicine Simulator",
                        "file":             file_key,
                        "possible_games":   possible_games,
                        "is_abdomen_game":  True,
                        "questions":        [{"type": "abdomen_game", "points": 0}] * ABD_BUTTONS_PER_GAME
                    })
                    continue

                # ── MAPGAME: mapgame_data.json ─────────────────────────────────────
                # Quiz data (1000 quizzes) is embedded in index.html, NOT in the JSON file.
                # The JSON file is just a trigger. Track usage in MongoDB with a fixed key.
                if json_file.stem == "mapgame_data":
                    MG_TOTAL_QUIZZES = 1000
                    MG_QUIZZES_PER_GAME = 4
                    try:
                        mg_used_doc = used_q_col.find_one({"user_id": user_id})
                        mg_used     = mg_used_doc.get("used", {}) if mg_used_doc else {}
                        mg_used_cnt = len(mg_used.get("mapgame_embedded", []))
                        mg_remaining = MG_TOTAL_QUIZZES - mg_used_cnt
                        if mg_remaining < MG_QUIZZES_PER_GAME:
                            mg_remaining = MG_TOTAL_QUIZZES  # pool reset
                        possible_games = mg_remaining // MG_QUIZZES_PER_GAME
                    except Exception:
                        possible_games = MG_TOTAL_QUIZZES // MG_QUIZZES_PER_GAME  # 250
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    structure[group_name].append({
                        "name": "🗺️ MapGame",
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_mapgame": True,
                        "questions": [{"type": "mapgame", "points": 0}] * 4
                    })
                    continue

                # ── WHAT'S MY VALUE: value_*.json ─────────────────────────────────
                if json_file.stem.startswith("value_"):
                    league_raw     = json_file.stem[len("value_"):]
                    league_display = league_raw.replace("_", " ").title()
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_wmv  = smart_load_json(json_file)
                        players  = raw_wmv if isinstance(raw_wmv, list) else raw_wmv.get("players", [])
                        possible_games = max(len(players) // 10, 1) if players else 999
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name"           : f"💰 {league_display}",
                        "file"           : file_key,
                        "possible_games" : possible_games,
                        "is_wmv"         : True,
                        "questions"      : [{"type": "wmv", "points": 0}] * 4
                    })
                    continue

                # ── WHAT'S MY HEIGHT: height_*.json ───────────────────────────────
                if json_file.stem.startswith("height_"):
                    league_raw     = json_file.stem[len("height_"):]
                    league_display = league_raw.replace("_", " ").title()
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/")
                    try:
                        raw_wmh  = smart_load_json(json_file)
                        players  = raw_wmh if isinstance(raw_wmh, list) else raw_wmh.get("players", [])
                        possible_games = max(len(players) // 10, 1) if players else 999
                    except Exception:
                        possible_games = 999
                    structure[group_name].append({
                        "name"           : f"📏 {league_display}",
                        "file"           : file_key,
                        "possible_games" : possible_games,
                        "is_wmh"         : True,
                        "questions"      : [{"type": "wmh", "points": 0}] * 4
                    })
                    continue

                if json_file.name.endswith("_data.json"):
                    continue

                try:
                    data = smart_load_json(json_file)
                    if "questions" not in data:
                        continue
                    category_name = data.get("category", json_file.stem)
                    all_q = data.get("questions", [])

                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/") 
                    used_indices = set(used.get(file_key, []))

                    is_lineup = any(q.get("type") == "lineup" for q in all_q[:3])
                    is_diagnosis = any(q.get("type") == "diagnosis_clues" for q in all_q[:3])
                    if is_lineup:
                        available_lineups = [i for i, q in enumerate(all_q) if i not in used_indices]
                        possible_games = len(available_lineups) // 2
                    elif is_diagnosis:
                        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
                        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
                        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
                        possible_games = min(len(available_200) // 2, len(available_400) // 2, len(available_600) // 2)
                    else:
                        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
                        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
                        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
                        possible_games = min(len(available_200) // 2, len(available_400) // 2, len(available_600) // 2)

                    structure[group_name].append({
                        "name": category_name,
                        "file": file_key,
                        "possible_games": possible_games
                    })
                except Exception as e:
                    print(f"Error reading {json_file}: {e}")

    return structure


def pick_questions_for_category(file_rel_path, user_id):
    # ── TRAVLE: travle_data.json ──────────────────────────────────────
    if Path(file_rel_path).stem == "travle_data":
        full_path = BASE_DIR / file_rel_path
        all_routes = smart_load_json(full_path)
        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        
        available = [i for i in range(len(all_routes)) if i not in used_set]
        if len(available) < 4:
            available = list(range(len(all_routes)))
            used[file_key] = []
            
        chosen_indices = random.sample(available, 4)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen_indices)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)
        
        questions = []
        for idx in chosen_indices:
            route = all_routes[idx]
            questions.append({
                "type": "travle",
                "points": 600,
                "index": idx,
                "start": route["start"],
                "target": route["target"],
                "dist": route["dist"]
            })
        return {
            "category": "🧭 Travle",
            "questions": questions
        }

    # ── TRAVLE-SPECIAL: travle_special_data.json ──────────────────────
    if Path(file_rel_path).stem == "travle_special_data":
        full_path = BASE_DIR / file_rel_path
        all_routes = smart_load_json(full_path)
        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        
        available = [i for i in range(len(all_routes)) if i not in used_set]
        if len(available) < 4:
            available = list(range(len(all_routes)))
            used[file_key] = []
            
        chosen_indices = random.sample(available, 4)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen_indices)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)
        
        questions = []
        for idx in chosen_indices:
            route = all_routes[idx]
            questions.append({
                "type": "travle_special",
                "points": 600,
                "index": idx,
                "start": route["start"],
                "target": route["target"],
                "avoid": route["avoid"],
                "dist": route["dist"]
            })
        return {
            "category": "🧭🔥 Travle - Special",
            "questions": questions
        }

    # ── GUESS THE NUMBER: guess_number_data.json ─────────────────────────
    if Path(file_rel_path).stem == "guess_number_data":
        full_path = BASE_DIR / file_rel_path
        all_q = smart_load_json(full_path)

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        available = [i for i in range(len(all_q)) if i not in used_set]
        if len(available) < 4:
            available = list(range(len(all_q)))
            used[file_key] = []

        chosen = random.sample(available, 4)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for idx in chosen:
            q = all_q[idx]
            questions.append({
                "type": "guess_number",
                "points": 500,
                "index": idx,
                "id": q.get("id"),
                "title": q.get("title"),
                "question": q.get("question"),
                "unit": q.get("unit"),
                "answer_exact": q.get("answer", {}).get("answer_exact"),
                "answer_explanation": q.get("answer", {}).get("answer_explanation", ""),
                "learn_more": q.get("answer", {}).get("learn_more", []),
                "images": q.get("images", [])
            })
        return {"category": "🔢 Guess Number", "questions": questions}

    # ── RACE GUESSER: race_guesser.json ──────────────────────────────────────
    if Path(file_rel_path).stem == "race_guesser":
        full_path = BASE_DIR / file_rel_path
        raw_rg = smart_load_json(full_path)
        rg_qs  = raw_rg.get("questions", []) if isinstance(raw_rg, dict) else raw_rg
        cat_name = raw_rg.get("category", "🧬 خمّن العرق") if isinstance(raw_rg, dict) else "🧬 خمّن العرق"
        # Return all 6 questions as-is — race data is loaded dynamically from DB
        questions = []
        for idx, q in enumerate(rg_qs):
            qc = q.copy()
            qc["index"] = idx
            questions.append(qc)
        return {
            "category": cat_name,
            "questions": questions
        }

    if Path(file_rel_path).stem == "tiki_data":
        return {
            "category": "XO - Football ⚽",
            "questions": [
                {"type": "tiki", "points": 0},
                {"type": "tiki", "points": 0},
                {"type": "tiki", "points": 0},
            ]
        }

    # ── BINGO: bingo_data.json ──────────────────────────────────────────
    if Path(file_rel_path).stem == "bingo_data":
        return {
            "category": "🎯 بينجو كرة القدم",
            "questions": [{"type": "bingo", "points": 0}] * 4
        }

    # ── GEO BINGO: geo_bingo_data.json ──────────────────────────────────
    if Path(file_rel_path).stem == "geo_bingo_data":
        return {
            "category": "🌍 بينجو الجغرافيا",
            "questions": [{"type": "geo_bingo", "points": 0}] * 4
        }

    # ── XO-GEOGRAPHY: xo_geography.json ──────────────────────────────────────
    if Path(file_rel_path).stem == "xo_geography":
        full_path = BASE_DIR / file_rel_path
        try:
            raw = smart_load_json(full_path)
            cat_name = raw.get("category", "XO - Geography 🌍") if isinstance(raw, dict) else "XO - Geography 🌍"
            num_rounds = len(raw.get("questions", [])) if isinstance(raw, dict) else 3
            num_rounds = max(num_rounds, 1)
        except Exception:
            cat_name = "XO - Geography 🌍"
            num_rounds = 3
        return {
            "category": cat_name,
            "questions": [{"type": "xo_geography", "points": 0} for _ in range(num_rounds)]
        }

    # ── GEO GUESSER: final_merged_locations.json ──────────────────────────
    if Path(file_rel_path).stem == "final_merged_locations":
        full_path = BASE_DIR / file_rel_path
        all_locations = smart_load_json(full_path)
        if not isinstance(all_locations, list):
            return None

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        available = [i for i in range(len(all_locations)) if i not in used_set]
        if len(available) < 6:
            # Reset if exhausted
            available = list(range(len(all_locations)))
            used[file_key] = []

        chosen_indices = random.sample(available, 6)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen_indices)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for rank, idx in enumerate(chosen_indices):
            loc = all_locations[idx]
            points = 600  # all geo_guesser questions are 600 pts
            questions.append({
                "type": "geo_guesser",
                "points": points,
                "index": idx,
                "image_id": loc.get("image_id", ""),
                "lat": loc.get("lat", 0),
                "lng": loc.get("lng", 0),
                "city": loc.get("city", ""),
                "city_ar": loc.get("city", ""),
                "q": "أين صُوِّرت هذه الصورة؟ حدد الموقع على الخريطة",
                "a": loc.get("city", ""),
            })

        return {
            "category": "🌍 Geo Guesser",
            "questions": questions
        }

    # ── CITY GUESSER: cityguesser_data.json ──────────────────────────────
    if Path(file_rel_path).stem == "cityguesser_data":
        full_path   = BASE_DIR / file_rel_path
        all_cities  = smart_load_json(full_path)   # list of dicts
        if not isinstance(all_cities, list):
            return None

        used_doc = used_q_col.find_one({"user_id": user_id})
        used     = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        available = [i for i in range(len(all_cities)) if i not in used_set]
        if len(available) < 6:
            # Pool exhausted — reset gracefully
            available      = list(range(len(all_cities)))
            used[file_key] = []

        chosen_indices = random.sample(available, 6)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen_indices)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for idx in chosen_indices:
            city = all_cities[idx]
            questions.append({
                "type":         "city_guesser",
                "points":       600,
                "index":        idx,
                "city_name":    city.get("city_name", ""),
                "admin1":       city.get("admin1", ""),
                "country_code": city.get("country_code", ""),
                "lat":          city.get("lat", 0),
                "lng":          city.get("lon", 0),   # cityguesser_data uses "lon" not "lng"
                "url":          city.get("url", ""),
            })

        return {
            "category": "🏙️ City Guesser",
            "questions": questions
        }

    # ── TIMEGUSSER: timeguessr_data.json ──────────────────────────────
    if Path(file_rel_path).stem == "timeguessr_data":
        full_path   = BASE_DIR / file_rel_path
        all_entries = smart_load_json(full_path)   # list of 820 dicts

        used_doc = used_q_col.find_one({"user_id": user_id})
        used     = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        available = [i for i in range(len(all_entries)) if i not in used_set]
        if len(available) < 6:
            # Pool exhausted — reset gracefully
            available      = list(range(len(all_entries)))
            used[file_key] = []

        chosen_indices = random.sample(available, 6)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen_indices)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for idx in chosen_indices:
            entry = all_entries[idx]
            questions.append({
                "type":        "time_guesser",
                "points":      600,
                "index":       idx,
                "image_url":   entry.get("URL", ""),
                "lat":         entry.get("Location", {}).get("lat", 0),
                "lng":         entry.get("Location", {}).get("lng", 0),
                "year":        int(entry.get("Year", 1990)),
                "country":     entry.get("Country", ""),
                "description": entry.get("Description", ""),
            })

        return {
            "category":  "⏳ TimeGusser",
            "questions": questions
        }

    # ── GLOBLE: globle_data.json ────────────────────────────────────────
    if Path(file_rel_path).stem == "globle_data":
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)
        all_q = raw.get("questions", []) if isinstance(raw, dict) else raw

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        available = [i for i in range(len(all_q)) if i not in used_set]
        if len(available) < 4:
            available = list(range(len(all_q)))
            used[file_key] = []

        chosen = random.sample(available, 4)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for idx in chosen:
            q = all_q[idx]
            questions.append({
                "type": "globle",
                "points": 0,
                "index": idx,
                "country": q["country"],
                "country_ar": q.get("country_ar", q["country"]),
            })
        return {"category": "🌍 Globle", "questions": questions}

    # ── MAPGAME ──────────────────────────────────────────────────────────
    if Path(file_rel_path).stem == "mapgame_data":
        # Quiz data is embedded in the browser (MG_QUIZZES, 1000 entries).
        # We only track how many have been used so possible_games stays accurate.
        MG_TOTAL_QUIZZES    = 1000
        MG_QUIZZES_PER_GAME = 4
        try:
            used_doc  = used_q_col.find_one({"user_id": user_id})
            used      = used_doc.get("used", {}) if used_doc else {}
            used_list = used.get("mapgame_embedded", [])
            if len(used_list) + MG_QUIZZES_PER_GAME > MG_TOTAL_QUIZZES:
                used_list = []  # reset pool
            # Record that 4 more quizzes are being consumed (indices are chosen client-side)
            new_used_count = len(used_list) + MG_QUIZZES_PER_GAME
            used["mapgame_embedded"] = list(range(new_used_count))  # just track count
            used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)
        except Exception:
            pass  # non-fatal

        return {
            "category": "🗺️ MapGame",
            "questions": [
                {"type": "mapgame", "points": 0}
                for _ in range(MG_QUIZZES_PER_GAME)
            ]
        }

    # ── WHAT'S MY VALUE ─────────────────────────────────────────────────
    if Path(file_rel_path).stem.startswith("value_"):
        league_raw     = Path(file_rel_path).stem[len("value_"):]
        league_display = league_raw.replace("_", " ").title()
        return {
            "category" : f"💰 {league_display}",
            "questions" : [
                {"type": "wmv", "points": 0, "league_file": file_rel_path, "round_idx": i}
                for i in range(4)
            ]
        }

    # ── WHAT'S MY HEIGHT ────────────────────────────────────────────────
    if Path(file_rel_path).stem.startswith("height_"):
        league_raw     = Path(file_rel_path).stem[len("height_"):]
        league_display = league_raw.replace("_", " ").title()
        return {
            "category" : f"📏 {league_display}",
            "questions" : [
                {"type": "wmh", "points": 0, "league_file": file_rel_path, "round_idx": i}
                for i in range(4)
            ]
        }

    # ── CONTEXTINHO ────────────────────────────────────────────────────
    if Path(file_rel_path).stem == "contextinho_data":
        index = _ctxi_load_index()
        if not index:
            return None
        used_doc  = used_q_col.find_one({"user_id": user_id})
        used_set  = set(used_doc.get("used_contextinho", []) if used_doc else [])
        available = [e for e in index if e["puzzle"] not in used_set]
        if len(available) < 4:
            available = list(index)
            used_q_col.update_one({"user_id": user_id}, {"$set": {"used_contextinho": []}}, upsert=True)
        chosen = random.sample(available, min(4, len(available)))
        puzzle_nums = [e["puzzle"] for e in chosen]
        used_q_col.update_one(
            {"user_id": user_id},
            {"$addToSet": {"used_contextinho": {"$each": puzzle_nums}}},
            upsert=True
        )
        questions = [
            {"type": "contextinho", "points": 0, "puzzle_num": num,
             "total_players": next((e["total"] for e in index if e["puzzle"] == num), 5000),
             "q_label": str(i + 1)}
            for i, num in enumerate(puzzle_nums)
        ]
        return {"category": "🧠 Contextinho", "questions": questions}

    # ── CHRONO EXPLORER ────────────────────────────────────────────────────
    if Path(file_rel_path).stem == "chrono_explorer_data":
        ce_folder = BASE_DIR / "static" / "chrono_explorer"
        ce_files  = list(ce_folder.glob("*.geojson")) if ce_folder.exists() else []
        if not ce_files:
            return None

        ce_entries = []
        for cf in ce_files:
            try:
                raw_cf = smart_load_json(cf)
                fid = raw_cf.get("id") or (raw_cf.get("properties") or {}).get("id") or cf.stem
                ce_entries.append({
                    "id":   fid,
                    "file": "static/chrono_explorer/" + cf.name
                })
            except Exception:
                pass

        if len(ce_entries) < 4:
            return None

        used_doc  = used_q_col.find_one({"user_id": user_id})
        used_set  = set(used_doc.get("used_chrono_explorer", []) if used_doc else [])
        available = [e for e in ce_entries if e["id"] not in used_set]

        if len(available) < 4:
            # Reset used list and start fresh
            available = list(ce_entries)
            used_q_col.update_one(
                {"user_id": user_id},
                {"$set": {"used_chrono_explorer": []}},
                upsert=True
            )

        chosen      = random.sample(available, min(4, len(available)))
        chosen_ids  = [e["id"] for e in chosen]
        used_q_col.update_one(
            {"user_id": user_id},
            {"$addToSet": {"used_chrono_explorer": {"$each": chosen_ids}}},
            upsert=True
        )

        questions = [
            {
                "type":    "chrono_explorer",
                "points":  0,
                "file":    e["file"],
                "id":      e["id"],
                "q_label": str(i + 1)
            }
            for i, e in enumerate(chosen)
        ]
        return {"category": "⏰ Chrono Explorer", "questions": questions}

    # ── ECG MASTERY: ecg_game.json ──────────────────────────────────────
    # البيانات embedded في الـ HTML — مش محتاجين نقرأ حاجة من الـ JSON.
    # بس لازم نرجع 4 أسئلة عشان start_game يقبلها.
    if Path(file_rel_path).stem == "ecg_game":
        full_path = BASE_DIR / file_rel_path
        try:
            raw     = smart_load_json(full_path)
            cat_name = raw.get("category", "❤️ ECG Mastery") if isinstance(raw, dict) else "❤️ ECG Mastery"
        except Exception:
            cat_name = "❤️ ECG Mastery"
        return {
            "category": cat_name,
            "questions": [{"type": "ecg_game", "points": 0}] * 4
        }

    # ── ACUTE ABDOMEN: abdomen_game.json ────────────────────────────────
    if Path(file_rel_path).stem == "abdomen_game":
        full_path = BASE_DIR / file_rel_path
        try:
            raw      = smart_load_json(full_path)
            cat_name = raw.get("category", "🫁 Medicine Simulator") if isinstance(raw, dict) else "🫁 Medicine Simulator"
        except Exception:
            cat_name = "🫁 Medicine Simulator"
        return {
            "category": cat_name,
            "questions": [{"type": "abdomen_game", "points": 0}] * 2
        }

    if Path(file_rel_path).stem == "possession_data":
        return {
            "category": "⚽ Possession Play",
            "questions": [
                {"type": "possession", "points": 600, "round": 1},
                {"type": "possession", "points": 600, "round": 2}
            ]
        }


    # ── SQUAD PHOTO: squads_cloudinary.json ──────────────────────────
    if Path(file_rel_path).stem == "squads_cloudinary":
        full_path = BASE_DIR / file_rel_path
        raw_sq = smart_load_json(full_path)
        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        available = [i for i in range(len(raw_sq)) if i not in used_set]
        if len(available) < 2:
            return None
        chosen = random.sample(available, 2)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)
        questions = []
        for idx in chosen:
            sq = raw_sq[idx]
            questions.append({
                "type": "squad_photo",
                "points": 0,
                "index": idx,
                "question": sq.get("question", ""),
                "image": sq.get("image", ""),
                "squad_players": sq.get("squad_players", [])
            })
        return {
            "category": "صورة التشكيلة 📸⚽",
            "questions": questions
        }

    # Dynamic: أي فايل اسمه topten*_data يتعامل معاه كـ topten category
    _stem = Path(file_rel_path).stem
    if _stem.startswith("topten") and _stem.endswith("_data"):
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)
        # بيدعم format قديم (array) أو جديد (dict فيه "name" و "questions")
        if isinstance(raw, dict):
            display_name = raw.get("name", "Top Ten 🔢")
            all_q = raw.get("questions", [])
        else:
            display_name = "Football Top Ten ⚽🔢"
            all_q = raw
        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        available = [i for i in range(len(all_q)) if i not in used_set]
        if len(available) < 3:
            return None
        chosen = random.sample(available, 3)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)
        questions = []
        for idx in chosen:
            q = all_q[idx].copy()
            q["index"] = idx
            q["type"] = "topten"
            q["points"] = 0
            questions.append(q)
        return {
            "category": display_name,
            "questions": questions
        }

    # ── GUESS WORK (movie_questions / show_questions) ─────────────────
    if _stem in ("movie_questions", "show_questions"):
        subtype   = "movie" if _stem == "movie_questions" else "show"
        full_path = BASE_DIR / file_rel_path
        raw       = smart_load_json(full_path)
        all_gw    = raw if isinstance(raw, list) else raw.get("questions", [])

        used_doc = used_q_col.find_one({"user_id": user_id})
        used     = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        available = [i for i in range(len(all_gw)) if i not in used_set]

        if len(available) < 4:
            available = list(range(len(all_gw)))
            used[file_key] = []

        chosen = random.sample(available, 4)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        answer_key = "movie_name" if subtype == "movie" else "show_name"
        questions  = []
        for idx in chosen:
            item = all_gw[idx]
            questions.append({
                "type":        "guess_work",
                "subtype":     subtype,
                "points":      600,
                "answer":      item.get(answer_key, ""),
                "frames":      item.get("frames", []),
                "frame_count": item.get("frame_count", 6 if subtype == "movie" else 10),
                "index":       idx,
            })

        emoji    = "🎬" if subtype == "movie" else "📺"
        cat_name = f"خمن الفيلم {emoji}" if subtype == "movie" else f"خمن المسلسل {emoji}"
        return {"category": cat_name, "questions": questions}

    # ── CRIME GUESS ────────────────────────────────────────────────────
    if _stem.startswith("crime_guess"):
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)
        all_q = raw if isinstance(raw, list) else raw.get("questions", [])

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        available = [i for i in range(len(all_q)) if i not in used_set]

        if len(available) < 20:
            available = list(range(len(all_q)))
            used[file_key] = []

        chosen = random.sample(available, 20)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        round_labels = ['الأولى', 'الثانية', 'الثالثة', 'الرابعة']
        questions = []
        for r in range(4):
            round_qs = []
            for idx in chosen[r * 5:(r + 1) * 5]:
                q = all_q[idx].copy()
                q["index"] = idx
                round_qs.append(q)
            questions.append({
                "type": "crime",
                "points": 0,
                "round_num": r + 1,
                "round_label": round_labels[r],
                "questions": round_qs,
            })

        return {
            "category": "LinkedIn أم Interpol؟ 🔍",
            "questions": questions
        }

    # ── MCQ ───────────────────────────────────────────────────────────────
    if _stem.startswith("mcq"):
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)
        if isinstance(raw, dict):
            display_name = raw.get("name", "MCQ ⚡")
            all_q = raw.get("questions", [])
        else:
            display_name = "MCQ ⚡"
            all_q = raw

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))
        available = [i for i in range(len(all_q)) if i not in used_set]

        if len(available) < 40:
            return None

        chosen = random.sample(available, 40)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        # قسّم الـ 40 سؤال على 4 جولات مستقلة — كل جولة زرار منفصل على البورد
        round_labels = ['الأولى', 'الثانية', 'الثالثة', 'الرابعة']
        questions = []
        for r in range(4):
            round_qs = []
            for idx in chosen[r * 10:(r + 1) * 10]:
                rq = all_q[idx].copy()
                rq["index"] = idx
                round_qs.append(rq)
            questions.append({
                "type": "mcq",
                "points": 0,
                "round_num": r + 1,
                "round_label": round_labels[r],
                "questions": round_qs,
            })

        return {
            "category": display_name,
            "questions": questions   # 4 items, واحدة لكل جولة
        }

    # ── TAMTHEEL 🎭 ────────────────────────────────────────────────────
    if _stem.startswith("tamtheel"):
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)
        all_tm = raw.get("questions", []) if isinstance(raw, dict) else []
        category_name = raw.get("category", "التمثيل 🎭") if isinstance(raw, dict) else "التمثيل 🎭"

        used_doc = used_q_col.find_one({"user_id": user_id})
        used = used_doc.get("used", {}) if used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(used.get(file_key, []))

        av200 = [i for i, q in enumerate(all_tm) if q.get("points") == 200 and i not in used_set]
        av400 = [i for i, q in enumerate(all_tm) if q.get("points") == 400 and i not in used_set]
        av600 = [i for i, q in enumerate(all_tm) if q.get("points") == 600 and i not in used_set]

        if len(av200) < 2 or len(av400) < 2 or len(av600) < 2:
            return None

        chosen = random.sample(av200, 2) + random.sample(av400, 2) + random.sample(av600, 2)
        used.setdefault(file_key, [])
        used[file_key].extend(chosen)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used": used}}, upsert=True)

        questions = []
        for idx in chosen:
            q = all_tm[idx].copy()
            q["index"] = idx
            questions.append(q)

        return {
            "category": category_name,
            "questions": questions
        }

    # ── KNOW ME ────────────────────────────────────────────────────────
    if _stem.startswith("know_me") or _stem.startswith("deeerby_score_it"):
        full_path = BASE_DIR / file_rel_path
        raw = smart_load_json(full_path)

        # دعم format جديد (dict فيه "name" و "questions") أو قديم (array)
        if isinstance(raw, dict):
            km_category_name = raw.get("name", "تعرفني ولا لا؟ 🧠")
            raw_list = raw.get("questions", [])
        else:
            km_category_name = "تعرفني ولا لا؟ 🧠"
            raw_list = raw

        # تجميع الأسئلة حسب (subject_name, date_fetched, level)
        subjects = {}
        for item in raw_list:
            key = f"{item['subject_name']}||{item.get('date_fetched', '')}||{item['level']}"
            if key not in subjects:
                subjects[key] = {
                    "subject_name": item["subject_name"],
                    "subject_image": item.get("subject_image", ""),
                    "level": item["level"],
                    "qs": []
                }
            subjects[key]["qs"].append(item)

        # Used tracking في حقل منفصل used_km
        km_used_doc = used_q_col.find_one({"user_id": user_id})
        km_used = km_used_doc.get("used_km", {}) if km_used_doc else {}
        file_key = file_rel_path.replace("\\", "/")
        used_set = set(km_used.get(file_key, []))

        avail_l1 = [k for k, v in subjects.items() if v["level"] == 1 and k not in used_set]
        avail_l2 = [k for k, v in subjects.items() if v["level"] == 2 and k not in used_set]

        if len(avail_l1) < 2 or len(avail_l2) < 2:
            return None

        chosen_l1 = random.sample(avail_l1, 2)
        chosen_l2 = random.sample(avail_l2, 2)
        all_chosen_keys = chosen_l1 + chosen_l2  # [200a, 200b, 400a, 400b]

        # Mark as used
        km_used.setdefault(file_key, [])
        km_used[file_key].extend(all_chosen_keys)
        used_q_col.update_one({"user_id": user_id}, {"$set": {"used_km": km_used}}, upsert=True)

        point_values = [400, 400, 600, 600]
        questions = []
        for i, key in enumerate(all_chosen_keys):
            subj = subjects[key]
            sq_list = []
            for sq in subj["qs"]:
                sq_copy = sq.copy()
                answers = list(sq_copy.get("answers", []))
                random.shuffle(answers)
                sq_copy["answers"] = answers
                sq_list.append(sq_copy)
            random.shuffle(sq_list)
            questions.append({
                "type": "know_me",
                "points": point_values[i],
                "subject_name": subj["subject_name"],
                "subject_image": subj["subject_image"],
                "level": subj["level"],
                "sub_questions": sq_list,
                "index": i
            })

        return {
            "category": km_category_name,
            "questions": questions
        }

    full_path = BASE_DIR / file_rel_path
    data = smart_load_json(full_path)

    used_doc = used_q_col.find_one({"user_id": user_id})
    used = used_doc.get("used", {}) if used_doc else {}
    
    file_key = file_rel_path.replace("\\", "/")
    used_indices = set(used.get(file_key, []))

    all_q = data.get("questions", [])

    is_lineup = any(q.get("type") == "lineup" for q in all_q[:3])
    is_diagnosis = any(q.get("type") == "diagnosis_clues" for q in all_q[:3])
    if is_lineup:
        available = [i for i, q in enumerate(all_q) if i not in used_indices]
        if len(available) < 2:
            return None
        all_chosen = random.sample(available, 2)
    elif is_diagnosis:
        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
        if len(available_200) < 2 or len(available_400) < 2 or len(available_600) < 2:
            return None
        chosen_200 = random.sample(available_200, 2)
        chosen_400 = random.sample(available_400, 2)
        chosen_600 = random.sample(available_600, 2)
        all_chosen = chosen_200 + chosen_400 + chosen_600
    else:
        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]

        if len(available_200) < 2 or len(available_400) < 2 or len(available_600) < 2:
            return None

        chosen_200 = random.sample(available_200, 2)
        chosen_400 = random.sample(available_400, 2)
        chosen_600 = random.sample(available_600, 2)
        all_chosen = chosen_200 + chosen_400 + chosen_600

    used.setdefault(file_key, [])
    used[file_key].extend(all_chosen)
    
    used_q_col.update_one(
        {"user_id": user_id},
        {"$set": {"used": used}},
        upsert=True
    )

    questions = []
    for idx in all_chosen:
        q = all_q[idx].copy()
        q["index"] = idx
        questions.append(q)

    return {
        "category": data.get("category", ""),
        "questions": questions
    }


@app.route("/static/images/<filename>")
def serve_image(filename):
    return send_from_directory(BASE_DIR / "static" / "images", filename)

# ── Chrono Explorer GeoJSON serving ─────────────────
@app.route("/api/chrono/<path:filename>")
def serve_chrono_geojson(filename):
    """Serve GeoJSON files for Chrono Explorer — direct file read for Vercel compatibility."""
    from flask import Response
    # Try multiple root candidates (handles Vercel serverless CWD differences)
    candidates = [
        Path(__file__).parent / "static" / "chrono_explorer" / filename,
        BASE_DIR / "static" / "chrono_explorer" / filename,
        Path(".") / "static" / "chrono_explorer" / filename,
    ]
    for fp in candidates:
        if fp.exists():
            try:
                return Response(fp.read_text(encoding="utf-8"), mimetype="application/json")
            except Exception as e:
                return jsonify({"error": f"Read error: {e}"}), 500
    # None found — return helpful debug info
    tried = [str(p) for p in candidates]
    return jsonify({"error": f"File not found: {filename}", "tried": tried}), 404

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ecg-game")
def ecg_game():
    """صفحة لعبة ECG Mastery — بتتفتح كـ overlay جوا الكويز"""
    return render_template("cardiac-ecg-game.html")


@app.route("/abdomen-game")
def abdomen_game():
    """صفحة لعبة Acute Abdomen — بتتفتح كـ overlay جوا الكويز"""
    return render_template("Acute_abdomen.html")


@app.route("/api/abdomen/used-ids", methods=["GET"])
def abdomen_get_used_ids():
    """جيب الـ case IDs اللي اليوزر ده لعبها في Acute Abdomen"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    ids = user.get("abdomen_used_ids", [])
    return jsonify({"ids": ids})


@app.route("/api/abdomen/used-ids", methods=["POST"])
def abdomen_add_used_id():
    """أضف case ID جديد بعد ما يخلص الـ case"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    case_id = data.get("caseId")
    if case_id is None:
        return jsonify({"error": "caseId required"}), 400
    users_col.update_one(
        {"_id": user["_id"]},
        {"$addToSet": {"abdomen_used_ids": int(case_id)}}
    )
    return jsonify({"ok": True})


@app.route("/api/ecg/used-ids", methods=["GET"])
def ecg_get_used_ids():
    """جيب الـ condition IDs اللي اليوزر ده لعبها قبل كده"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    ids = user.get("ecg_used_ids", [])
    return jsonify({"ids": ids})


@app.route("/api/ecg/used-ids", methods=["POST"])
def ecg_add_used_id():
    """أضف condition ID جديد لليوزر بعد ما يخلص الـ case"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    cond_id = data.get("condId")
    if cond_id is None:
        return jsonify({"error": "condId required"}), 400
    # $addToSet عشان متتكررش حتى لو اتبعتت أكتر من مرة
    users_col.update_one(
        {"_id": user["_id"]},
        {"$addToSet": {"ecg_used_ids": int(cond_id)}}
    )
    return jsonify({"ok": True})


@app.route("/actor")
def actor_reveal():
    """صفحة كشف اللاعب للممثل — بتتفتح لما يمسح الـ QR كود"""
    return render_template("tamtheel_reveal.html")


@app.route("/api/categories")
def get_categories():
    user = get_user_by_token()
    if not user: 
        return jsonify({"error": "Unauthorized"}), 401
        
    structure = get_categories_structure(user["_id"])
    return jsonify(structure)


@app.route("/api/start-game", methods=["POST"])
def start_game():
    user = get_user_by_token()
    if not user: 
        return jsonify({"error": "Unauthorized"}), 401
    
    data = request.json
    selected_files = data.get("selected_files", [])

    if len(selected_files) != 6:
        return jsonify({"error": "يجب اختيار 6 كاتيجوريز بالضبط"}), 400

    game_categories = []
    for file_path in selected_files:
        result = pick_questions_for_category(file_path, user["_id"])
        if result is None:
            return jsonify({"error": f"لا توجد أسئلة كافية في: {file_path}"}), 400
        game_categories.append(result)

    all_q_flat = []
    for ci, cat in enumerate(game_categories):
        for qi, q in enumerate(cat["questions"]):
            # استبعاد أسئلة MCQ من الـ double points
            if q.get("type") not in ("mcq", "crime", "time_guesser", "geo_guesser", "race_guesser", "city_guesser", "chrono_explorer", "ecg_game", "abdomen_game", "travle", "travle_special", "guess_number"):
                all_q_flat.append((ci, qi))

    double_index = random.choice(all_q_flat) if all_q_flat else (0, 0)

    return jsonify({
        "categories": game_categories,
        "double_points": {"cat_index": double_index[0], "q_index": double_index[1]}
    })


@app.route("/api/reset-category", methods=["POST"])
def reset_category():
    user = get_user_by_token()
    if not user: 
        return jsonify({"error": "Unauthorized"}), 401
    
    data = request.json
    file_key = data.get("file").replace("\\", "/")
    
    used_doc = used_q_col.find_one({"user_id": user["_id"]})
    if used_doc and "used" in used_doc and file_key in used_doc["used"]:
        del used_doc["used"][file_key]
        used_q_col.update_one({"user_id": user["_id"]}, {"$set": {"used": used_doc["used"]}})
        
    return jsonify({"success": True})


@app.route("/api/refund-questions", methods=["POST"])
def refund_questions():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    refund_data = data.get("refund_data", [])
    if not refund_data:
        return jsonify({"success": True})
    used_doc = used_q_col.find_one({"user_id": user["_id"]})
    used = used_doc.get("used", {}) if used_doc else {}
    for item in refund_data:
        file_key = item.get("file", "").replace("\\", "/")
        index = item.get("index")
        if file_key in used and index in used[file_key]:
            used[file_key].remove(index)
    used_q_col.update_one({"user_id": user["_id"]}, {"$set": {"used": used}}, upsert=True)
    return jsonify({"success": True})


# ==========================================
# Routes: Wager Sessions
# ==========================================
wager_sessions_col = db["wager_sessions"]

# ==========================================
# Routes: Drawing Rooms (فقرة الرسم 🎨)
# ==========================================
draw_rooms_col = db["draw_rooms"]

@app.route("/drawer")
def drawer_page():
    """صفحة الرسم على الموبايل — بتتفتح لما اللاعب يمسح الـ QR"""
    return render_template("rasm_drawer.html")

@app.route("/api/draw/stroke/<room_id>", methods=["POST"])
def draw_stroke(room_id):
    """اللاعب يبعت خطة رسم جديدة"""
    data = request.json or {}
    stroke = data.get("stroke")
    if not stroke:
        return jsonify({"ok": False, "error": "no stroke"})
    draw_rooms_col.update_one(
        {"room_id": room_id},
        {
            "$push": {"strokes": stroke},
            "$set":  {"updated_at": time.time()}
        },
        upsert=True
    )
    return jsonify({"ok": True})

@app.route("/api/draw/snapshot/<room_id>", methods=["POST"])
def draw_snapshot(room_id):
    """اللاعب يبعت صورة الـ canvas كاملة (JPEG مضغوط)"""
    data = request.json or {}
    snap = data.get("snap", "")
    if not snap:
        return jsonify({"ok": False})
    # زود الـ version counter عشان الشاشة تعرف لو فيه تحديث
    draw_rooms_col.update_one(
        {"room_id": room_id},
        {
            "$set":  {"snap": snap, "updated_at": time.time()},
            "$inc":  {"snap_version": 1}
        },
        upsert=True
    )
    return jsonify({"ok": True})

@app.route("/api/draw/poll/<room_id>")
def draw_poll(room_id):
    """الشاشة الرئيسية تستفسر عن آخر صورة"""
    client_ver = int(request.args.get("v", -1))
    doc = draw_rooms_col.find_one({"room_id": room_id}, {"snap": 1, "snap_version": 1})
    if not doc:
        return jsonify({"snap": None, "version": 0})
    ver = doc.get("snap_version", 0)
    # لو الـ version نفسه، ارجع بدون صورة توفيراً للـ bandwidth
    if ver == client_ver:
        return jsonify({"snap": None, "version": ver})
    return jsonify({"snap": doc.get("snap"), "version": ver})

@app.route("/api/draw/clear/<room_id>", methods=["POST"])
def draw_clear(room_id):
    """مسح الـ room لما السؤال يخلص"""
    draw_rooms_col.delete_one({"room_id": room_id})
    return jsonify({"ok": True})

@app.route("/api/wager/create", methods=["POST"])
def create_wager_session():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    session_id = str(uuid.uuid4())[:8].upper()
    wager_sessions_col.insert_one({
        "session_id": session_id,
        "user_id": user["_id"],
        "max_wager": data.get("max_wager", 1000),
        "team1_name": data.get("team1_name", "الفريق الأول"),
        "team2_name": data.get("team2_name", "الفريق الثاني"),
        "team1_score": data.get("team1_score", 0),
        "team2_score": data.get("team2_score", 0),
        "category": data.get("category", ""),
        "question": data.get("question", None),
        "wager1": None,
        "wager2": None,
        "answer1": None,
        "answer2": None,
        "created_at": time.time()
    })
    return jsonify({"session_id": session_id})


def _get_wager_session_or_404(session_id):
    session = wager_sessions_col.find_one({"session_id": session_id.upper()})
    if not session:
        return None, (jsonify({"error": "الجلسة غير موجودة أو انتهت"}), 404)
    return session, None


def _clean_team_value(team):
    try:
        team = int(team)
    except Exception:
        return None
    return team if team in (1, 2) else None


@app.route("/api/wager/submit-wager", methods=["POST"])
def submit_wager_only():
    data = request.json or {}
    session_id = (data.get("session_id") or "").upper()
    team = _clean_team_value(data.get("team"))
    if not session_id or not team:
        return jsonify({"error": "بيانات غير صالحة"}), 400

    session, err = _get_wager_session_or_404(session_id)
    if err:
        return err

    try:
        wager = int(data.get("wager", 0))
    except Exception:
        wager = 0
    max_w = session.get("max_wager", 1000)
    wager = max(0, min(max_w, wager))

    wager_sessions_col.update_one(
        {"session_id": session_id},
        {"$set": {f"wager{team}": wager}}
    )
    return jsonify({
        "success": True,
        "wager": wager,
        "question": session.get("question"),
        "category": session.get("category", ""),
        "max_wager": max_w,
    })


@app.route("/api/wager/submit-answer", methods=["POST"])
def submit_wager_answer():
    data = request.json or {}
    session_id = (data.get("session_id") or "").upper()
    team = _clean_team_value(data.get("team"))
    answer = str(data.get("answer", "")).strip()
    if not session_id or not team:
        return jsonify({"error": "بيانات غير صالحة"}), 400

    session, err = _get_wager_session_or_404(session_id)
    if err:
        return err

    if session.get(f"wager{team}") is None:
        return jsonify({"error": "يجب تأكيد الرهان أولاً"}), 400

    wager_sessions_col.update_one(
        {"session_id": session_id},
        {"$set": {f"answer{team}": answer}}
    )
    return jsonify({"success": True})


@app.route("/api/wager/submit", methods=["POST"])
def submit_wager():
    data = request.json or {}
    session_id = (data.get("session_id") or "").upper()
    team = _clean_team_value(data.get("team"))
    if not session_id or not team:
        return jsonify({"error": "بيانات غير صالحة"}), 400

    session, err = _get_wager_session_or_404(session_id)
    if err:
        return err

    try:
        wager = int(data.get("wager", 0))
    except Exception:
        wager = 0
    answer = str(data.get("answer", "")).strip()
    max_w = session.get("max_wager", 1000)
    wager = max(0, min(max_w, wager))

    wager_sessions_col.update_one(
        {"session_id": session_id},
        {"$set": {f"wager{team}": wager, f"answer{team}": answer}}
    )
    return jsonify({"success": True})


@app.route("/api/wager/status/<session_id>")
def wager_status(session_id):
    session = wager_sessions_col.find_one({"session_id": session_id.upper()}, {"_id": 0, "user_id": 0})
    if not session:
        return jsonify({"error": "الجلسة غير موجودة"}), 404
    both_ready = session.get("wager1") is not None and session.get("wager2") is not None
    both_answered = session.get("answer1") is not None and session.get("answer2") is not None
    return jsonify({
        "both_ready": both_ready,
        "both_answered": both_answered,
        "team1_ready": session.get("wager1") is not None,
        "team2_ready": session.get("wager2") is not None,
        "team1_answered": session.get("answer1") is not None,
        "team2_answered": session.get("answer2") is not None,
        "wager1": session.get("wager1") if session.get("wager1") is not None else None,
        "wager2": session.get("wager2") if session.get("wager2") is not None else None,
        "answer1": session.get("answer1") if both_answered else None,
        "answer2": session.get("answer2") if both_answered else None,
        "team1_name": session.get("team1_name"),
        "team2_name": session.get("team2_name"),
        "team1_score": session.get("team1_score"),
        "team2_score": session.get("team2_score"),
        "max_wager": session.get("max_wager", 1000),
        "category": session.get("category", ""),
        "question": session.get("question"),
    })


@app.route("/api/wager/delete/<session_id>", methods=["DELETE"])
def delete_wager_session(session_id):
    wager_sessions_col.delete_one({"session_id": session_id.upper()})
    return jsonify({"success": True})


@app.route("/wager")
def wager_page():
    return render_template("wager.html")


@app.route("/api/final-wager-question", methods=["POST"])
def final_wager_question():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    played_categories = data.get("played_categories", [])
    in_game_indices = data.get("in_game_indices", {})
    if not played_categories:
        return jsonify({"error": "لا توجد كاتيجوريز متاحة"}), 400

    used_doc = used_q_col.find_one({"user_id": user["_id"]})
    used = used_doc.get("used", {}) if used_doc else {}

    def try_get_question(file_key, cat_display_name):
        full_path = BASE_DIR / file_key
        try:
            cat_data = smart_load_json(full_path)
            all_q = cat_data.get("questions", [])
            used_indices = set(used.get(file_key, []))
            game_indices = set(in_game_indices.get(file_key, []))
            excluded = used_indices | game_indices
            available_600 = [
                (i, q) for i, q in enumerate(all_q)
                if q.get("points") == 600 and i not in excluded
            ]
            if available_600:
                idx, q = random.choice(available_600)
                q = q.copy()
                q["index"] = idx
                used.setdefault(file_key, [])
                used[file_key].append(idx)
                used_q_col.update_one({"user_id": user["_id"]}, {"$set": {"used": used}}, upsert=True)
                return {
                    "question": q,
                    "category": cat_data.get("category", cat_display_name),
                    "file": file_key
                }
        except Exception as e:
            print(f"Error in final_wager_question for {file_key}: {e}")
        return None

    cats_shuffled = list(played_categories)
    random.shuffle(cats_shuffled)

    def is_endgame_excluded(file_key):
        _fk_stem = Path(file_key).stem
        if _fk_stem == "tiki_data":
            return True
        if _fk_stem == "squads_cloudinary":
            return True
        if _fk_stem == "timeguessr_data":
            return True
        # أي topten*_data يتـexclude من الـ endgame wager
        if _fk_stem.startswith("topten") and _fk_stem.endswith("_data"):
            return True
        # know_me يتـexclude من الـ endgame wager
        if _fk_stem.startswith("know_me") or _fk_stem.startswith("deeerby_score_it"):
            return True
        try:
            cat_data = smart_load_json(BASE_DIR / file_key)
            all_q = cat_data.get("questions", [])
            return any(q.get("type") in ["lineup", "globe", "goal_sort", "jersey_number", "diagnosis_clues", "geo_guesser", "city_guesser"] for q in all_q[:6])
        except Exception:
            return False

    for cat in cats_shuffled:
        file_key = cat.get("file", "").replace("\\", "/")
        if is_endgame_excluded(file_key):
            continue
        result = try_get_question(file_key, cat.get("name", ""))
        if result:
            return jsonify(result)

    for cat in cats_shuffled:
        file_key = cat.get("file", "").replace("\\", "/")
        if is_endgame_excluded(file_key):
            continue
        full_path = BASE_DIR / file_key
        try:
            cat_data = smart_load_json(full_path)
            all_q = cat_data.get("questions", [])
            game_indices = set(in_game_indices.get(file_key, []))
            available_600 = [(i, q) for i, q in enumerate(all_q) if q.get("points") == 600 and i not in game_indices]
            if available_600:
                idx, q = random.choice(available_600)
                q = q.copy(); q["index"] = idx
                used.setdefault(file_key, [])
                if idx not in used[file_key]:
                    used[file_key].append(idx)
                used_q_col.update_one({"user_id": user["_id"]}, {"$set": {"used": used}}, upsert=True)
                return jsonify({"question": q, "category": cat_data.get("category", cat.get("name", "")), "file": file_key})
        except Exception as e:
            print(f"Error in final_wager_question fallback: {e}")

    return jsonify({"error": "لا توجد أسئلة ٦٠٠ متاحة للرهان في الكاتيجوريز المختارة"}), 400


# ==========================================

@app.route("/api/gemini-judge", methods=["POST"])
def ai_judge():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"error": "لم يتم العثور على مفتاح الـ API في الإعدادات"}), 500

    body = request.json
    guess = body.get("guess", "")
    remaining = body.get("remaining", [])
    judge_mode = body.get("judge_mode", "football")
    remaining_str = ", ".join(remaining)

    def _transliterate_ar_to_en(text):
        text = (text or "").strip().lower()
        ar_normalize = [
            ("أ","a"),("إ","a"),("آ","a"),("ة","h"),("ى","i"),("ئ","y"),("ؤ","w"),
            ("ث","s"),("ذ","z"),("ظ","z"),("ض","d"),("ص","s"),("ط","t"),
            ("خ","kh"),("غ","gh"),("ح","h"),("ش","sh"),("ع","a"),("ق","k"),
        ]
        for ar, en in ar_normalize:
            text = text.replace(ar, en)
        ar_to_en = {
            "ا":"a","ب":"b","ت":"t","ج":"j","د":"d","ر":"r","ز":"z","س":"s",
            "ف":"f","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w","ي":"i",
            "ء":"","ى":"i","ة":"","ـ":"",
        }
        result = "".join(ar_to_en.get(ch, ch) for ch in text)
        result = re.sub(r'(.)\1+', r'\1', result)
        result = re.sub(r'[^a-z0-9 ]', '', result)
        return re.sub(r'\s+', ' ', result).strip()

    def _phonetic_key(text):
        text = text.lower()
        subs = [
            (r'ou|oo', 'u'),(r'ei|ey', 'i'),(r'ai|ay', 'i'),(r'ph', 'f'),
            (r'ck', 'k'),(r'qu', 'k'),(r'gh', 'g'),(r'sch', 'sh'),
            (r'tch', 'ch'),(r'[aeiou]+', ''),(r'(.)\1+', r'\1'),
        ]
        for p, r in subs:
            text = re.sub(p, r, text)
        return re.sub(r'[^a-z]', '', text)

    HARD_NAMES = SHARED_HARD_NAMES  # unified Arabic→English dictionary

    def _lookup_hard_name(guess_ar, candidates):
        guess_clean = guess_ar.strip().lower()
        en_key = HARD_NAMES.get(guess_clean)
        if not en_key:
            guess_no_al = re.sub(r'^ال', '', guess_clean).strip()
            en_key = HARD_NAMES.get(guess_no_al)
        if not en_key:
            for word in guess_clean.split():
                en_key = HARD_NAMES.get(word)
                if en_key:
                    break
        if not en_key:
            return None
        for candidate in candidates:
            if en_key in candidate.lower():
                return candidate
        return None

    def _fuzzy_football(guess_raw, candidates):
        is_arabic = any('؀' <= ch <= 'ۿ' for ch in guess_raw)
        if is_arabic:
            hard = _lookup_hard_name(guess_raw, candidates)
            if hard:
                return hard

        guess_lower = guess_raw.strip().lower()
        for candidate in candidates:
            if guess_lower == candidate.strip().lower():
                return candidate
            parts = candidate.strip().lower().split()
            if guess_lower in parts and len(guess_lower) > 2:
                return candidate

        guess_en = _transliterate_ar_to_en(guess_raw) if is_arabic else guess_raw.lower()
        guess_key = _phonetic_key(guess_en)
        if not guess_key or len(guess_key) < 2:
            return None

        best_match, best_score = None, 0
        for candidate in candidates:
            cand_key = _phonetic_key(candidate)
            if not cand_key:
                continue
            if guess_key == cand_key:
                return candidate
            short, long_ = sorted([guess_key, cand_key], key=len)
            if short in long_ and len(short) / len(long_) > 0.75:
                score = len(short) / len(long_)
                if score > best_score:
                    best_score, best_match = score, candidate
            if abs(len(guess_key) - len(cand_key)) <= 2:
                common = sum(1 for a, b in zip(guess_key, cand_key) if a == b)
                score = common / max(len(guess_key), len(cand_key))
                if score >= 0.82 and score > best_score:
                    best_score, best_match = score, candidate

        return best_match if best_score > 0.78 else None

    def _norm_diag(text):
        text = (text or "").strip().lower()
        text = re.sub(r"[^a-z0-9\u0600-\u06ff\s]+", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    # ── Auto-detect if remaining answers are player names or diagnoses ──
    # If judge_mode is "diagnosis" but the answers look like footballer names, treat as player mode.
    def _looks_like_player_names(answers):
        """Heuristic: player names are short (1-4 words), no medical keywords."""
        medical_keywords = ["syndrome", "disease", "disorder", "infection", "failure",
                            "cancer", "tumor", "itis", "osis", "emia", "التهاب", "قصور",
                            "سرطان", "فيروس", "بكتيريا", "داء", "متلازمة"]
        for ans in answers:
            ans_l = (ans or "").lower()
            if any(kw in ans_l for kw in medical_keywords):
                return False
        # Player names: typically 1-4 tokens, no long medical phrases
        avg_len = sum(len((a or "").split()) for a in answers) / max(len(answers), 1)
        return avg_len <= 4

    # Determine effective mode
    effective_mode = judge_mode
    if judge_mode == "diagnosis" and remaining and _looks_like_player_names(remaining):
        effective_mode = "player"

    if effective_mode == "diagnosis":
        guess_norm = _norm_diag(guess)
        remaining_norm_map = {_norm_diag(ans): ans for ans in remaining if ans}

        if guess_norm and guess_norm in remaining_norm_map:
            return jsonify({"result": remaining_norm_map[guess_norm]})

        guess_compact = guess_norm.replace(" ", "")
        for ans in remaining:
            ans_norm = _norm_diag(ans)
            if guess_compact and guess_compact == ans_norm.replace(" ", ""):
                return jsonify({"result": ans})

        system_prompt = "You are a strict medical judge validating diagnosis guesses."
        prompt = f"""User Guess: "{guess}"
Valid Answers: [{remaining_str}]

Rules:
1. Allow standard medical abbreviations, common synonyms, and minor typos.
2. Reject completely different diagnoses.
3. If it matches, return ONLY the EXACT answer from the list. If not, return exactly: NO. Do not add any extra words, punctuation, or explanations.

Examples:
- Guess: "MI", Answers: ["Myocardial infarction", "Angina"] -> Myocardial infarction
- Guess: "التهاب الزائدة", Answers: ["Appendicitis", "Gastritis"] -> Appendicitis
- Guess: "Flu", Answers: ["Common cold", "COVID-19"] -> NO

Now, process this:
Guess: "{guess}"
Answers: [{remaining_str}]"""

    elif effective_mode == "player":
        # ── Local fuzzy first ──
        fuzzy_result = _fuzzy_football(guess, remaining)
        if fuzzy_result:
            return jsonify({"result": fuzzy_result})

        system_prompt = (
            "You are a bilingual Arabic-English football expert specialized in identifying football players. "
            "The valid answers are real footballer names written in Arabic. "
            "Your task: decide if the user's guess (which may be in Arabic or English) refers to any player in the answer list. "
            "Arabic answers may use different transliterations of the same player — be smart about this. "
            "NEVER match two different real-world players."
        )
        prompt = f"""User Guess: "{guess}"
Valid Arabic Player Answers: [{remaining_str}]

Rules:
1. The guess may be in Arabic or English. The answers are footballer names written in Arabic.
2. Perform Arabic↔English translation/transliteration to find a match.
   - e.g. Guess "Torres" or "توريس" → matches "فرناندو توريس" ✓
   - e.g. Guess "Mbappe" or "مبابي" → matches "كيليان مبابى" ✓
   - e.g. Guess "Drogba" or "دروجبا" → matches "ديديه دروجبا" ✓
3. Accept first name only, last name only, or a well-known nickname if it clearly identifies one player.
4. If it matches → return the EXACT text from the answers list (copy it character by character, do NOT translate it).
5. If no clear match → return exactly: NO (nothing else).
6. CRITICAL: Never confuse two different real players. Phonetic similarity alone is NOT enough.

Arabic → English transliteration guide:
ا=a, ب=b, ت=t, ث=s, ج=j, ح=h, خ=kh, د=d, ذ=z, ر=r, ز=z, س=s, ش=sh, ص=s, ض=d, ط=t, ظ=z, ع=a, غ=gh, ف=f, ق=k, ك=k, ل=l, م=m, ن=n, ه=h, و=w/u, ي=y/i

Examples:
- Guess: "توريس", Answers: ["فرناندو توريس", "كافاني"] → فرناندو توريس
- Guess: "Torres", Answers: ["فرناندو توريس", "كافاني"] → فرناندو توريس
- Guess: "كافاني", Answers: ["فرناندو توريس", "كافاني"] → كافاني
- Guess: "Cavani", Answers: ["فرناندو توريس", "كافاني"] → كافاني
- Guess: "Drogba", Answers: ["ديديه دروجبا", "فيرجيل فان دايك"] → ديديه دروجبا
- Guess: "فان دايك", Answers: ["ديديه دروجبا", "فيرجيل فان دايك"] → فيرجيل فان دايك
- Guess: "Van Dijk", Answers: ["ديديه دروجبا", "فيرجيل فان دايك"] → فيرجيل فان دايك
- Guess: "فيرجيل", Answers: ["ديديه دروجبا", "فيرجيل فان دايك"] → فيرجيل فان دايك
- Guess: "مبابي", Answers: ["كيليان مبابى", "رونالدينيو"] → كيليان مبابى
- Guess: "Mbappe", Answers: ["كيليان مبابى", "رونالدينيو"] → كيليان مبابى
- Guess: "رونالدينيو", Answers: ["كيليان مبابى", "🇧🇷 رونالدينيو"] → 🇧🇷 رونالدينيو
- Guess: "Ronaldinho", Answers: ["كيليان مبابى", "🇧🇷 رونالدينيو"] → 🇧🇷 رونالدينيو
- Guess: "Messi", Answers: ["فرناندو توريس", "كافاني"] → NO

Now process:
Guess: "{guess}"
Answers: [{remaining_str}]"""

    else:
        fuzzy_result = _fuzzy_football(guess, remaining)
        if fuzzy_result:
            return jsonify({"result": fuzzy_result})

        system_prompt = (
            "You are a bilingual Arabic-English football expert. "
            "Your job: given a player name guess (possibly in Arabic phonetic transliteration) "
            "and an English roster, decide if the guess refers to any player in the roster. "
            "Arabic text is always a phonetic transliteration of the English name — be generous "
            "with Arabic matches as long as you are 100% certain it is the same real-world player. "
            "NEVER match two different real-world players, even if their names sound similar."
        )
        prompt = f"""User Guess: "{guess}"
English Roster: [{remaining_str}]

Rules:
1. The guess may be Arabic (phonetic transliteration), English, a nickname, an abbreviation, or a partial name.
2. For Arabic input: map sounds phonetically. Arabic ه→h, ا→a, ل→l, ن→n, د→d, م→m, ب→b, ر→r, ك→k, ف→f, س→s, ج→j, ت→t, ي→y/i, و→w/u, ع→a/silent, ق→k, خ→kh, غ→gh, ش→sh, ح→h, ص→s, ض→d, ط→t, ظ→z, ذ→z, ث→s.
3. Ignore the Arabic prefix "ال" (the) when matching — e.g. "الليفاندوفسكي" still matches "Lewandowski".
4. Accept first name only, last name only, or a well-known nickname if it clearly identifies one player.
5. If the guess matches a player in the roster → return the EXACT text from the roster (no changes).
6. If no clear match → return exactly: NO (nothing else, no punctuation, no explanation).
7. CRITICAL: Never confuse two different players. A phonetic similarity alone is not enough if the names belong to different real people.

Arabic Input Examples:
- Guess: "هالاند", Roster: ["Erling Haaland", "Phil Foden"] → Erling Haaland
- Guess: "ليفاندوفسكي", Roster: ["Robert Lewandowski", "Harry Kane"] → Robert Lewandowski
- Guess: "ليفا", Roster: ["Robert Lewandowski", "Harry Kane"] → Robert Lewandowski
- Guess: "مبابي", Roster: ["Kylian Mbappe", "Antoine Griezmann"] → Kylian Mbappe
- Guess: "كيليان", Roster: ["Kylian Mbappe", "Raphinha"] → Kylian Mbappe
- Guess: "دي بروين", Roster: ["Kevin De Bruyne", "Rodri"] → Kevin De Bruyne
- Guess: "فان ديك", Roster: ["Virgil van Dijk", "Alisson"] → Virgil van Dijk
- Guess: "فيرجيل", Roster: ["Virgil van Dijk", "Alisson"] → Virgil van Dijk
- Guess: "بنزيمة", Roster: ["Karim Benzema", "Luka Modric"] → Karim Benzema
- Guess: "مودريتش", Roster: ["Luka Modric", "Toni Kroos"] → Luka Modric
- Guess: "ستيجن", Roster: ["Marc-Andre ter Stegen", "Kepa"] → Marc-Andre ter Stegen
- Guess: "نيمار", Roster: ["Neymar Jr", "Vinicius Jr"] → Neymar Jr
- Guess: "فينيسيوس", Roster: ["Vinicius Jr", "Rodrygo"] → Vinicius Jr
- Guess: "بيدري", Roster: ["Pedri", "Gavi"] → Pedri
- Guess: "جافي", Roster: ["Gavi", "Pedri"] → Gavi
- Guess: "يامال", Roster: ["Lamine Yamal", "Raphinha"] → Lamine Yamal
- Guess: "لامين", Roster: ["Lamine Yamal", "Raphinha"] → Lamine Yamal
- Guess: "ساكا", Roster: ["Bukayo Saka", "Rashford"] → Bukayo Saka
- Guess: "راشفورد", Roster: ["Marcus Rashford", "Saka"] → Marcus Rashford
- Guess: "بيلينجهام", Roster: ["Jude Bellingham", "Foden"] → Jude Bellingham
- Guess: "فودين", Roster: ["Phil Foden", "Bellingham"] → Phil Foden
- Guess: "نويير", Roster: ["Manuel Neuer", "Alisson"] → Manuel Neuer
- Guess: "دوناروما", Roster: ["Gianluigi Donnarumma", "Neuer"] → Gianluigi Donnarumma
- Guess: "اونانا", Roster: ["Andre Onana", "Alisson"] → Andre Onana
- Guess: "محرز", Roster: ["Riyad Mahrez", "Salah"] → Riyad Mahrez
- Guess: "ميسي", Roster: ["Ronaldo", "Neymar"] → NO
- Guess: "جريزمان", Roster: ["James Rodriguez", "Griezmann"] → Griezmann
- Guess: "جريزمان", Roster: ["James Rodriguez", "Benzema"] → NO

English / Mixed Examples:
- Guess: "Mo Salah", Roster: ["Mohamed Salah", "Mane"] → Mohamed Salah
- Guess: "KDB", Roster: ["Kevin De Bruyne", "Rodri"] → Kevin De Bruyne
- Guess: "CR7", Roster: ["Cristiano Ronaldo", "Messi"] → Cristiano Ronaldo

Now process:
Guess: "{guess}"
Roster: [{remaining_str}]"""

    # كل modes بيستخدموا kimi-k2
    use_compound = False

    if use_compound:
        payload_dict = {
            "model": "openai/gpt-oss-120b",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 300,
            "include_domains": ["transfermarkt.com", "transfermarkt.co.uk", "soccerway.com", "fbref.com"]
        }
    else:
        payload_dict = {
            "model": "openai/gpt-oss-120b",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 300,
        }

    payload = json.dumps(payload_dict).encode("utf-8")

    url = "https://api.groq.com/openai/v1/chat/completions"

    MAX_RETRIES = 3
    last_error = None
    timeout = 30 if use_compound else 15

    for attempt in range(MAX_RETRIES):
        try:
            req = urllib_req.Request(url, data=payload, headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Mozilla/5.0"
            })
            with urllib_req.urlopen(req, timeout=timeout) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))

            raw_content = resp_data["choices"][0]["message"].get("content", "")
            if isinstance(raw_content, list):
                ai_response = " ".join(
                    block.get("text", "") for block in raw_content
                    if isinstance(block, dict) and block.get("type") == "text"
                ).strip()
            else:
                ai_response = (raw_content or "").strip()

            return jsonify({"result": ai_response})
            
        except urllib.error.HTTPError as e:
            last_error = e
            error_body = e.read().decode("utf-8", errors="ignore")
            print(f"Groq HTTPError attempt {attempt+1}: {e.code} - {error_body}")
            if e.code == 429 and attempt < MAX_RETRIES - 1:
                wait = 2 ** attempt
                time.sleep(wait)
                continue
            return jsonify({"error": f"AI Error {e.code}: {error_body[:200]}"}), 500
        except Exception as e:
            last_error = e
            print(f"Groq error attempt {attempt+1}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)
                continue
            return jsonify({"error": str(e)}), 500

    return jsonify({"error": str(last_error)}), 500


# ══════════════════════════════════════════════════════
# Route: /api/lammahli
# يولد تلميح ذكي ومبهم للإجابة الصحيحة باللغة العربية
# ══════════════════════════════════════════════════════
@app.route("/api/lammahli", methods=["POST"])
def lammahli():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"error": "لم يتم العثور على مفتاح الـ API"}), 500

    body = request.json or {}
    question_text = (body.get("question") or "").strip()
    answer_text   = (body.get("answer")   or "").strip()

    if not question_text or not answer_text:
        return jsonify({"error": "السؤال أو الإجابة مفقودة"}), 400

    System_prompt = (
        "You are an expert hint generator for a trivia game. Your task is to provide a highly detailed, multi-layered factual hint that brings the player extremely close to the correct answer without explicitly revealing it.\n\n"
        "Strict Rules:\n"
        "1. CONTEXTUAL ACCURACY (CRITICAL): ALWAYS analyze the 'Question' first to understand the exact context of the 'Answer'. If the answer shares a name with another famous entity (e.g., 'James Maddison' the football player vs. 'James Madison' the US President), your facts MUST strictly align with the specific entity, category, and context implied by the Question.\n"
        "2. DENSE & FACTUAL: Provide 2 to 3 specific, tangible facts about the contextualized answer combined into a cohesive hint. (e.g., for a footballer: mention a former club, a major trophy won, and their position. For a country: mention a bordering nation, a famous landmark, and the continent. For science: mention a daily use and a physical property).\n"
        "3. NO SPOILERS OR DEFINITIONS: NEVER include the actual answer, any part of its text, its direct dictionary definition, or its translation in any language.\n"
        "4. EXACT LANGUAGE MATCH: The hint MUST be generated in the exact same language as the Question. If the question is in Arabic, the hint must be in Arabic. If English, use English.\n"
        "5. LENGTH & STYLE: Write 1 to 2 highly descriptive sentences maximum. Do not use vague riddles; rely purely on hard facts.\n"
        "6. OUTPUT FORMAT: Return ONLY the text of the hint. Do not include any intros, labels (like 'Hint:'), or explanations."
        "7.STRICT FACT-CHECKING: Ensure all historical and sports facts are 100% accurate. Do not invent or hallucinate achievements, tournament participations, or transfers."
    )

    user_prompt = (
        f"Question/Context: {question_text}\n"
        f"Answer: {answer_text}\n\n"
        "Provide the hint now based on the rules:"
    )

    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": System_prompt},
            {"role": "user",   "content": user_prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 3100,
    }).encode("utf-8")

    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib_req.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": "Mozilla/5.0"
                }
            )
            with urllib_req.urlopen(req, timeout=20) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))

            raw = resp_data["choices"][0]["message"].get("content", "")
            if isinstance(raw, list):
                hint = " ".join(
                    block.get("text", "") for block in raw
                    if isinstance(block, dict) and block.get("type") == "text"
                ).strip()
            else:
                hint = (raw or "").strip()

            if not hint:
                hint = "فكّر في الأمر من زاوية مختلفة..."

            return jsonify({"hint": hint})

        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
                continue
            return jsonify({"error": f"AI Error {e.code}"}), 500
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)
                continue
            return jsonify({"error": str(e)}), 500

    return jsonify({"error": "فشل الاتصال بالذكاء الاصطناعي"}), 500


# ══════════════════════════════════════════════════════
# Route: /api/tiki-translate
# يحول نص عربي → أسماء لاعبين انجليزي محتملة
# ══════════════════════════════════════════════════════
@app.route("/api/tiki-translate", methods=["POST"])
def tiki_translate():
    """يرجع أسماء لاعبين إنجليزية ممكنة من إدخال عربي"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"names": []}), 200

    body  = request.json or {}
    query = (body.get("query") or "").strip()
    if not query:
        return jsonify({"names": []}), 200

    prompt = (
        f'The user typed this Arabic text when searching for a football player: "{query}"\n'
        "This is likely a phonetic/transliteration attempt or an Arabic nickname of a real player.\n"
        "Return ONLY a JSON array of up to 15 English football player names that match "
        "what the user probably means. Include players whose names sound phonetically similar "
        "to the Arabic input when read aloud.\n"
        "Common examples:\n"
        '- "ميسي" → ["Lionel Messi"]\n'
        '- "رونالدو" → ["Cristiano Ronaldo", "Ronaldo Nazario"]\n'
        '- "هالاند" → ["Erling Haaland"]\n'
        '- "نيمار" → ["Neymar"]\n'
        '- "بالدى" → ["Alejandro Balde"]\n'
        '- "بالوتيلي" → ["Mario Balotelli"]\n'
        "Output format: [\"Name1\", \"Name2\", ...]\n"
        "Output ONLY the JSON array. No explanation."
    )

    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 300,
    }).encode("utf-8")

    try:
        req = urllib_req.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Mozilla/5.0"
            }
        )
        with urllib_req.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        raw = data["choices"][0]["message"].get("content", "")
        if isinstance(raw, list):
            raw = " ".join(b.get("text","") for b in raw if isinstance(b,dict) and b.get("type")=="text")
        raw = (raw or "").strip()

        # Extract JSON array from response
        start = raw.find("[")
        end   = raw.rfind("]") + 1
        if start >= 0 and end > start:
            names = json.loads(raw[start:end])
            if isinstance(names, list):
                names = [n.strip() for n in names if isinstance(n, str) and n.strip()]
                return jsonify({"names": names[:15]})

        return jsonify({"names": []})

    except Exception as e:
        print(f"tiki-translate error: {e}")
        return jsonify({"names": []}), 200


@app.route("/api/lineup-count")
def lineup_count():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    file_key = request.args.get("file", "").replace("\\", "/")
    if not file_key:
        return jsonify({"games": 0})

    try:
        full_path = BASE_DIR / file_key
        data = smart_load_json(full_path)
        all_q = data.get("questions", [])

        used_doc = used_q_col.find_one({"user_id": user["_id"]})
        used = used_doc.get("used", {}) if used_doc else {}
        used_indices = set(used.get(file_key, []))

        available = [i for i in range(len(all_q)) if i not in used_indices]
        games = len(available) // 2
        return jsonify({"games": games})
    except Exception as e:
        print(f"Error in lineup_count: {e}")
        return jsonify({"games": 1})


@app.route("/api/wager/set-question/<session_id>", methods=["POST"])
def set_wager_question(session_id):
    data = request.json
    wager_sessions_col.update_one(
        {"session_id": session_id.upper()},
        {"$set": {"question": data.get("question"), "category": data.get("category", "")}}
    )
    return jsonify({"success": True})


# ==========================================
# Routes: Top Ten Judge
# ==========================================
@app.route("/api/topten-judge", methods=["POST"])
def topten_judge():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    body = request.json or {}
    user_input = (body.get("input") or "").strip()
    answers = body.get("answers", [])   # list of {name, value, origIdx}

    if not user_input or not answers:
        return jsonify({"match_rank": 0}), 200

    names = [a.get("name", "") for a in answers]

    # ── نفس منطق الـ lineup بالظبط ──

    def _strip_tashkeel(text):
        """إزالة التشكيل والحركات العربية"""
        return re.sub(r'[ً-ٰٟؐ-ؚۖ-ۜ۟-۪ۤۧۨ-ۭ]', '', text)

    def _transliterate_ar_to_en(text):
        text = _strip_tashkeel((text or "").strip().lower())
        ar_normalize = [
            ("أ","a"),("إ","a"),("آ","a"),("ة","h"),("ى","i"),("ئ","y"),("ؤ","w"),
            ("ث","s"),("ذ","z"),("ظ","z"),("ض","d"),("ص","s"),("ط","t"),
            ("خ","kh"),("غ","gh"),("ح","h"),("ش","sh"),("ع","a"),("ق","k"),
        ]
        for ar, en in ar_normalize:
            text = text.replace(ar, en)
        ar_to_en = {
            "ا":"a","ب":"b","ت":"t","ج":"j","د":"d","ر":"r","ز":"z","س":"s",
            "ف":"f","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w","ي":"i",
            "ء":"","ى":"i","ة":"","ـ":"",
        }
        result = "".join(ar_to_en.get(ch, ch) for ch in text)
        result = re.sub(r'(.)+', r'\1', result)
        result = re.sub(r'[^a-z0-9 ]', '', result)
        return re.sub(r'\s+', ' ', result).strip()

    def _phonetic_key(text):
        text = (text or "").lower()
        subs = [
            (r'ou|oo', 'u'),(r'ei|ey', 'i'),(r'ai|ay', 'i'),(r'ph', 'f'),
            (r'ck', 'k'),(r'qu', 'k'),(r'gh', 'g'),(r'sch', 'sh'),
            (r'tch', 'ch'),(r'[aeiou]+', ''),(r'(.)+', r'\1'),
        ]
        for p, r in subs:
            text = re.sub(p, r, text)
        return re.sub(r'[^a-z]', '', text)

    HARD_NAMES = SHARED_HARD_NAMES  # unified Arabic→English dictionary

    def _lookup_hard(guess_ar, candidates):
        """بحث في القاموس الصلب مع دعم التشكيل وال التعريف"""
        guess_clean = _strip_tashkeel(guess_ar.strip().lower())
        en_key = HARD_NAMES.get(guess_clean)
        if not en_key:
            no_al = re.sub(r'^\u0627\u0644', '', guess_clean).strip()
            en_key = HARD_NAMES.get(no_al)
        if not en_key:
            for word in guess_clean.split():
                en_key = HARD_NAMES.get(word)
                if en_key: break
                word_no_al = re.sub(r'^\u0627\u0644', '', word).strip()
                if word_no_al != word:
                    en_key = HARD_NAMES.get(word_no_al)
                    if en_key: break
        if not en_key:
            return None
        for cand in candidates:
            if en_key in cand.lower():
                return cand
        return None

    def _fuzzy_topten(guess_raw, candidates):
        is_arabic = any('\u0600' <= ch <= '\u06ff' for ch in guess_raw)
        if is_arabic:
            guess_raw = _strip_tashkeel(guess_raw)
            hard = _lookup_hard(guess_raw, candidates)
            if hard: return hard

        guess_lower = guess_raw.strip().lower()
        for cand in candidates:
            if guess_lower == cand.strip().lower():
                return cand
            parts = cand.strip().lower().split()
            if guess_lower in parts and len(guess_lower) > 2:
                return cand
            if len(guess_lower) >= 4 and (cand.lower().startswith(guess_lower) or guess_lower.startswith(cand.lower())):
                return cand

        guess_en = _transliterate_ar_to_en(guess_raw) if is_arabic else guess_lower
        guess_key = _phonetic_key(guess_en)
        if not guess_key or len(guess_key) < 2:
            return None

        best_match, best_score = None, 0
        for cand in candidates:
            cand_key = _phonetic_key(cand)
            if not cand_key: continue
            if guess_key == cand_key:
                return cand
            short, long_ = sorted([guess_key, cand_key], key=len)
            if short in long_ and len(short)/len(long_) > 0.75:
                score = len(short)/len(long_)
                if score > best_score:
                    best_score, best_match = score, cand
            if abs(len(guess_key)-len(cand_key)) <= 2:
                common = sum(1 for a, b in zip(guess_key, cand_key) if a == b)
                score = common / max(len(guess_key), len(cand_key))
                if score >= 0.82 and score > best_score:
                    best_score, best_match = score, cand
        return best_match if best_score > 0.78 else None

    # ── Try local fuzzy first (same as lineup) ──
    fuzzy_match = _fuzzy_topten(user_input, names)
    if fuzzy_match:
        rank = names.index(fuzzy_match) + 1
        return jsonify({"match_rank": rank})

    # ── Fallback to AI — نفس نهج الـ lineup بالظبط ──
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"match_rank": 0}), 200

    names_str = ", ".join(names)
    system_prompt = (
        "You are a bilingual Arabic-English football expert specialized in identifying football players. "
        "Your job: given a player name guess (possibly in Arabic phonetic transliteration) "
        "and an English roster, decide if the guess refers to any player in the roster. "
        "Arabic text is always a phonetic transliteration of the English name — be generous "
        "with Arabic matches as long as you are 100% certain it is the same real-world player. "
        "NEVER match two different real-world players, even if their names sound similar."
    )
    prompt = f"""User Guess: "{user_input}"
English Roster: [{names_str}]

Rules:
1. The guess may be Arabic (phonetic transliteration), English, a nickname, an abbreviation, or a partial name.
2. For Arabic input: map sounds phonetically. Arabic ه→h, ا→a, ل→l, ن→n, د→d, م→m, ب→b, ر→r, ك→k, ف→f, س→s, ج→j, ت→t, ي→y/i, و→w/u, ع→a/silent, ق→k, خ→kh, غ→gh, ش→sh, ح→h, ص→s, ض→d, ط→t.
3. Ignore the Arabic prefix "ال" (the) when matching.
4. Accept first name only, last name only, or a well-known nickname if it clearly identifies one player.
5. If the guess matches a player → return the EXACT text from the roster (no changes).
6. If no clear match → return exactly: NO
7. CRITICAL: Never confuse two different players.

Examples:
- Guess: "هالاند", Roster: ["Erling Haaland", "Phil Foden"] → Erling Haaland
- Guess: "ليفاندوفسكي", Roster: ["Robert Lewandowski", "Harry Kane"] → Robert Lewandowski
- Guess: "ليفا", Roster: ["Robert Lewandowski", "Harry Kane"] → Robert Lewandowski
- Guess: "مبابي", Roster: ["Kylian Mbappe", "Antoine Griezmann"] → Kylian Mbappe
- Guess: "دي بروين", Roster: ["Kevin De Bruyne", "Rodri"] → Kevin De Bruyne
- Guess: "KDB", Roster: ["Kevin De Bruyne", "Rodri"] → Kevin De Bruyne
- Guess: "CR7", Roster: ["Cristiano Ronaldo", "Messi"] → Cristiano Ronaldo
- Guess: "Mo Salah", Roster: ["Mohamed Salah", "Mane"] → Mohamed Salah
- Guess: "جريزمان", Roster: ["James Rodriguez", "Griezmann"] → Griezmann
- Guess: "جريزمان", Roster: ["James Rodriguez", "Benzema"] → NO
- Guess: "ميسي", Roster: ["Ronaldo", "Neymar"] → NO

Now process:
Guess: "{user_input}"
Roster: [{names_str}]"""

    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 300,
    }).encode("utf-8")

    MAX_RETRIES = 3
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib_req.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": "Mozilla/5.0"
                }
            )
            with urllib_req.urlopen(req, timeout=15) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))

            raw = resp_data["choices"][0]["message"].get("content", "")
            if isinstance(raw, list):
                ai_response = " ".join(
                    block.get("text", "") for block in raw
                    if isinstance(block, dict) and block.get("type") == "text"
                ).strip()
            else:
                ai_response = (raw or "").strip()

            # لو الـ AI رجع "NO" أو فاضي → مفيش match
            if not ai_response or ai_response.upper() == "NO":
                return jsonify({"match_rank": 0})

            # دور على الاسم اللي رجعه الـ AI في القايمة
            ai_lower = ai_response.strip().lower()
            for i, name in enumerate(names):
                if name.strip().lower() == ai_lower:
                    return jsonify({"match_rank": i + 1})
            # لو مش exact → جرب partial match
            for i, name in enumerate(names):
                if ai_lower in name.strip().lower() or name.strip().lower() in ai_lower:
                    return jsonify({"match_rank": i + 1})

            return jsonify({"match_rank": 0})

        except Exception as e:
            last_error = e
            print(f"topten-judge AI error attempt {attempt+1}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)

    return jsonify({"match_rank": 0}), 200

# ==========================================
# Route: Squad Photo Judge
# ==========================================
@app.route("/api/squad-judge", methods=["POST"])
def squad_judge():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    body = request.json or {}
    user_input = (body.get("input") or "").strip()
    players = body.get("players", [])   # list of un-guessed Arabic player names

    if not user_input or not players:
        return jsonify({"matched": None}), 200

    # ── Helpers (same as topten) ──────────────────────────────────────
    def _strip_tashkeel(text):
        return re.sub(r'[ً-ٰٟؐ-ؚۖ-ۜ۟-۪ۤۧۨ-ۭ]', '', text)

    def _transliterate_ar_to_en(text):
        text = _strip_tashkeel((text or "").strip().lower())
        ar_normalize = [
            ("أ","a"),("إ","a"),("آ","a"),("ة","h"),("ى","i"),("ئ","y"),("ؤ","w"),
            ("ث","s"),("ذ","z"),("ظ","z"),("ض","d"),("ص","s"),("ط","t"),
            ("خ","kh"),("غ","gh"),("ح","h"),("ش","sh"),("ع","a"),("ق","k"),
        ]
        for ar, en in ar_normalize:
            text = text.replace(ar, en)
        ar_to_en = {
            "ا":"a","ب":"b","ت":"t","ج":"j","د":"d","ر":"r","ز":"z","س":"s",
            "ف":"f","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w","ي":"i",
            "ء":"","ى":"i","ة":"","ـ":"",
        }
        result = "".join(ar_to_en.get(ch, ch) for ch in text)
        result = re.sub(r'(.)\1+', r'\1', result)
        result = re.sub(r'[^a-z0-9 ]', '', result)
        return re.sub(r'\s+', ' ', result).strip()

    def _phonetic_key(text):
        text = (text or "").lower()
        subs = [
            (r'ou|oo', 'u'),(r'ei|ey', 'i'),(r'ai|ay', 'i'),(r'ph', 'f'),
            (r'ck', 'k'),(r'qu', 'k'),(r'gh', 'g'),(r'sch', 'sh'),
            (r'tch', 'ch'),(r'[aeiou]+', ''),(r'(.)\1+', r'\1'),
        ]
        for p, r_ in subs:
            text = re.sub(p, r_, text)
        return re.sub(r'[^a-z]', '', text)

    def _fuzzy_squad(guess_raw, candidates):
        guess_clean = _strip_tashkeel(guess_raw.strip())
        # 1) مقارنة مباشرة بعد إزالة التشكيل
        for cand in candidates:
            if guess_clean == _strip_tashkeel(cand.strip()):
                return cand
        # 2) كلمة واحدة من الاسم تطابق
        guess_words = guess_clean.split()
        for cand in candidates:
            cand_clean = _strip_tashkeel(cand.strip())
            cand_words = cand_clean.split()
            for gw in guess_words:
                if len(gw) >= 3 and gw in cand_words:
                    return cand
        # 3) prefix match
        for cand in candidates:
            cand_clean = _strip_tashkeel(cand.strip())
            if len(guess_clean) >= 4 and (cand_clean.startswith(guess_clean) or guess_clean.startswith(cand_clean)):
                return cand
        # 4) صوتي عبر التحويل للإنجليزية
        guess_en = _transliterate_ar_to_en(guess_clean)
        guess_key = _phonetic_key(guess_en)
        if not guess_key or len(guess_key) < 2:
            return None
        best_match, best_score = None, 0
        for cand in candidates:
            cand_en = _transliterate_ar_to_en(_strip_tashkeel(cand.strip()))
            cand_key = _phonetic_key(cand_en)
            if not cand_key:
                continue
            if guess_key == cand_key:
                return cand
            short, long_ = sorted([guess_key, cand_key], key=len)
            if short in long_ and len(short)/len(long_) > 0.75:
                score = len(short)/len(long_)
                if score > best_score:
                    best_score, best_match = score, cand
            if abs(len(guess_key)-len(cand_key)) <= 2:
                common = sum(1 for a, b in zip(guess_key, cand_key) if a == b)
                score = common / max(len(guess_key), len(cand_key))
                if score >= 0.82 and score > best_score:
                    best_score, best_match = score, cand
        return best_match if best_score > 0.78 else None

    # ── Try local fuzzy first ──────────────────────────────────────────
    fuzzy_match = _fuzzy_squad(user_input, players)
    if fuzzy_match:
        return jsonify({"matched": fuzzy_match})

    # ── Fallback to AI ────────────────────────────────────────────────
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"matched": None}), 200

    players_str = "، ".join(players)
    system_prompt = (
        "You are a bilingual Arabic-English football expert specialized in identifying football players. "
        "The valid answers are real footballer names written in Arabic. "
        "Your task: decide if the user's guess (which may be in Arabic or English) refers to any player in the answer list. "
        "Arabic answers may use different transliterations of the same player — be smart about this. "
        "NEVER match two different real-world players."
    )
    prompt = f"""User Guess: "{user_input}"
Valid Arabic Player Answers: [{players_str}]

Rules:
1. The guess may be in Arabic or English. The answers are footballer names written in Arabic.
2. Perform Arabic↔English translation/transliteration to find a match.
   - e.g. Guess "Torres" or "توريس" → matches "فرناندو توريس" ✓
   - e.g. Guess "Mbappe" or "مبابي" → matches "كيليان مبابى" ✓
3. Accept first name only, last name only, or a well-known nickname if it clearly identifies one player.
4. If it matches → return the EXACT text from the answers list (copy it character by character, do NOT translate it).
5. If no clear match → return exactly: NO
6. CRITICAL: Never confuse two different real players.

Examples:
- Guess: "توريس", Answers: ["فرناندو توريس", "كافاني"] → فرناندو توريس
- Guess: "Torres", Answers: ["فرناندو توريس", "كافاني"] → فرناندو توريس
- Guess: "Mbappe", Answers: ["كيليان مبابى", "رونالدينيو"] → كيليان مبابى
- Guess: "مبابي", Answers: ["كيليان مبابى", "رونالدينيو"] → كيليان مبابى
- Guess: "Van Dijk", Answers: ["فيرجيل فان دايك", "اليسون"] → فيرجيل فان دايك
- Guess: "فيرجيل", Answers: ["فيرجيل فان دايك", "اليسون"] → فيرجيل فان دايك
- Guess: "صلاح", Answers: ["محمد صلاح", "ساديو ماني"] → محمد صلاح
- Guess: "Salah", Answers: ["محمد صلاح", "ساديو ماني"] → محمد صلاح
- Guess: "Messi", Answers: ["فرناندو توريس", "كافاني"] → NO

Now process:
Guess: "{user_input}"
Answers: [{players_str}]"""

    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 150,
    }).encode("utf-8")

    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib_req.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": "Mozilla/5.0"
                }
            )
            with urllib_req.urlopen(req, timeout=15) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))

            raw = resp_data["choices"][0]["message"].get("content", "")
            if isinstance(raw, list):
                ai_response = " ".join(
                    block.get("text", "") for block in raw
                    if isinstance(block, dict) and block.get("type") == "text"
                ).strip()
            else:
                ai_response = (raw or "").strip()

            if not ai_response or ai_response.upper() == "NO":
                return jsonify({"matched": None})

            ai_lower = ai_response.strip()
            # exact match
            for p in players:
                if _strip_tashkeel(p.strip()) == _strip_tashkeel(ai_lower):
                    return jsonify({"matched": p})
            # partial match
            for p in players:
                if _strip_tashkeel(ai_lower) in _strip_tashkeel(p) or _strip_tashkeel(p) in _strip_tashkeel(ai_lower):
                    return jsonify({"matched": p})

            return jsonify({"matched": None})

        except Exception as e:
            print(f"squad-judge AI error attempt {attempt+1}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)

    return jsonify({"matched": None}), 200
match_history_col = db["match_history"]

@app.route("/api/match/save", methods=["POST"])
def save_match():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    match_doc = {
        "user_id":     user["_id"],
        "played_at":   time.time(),
        "team1_name":  data.get("team1_name", "الفريق الأول"),
        "team2_name":  data.get("team2_name", "الفريق الثاني"),
        "team1_score": data.get("team1_score", 0),
        "team2_score": data.get("team2_score", 0),
        "winner":      data.get("winner"),
        "winner_name": data.get("winner_name", ""),
        "mvp_name":    data.get("mvp_name", ""),
        "mvp_team":    data.get("mvp_team", ""),
        "mvp_points":  data.get("mvp_points", 0),
        "players":     data.get("players", []),
        "categories":  data.get("categories", []),
    }
    result = match_history_col.insert_one(match_doc)
    return jsonify({"success": True, "match_id": str(result.inserted_id)})


@app.route("/api/match/history")
def get_match_history():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    matches = list(match_history_col.find(
        {"user_id": user["_id"]},
        {"_id": 1, "played_at": 1, "team1_name": 1, "team2_name": 1,
         "team1_score": 1, "team2_score": 1, "winner_name": 1,
         "winner": 1, "mvp_name": 1, "mvp_points": 1, "categories": 1}
    ).sort("played_at", -1).limit(50))
    for m in matches:
        m["_id"] = str(m["_id"])
        m["top_score"] = max(m.get("team1_score", 0), m.get("team2_score", 0))
    matches.sort(key=lambda x: x["top_score"], reverse=True)
    return jsonify(matches)


@app.route("/api/match/<match_id>")
def get_match_detail(match_id):
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    from bson import ObjectId
    try:
        match = match_history_col.find_one(
            {"_id": ObjectId(match_id), "user_id": user["_id"]},
            {"_id": 0, "user_id": 0}
        )
        if not match:
            return jsonify({"error": "Not found"}), 404
        return jsonify(match)
    except Exception:
        return jsonify({"error": "Invalid ID"}), 400


# ==========================================
# Player Aliases Collection
# ==========================================
player_aliases_col = db["player_aliases"]


def _build_alias_map(user_id):
    """
    يرجع dict: raw_name → canonical_name
    بناءً على groups المخزنة للمستخدم.
    كل عضو في group يتحول لـ canonical.
    """
    doc = player_aliases_col.find_one({"user_id": user_id})
    if not doc:
        return {}
    alias_map = {}
    for grp in doc.get("groups", []):
        canonical = grp.get("canonical", "").strip()
        if not canonical:
            continue
        for member in grp.get("members", []):
            m = member.strip()
            if m and m != canonical:
                alias_map[m] = canonical
    return alias_map


# ── GET aliases ────────────────────────────────────────────
@app.route("/api/player-aliases")
def get_player_aliases():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    doc = player_aliases_col.find_one({"user_id": user["_id"]})
    groups = doc.get("groups", []) if doc else []
    return jsonify(groups)


# ── Save / update a group ──────────────────────────────────
@app.route("/api/player-aliases", methods=["POST"])
def save_player_alias_group():
    """
    body: { canonical: "...", members: ["...", "..."], group_id: "..." (optional) }
    لو group_id موجود → update، لو مش موجود → insert جديد
    """
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    canonical = data.get("canonical", "").strip()
    members   = [m.strip() for m in data.get("members", []) if m.strip()]
    group_id  = data.get("group_id", "").strip()

    if not canonical:
        return jsonify({"error": "الاسم الأساسي مطلوب"}), 400
    if not members:
        return jsonify({"error": "يجب إضافة اسم واحد على الأقل"}), 400

    # تأكد إن الـ canonical موجود في الـ members
    if canonical not in members:
        members.insert(0, canonical)

    doc = player_aliases_col.find_one({"user_id": user["_id"]})
    groups = doc.get("groups", []) if doc else []

    if group_id:
        # update existing
        found = False
        for grp in groups:
            if grp.get("id") == group_id:
                grp["canonical"] = canonical
                grp["members"]   = members
                found = True
                break
        if not found:
            return jsonify({"error": "المجموعة غير موجودة"}), 404
    else:
        # new group
        new_grp = {
            "id":        str(uuid.uuid4())[:8],
            "canonical": canonical,
            "members":   members,
        }
        groups.append(new_grp)

    player_aliases_col.update_one(
        {"user_id": user["_id"]},
        {"$set": {"groups": groups}},
        upsert=True
    )
    return jsonify({"success": True, "groups": groups})


# ── Delete a group ─────────────────────────────────────────
@app.route("/api/player-aliases/<group_id>", methods=["DELETE"])
def delete_player_alias_group(group_id):
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    doc = player_aliases_col.find_one({"user_id": user["_id"]})
    if not doc:
        return jsonify({"error": "لا توجد بيانات"}), 404
    groups = [g for g in doc.get("groups", []) if g.get("id") != group_id]
    player_aliases_col.update_one(
        {"user_id": user["_id"]},
        {"$set": {"groups": groups}}
    )
    return jsonify({"success": True, "groups": groups})


# ── All known raw player names (for the UI picker) ─────────
@app.route("/api/leaderboard/known-players")
def known_players():
    """يرجع كل الأسماء الـ raw اللي اتسجلت في الماتشات"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    matches = list(match_history_col.find(
        {"user_id": user["_id"]},
        {"players": 1}
    ).limit(200))
    names_set = set()
    for m in matches:
        for p in m.get("players", []):
            n = p.get("name", "").strip()
            if n:
                names_set.add(n)
    return jsonify(sorted(names_set))


# ==========================================
# Route: Player Leaderboard
# ==========================================
@app.route("/api/leaderboard/players")
def leaderboard_players():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    # بناء خريطة الأسماء المدموجة
    alias_map = _build_alias_map(user["_id"])

    matches = list(match_history_col.find(
        {"user_id": user["_id"]},
        {"players": 1, "winner": 1, "mvp_name": 1, "played_at": 1,
         "team1_score": 1, "team2_score": 1}
    ).sort("played_at", -1).limit(200))

    player_stats = {}

    for match in matches:
        winner_key = match.get("winner", "")
        mvp_raw    = match.get("mvp_name", "").strip()
        # حوّل اسم الـ MVP للـ canonical لو موجود في الـ alias map
        mvp_name   = alias_map.get(mvp_raw, mvp_raw)

        for p in match.get("players", []):
            raw_name = p.get("name", "").strip()
            if not raw_name:
                continue
            # استبدل الاسم بالـ canonical لو موجود
            name = alias_map.get(raw_name, raw_name)

            if name not in player_stats:
                player_stats[name] = {
                    "name":          name,
                    "aliases":       [],      # الأسماء المدموجة تحت نفس اللاعب
                    "total_points":  0,
                    "total_answers": 0,
                    "total_matches": 0,
                    "wins":          0,
                    "mvp_count":     0,
                    "best_game":     0,
                }
            s = player_stats[name]

            # سجّل الأسماء الفرعية للعرض
            if raw_name != name and raw_name not in s["aliases"]:
                s["aliases"].append(raw_name)

            s["total_matches"] += 1
            s["total_points"]  += p.get("points", 0)
            s["total_answers"] += p.get("answers", 0)
            if p.get("points", 0) > s["best_game"]:
                s["best_game"] = p["points"]
            p_team = p.get("team", 0)
            if (winner_key == "team1" and p_team == 1) or (winner_key == "team2" and p_team == 2):
                s["wins"] += 1
            if raw_name == mvp_raw or name == mvp_name:
                s["mvp_count"] += 1

    result = list(player_stats.values())
    result.sort(key=lambda x: (x["total_points"], x["total_answers"]), reverse=True)
    for i, r in enumerate(result):
        r["rank"] = i + 1
        r["win_rate"]   = round(r["wins"] / r["total_matches"] * 100) if r["total_matches"] else 0
        r["avg_points"] = round(r["total_points"] / r["total_matches"]) if r["total_matches"] else 0
    return jsonify(result)


# ==========================================
# Route: Team Leaderboard
# ==========================================
@app.route("/api/leaderboard/teams")
def leaderboard_teams():
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    matches = list(match_history_col.find(
        {"user_id": user["_id"]},
        {"team1_name": 1, "team2_name": 1,
         "team1_score": 1, "team2_score": 1,
         "winner": 1, "played_at": 1}
    ).sort("played_at", -1).limit(200))

    team_stats = {}

    def _upsert_team(name):
        if name not in team_stats:
            team_stats[name] = {
                "name":          name,
                "total_matches": 0,
                "wins":          0,
                "draws":         0,
                "losses":        0,
                "total_points":  0,
                "highest_score": 0,
                "total_conceded": 0,
            }
        return team_stats[name]

    for match in matches:
        t1 = match.get("team1_name", "الفريق الأول")
        t2 = match.get("team2_name", "الفريق الثاني")
        s1 = match.get("team1_score", 0)
        s2 = match.get("team2_score", 0)
        winner = match.get("winner", "draw")

        st1 = _upsert_team(t1)
        st2 = _upsert_team(t2)

        st1["total_matches"] += 1
        st2["total_matches"] += 1
        st1["total_points"]  += s1
        st2["total_points"]  += s2
        st1["total_conceded"] += s2
        st2["total_conceded"] += s1
        if s1 > st1["highest_score"]: st1["highest_score"] = s1
        if s2 > st2["highest_score"]: st2["highest_score"] = s2

        if winner == "team1":
            st1["wins"]   += 1
            st2["losses"] += 1
        elif winner == "team2":
            st2["wins"]   += 1
            st1["losses"] += 1
        else:
            st1["draws"] += 1
            st2["draws"] += 1

    result = list(team_stats.values())
    result.sort(key=lambda x: (x["wins"], x["total_points"]), reverse=True)
    for i, r in enumerate(result):
        r["rank"] = i + 1
        r["win_rate"]  = round(r["wins"] / r["total_matches"] * 100) if r["total_matches"] else 0
        r["avg_score"] = round(r["total_points"] / r["total_matches"]) if r["total_matches"] else 0
        r["avg_conceded"] = round(r["total_conceded"] / r["total_matches"]) if r["total_matches"] else 0
    return jsonify(result)


# ==========================================
# ADMIN ROUTES
# ==========================================
import hashlib

def _admin_token():
    u = os.environ.get("ADMIN_USERNAME", "")
    p = os.environ.get("ADMIN_PASSWORD", "")
    if not u or not p:
        return None
    return hashlib.sha256(f"{u}:{p}:hamdy_admin_v1".encode()).hexdigest()

def require_admin():
    token = request.headers.get("Admin-Token", "")
    expected = _admin_token()
    return bool(expected and token == expected)


@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    admin_user = os.environ.get("ADMIN_USERNAME", "")
    admin_pass = os.environ.get("ADMIN_PASSWORD", "")
    if not admin_user or not admin_pass:
        return jsonify({"error": "لم يتم ضبط بيانات الأدمن في Environment Variables"}), 500
    if username == admin_user and password == admin_pass:
        token = _admin_token()
        return jsonify({"token": token, "username": username})
    return jsonify({"error": "بيانات الدخول غير صحيحة"}), 401


@app.route("/api/admin/stats")
def admin_stats():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    total_users = users_col.count_documents({})
    total_matches = match_history_col.count_documents({})
    q_count = 0
    folder_count = 0
    if QUESTIONS_DIR.exists():
        for f in QUESTIONS_DIR.iterdir():
            if f.is_dir():
                folder_count += 1
                q_count += len(list(f.glob("*.json")))
    pipeline = [
        {"$group": {"_id": "$user_id", "total_matches": {"$sum": 1}}},
        {"$sort": {"total_matches": -1}},
        {"$limit": 5}
    ]
    top_raw = list(match_history_col.aggregate(pipeline))
    top_players = []
    for item in top_raw:
        u = users_col.find_one({"_id": item["_id"]}, {"username": 1})
        top_players.append({
            "username": u.get("username", "unknown") if u else "unknown",
            "total_matches": item["total_matches"]
        })
    recent_raw = list(match_history_col.find(
        {},
        {"user_id": 1, "played_at": 1, "team1_name": 1, "team2_name": 1,
         "team1_score": 1, "team2_score": 1, "winner_name": 1}
    ).sort("played_at", -1).limit(5))
    user_cache = {}
    for m in recent_raw:
        m["_id"] = str(m["_id"])
        uid = m.get("user_id")
        if uid:
            if str(uid) not in user_cache:
                u2 = users_col.find_one({"_id": uid}, {"username": 1})
                user_cache[str(uid)] = u2.get("username", "unknown") if u2 else "unknown"
            m["username"] = user_cache[str(uid)]
        m.pop("user_id", None)
    return jsonify({
        "total_users": total_users,
        "total_matches": total_matches,
        "total_question_files": q_count,
        "total_folders": folder_count,
        "top_players": top_players,
        "recent_matches": recent_raw,
    })


@app.route("/api/admin/users")
def admin_list_users():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    users = list(users_col.find({}, {"password": 0, "token": 0}))
    result = []
    for u in users:
        uid = u["_id"]
        used_doc = used_q_col.find_one({"user_id": uid}) or {}
        used = used_doc.get("used", {})
        used_km = used_doc.get("used_km", {})
        total_used = sum(len(v) for v in used.values()) + sum(len(v) for v in used_km.values())
        match_count = match_history_col.count_documents({"user_id": uid})
        result.append({
            "id": str(uid),
            "username": u.get("username", ""),
            "total_used_questions": total_used,
            "total_matches": match_count
        })
    return jsonify(result)


@app.route("/api/admin/users/<user_id>/used")
def admin_user_used(user_id):
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    from bson import ObjectId
    try:
        oid = ObjectId(user_id)
        used_doc = used_q_col.find_one({"user_id": oid}) or {}
        used = used_doc.get("used", {})
        used_km = used_doc.get("used_km", {})
        combined = {**used}
        for k, v in used_km.items():
            combined[k] = combined.get(k, []) + v
        return jsonify({"used": combined})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/admin/users/<user_id>", methods=["DELETE"])
def admin_delete_user(user_id):
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    from bson import ObjectId
    try:
        oid = ObjectId(user_id)
        users_col.delete_one({"_id": oid})
        used_q_col.delete_one({"user_id": oid})
        match_history_col.delete_many({"user_id": oid})
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/admin/users/<user_id>/reset-password", methods=["POST"])
def admin_reset_password(user_id):
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    from bson import ObjectId
    data = request.json or {}
    new_password = data.get("password", "")
    if not new_password:
        return jsonify({"error": "كلمة المرور مطلوبة"}), 400
    try:
        from werkzeug.security import generate_password_hash
        oid = ObjectId(user_id)
        users_col.update_one(
            {"_id": oid},
            {"$set": {"password": generate_password_hash(new_password)}}
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/admin/users/<user_id>/reset-used", methods=["POST"])
def admin_reset_used(user_id):
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    from bson import ObjectId
    data = request.json or {}
    file_key = data.get("file_key")
    try:
        oid = ObjectId(user_id)
        if file_key:
            used_doc = used_q_col.find_one({"user_id": oid}) or {}
            used = used_doc.get("used", {})
            used_km = used_doc.get("used_km", {})
            used.pop(file_key, None)
            used_km.pop(file_key, None)
            used_q_col.update_one(
                {"user_id": oid},
                {"$set": {"used": used, "used_km": used_km}},
                upsert=True
            )
        else:
            used_q_col.delete_one({"user_id": oid})
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/admin/categories/tree")
def admin_categories_tree():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    tree = {}
    if QUESTIONS_DIR.exists():
        for folder in sorted(QUESTIONS_DIR.iterdir()):
            if folder.is_dir():
                files = []
                for f in sorted(folder.glob("*.json")):
                    files.append({
                        "name": f.name,
                        "stem": f.stem,
                        "size": f.stat().st_size,
                        "path": str(f.relative_to(BASE_DIR)).replace("\\", "/")
                    })
                tree[folder.name] = files
    return jsonify(tree)


@app.route("/api/admin/categories/move", methods=["POST"])
def admin_move_category():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    src_path = data.get("src", "").replace("\\", "/")
    dest_folder = data.get("dest_folder", "").strip()
    if not src_path or not dest_folder:
        return jsonify({"error": "src و dest_folder مطلوبان"}), 400
    import shutil
    src_full = BASE_DIR / src_path
    dest_dir = QUESTIONS_DIR / dest_folder
    if not src_full.exists():
        return jsonify({"error": "الملف غير موجود"}), 404
    if not dest_dir.exists():
        dest_dir.mkdir(parents=True, exist_ok=True)
    dest_full = dest_dir / src_full.name
    if dest_full.exists():
        return jsonify({"error": "يوجد ملف بنفس الاسم في الفولدر الهدف"}), 400
    try:
        shutil.move(str(src_full), str(dest_full))
        new_path = str(dest_full.relative_to(BASE_DIR)).replace("\\", "/")
        old_key = src_path
        new_key = new_path
        # ── تحديث مفاتيح MongoDB بعد نقل الملف ──
        # كل اليوزرز اللي عندهم أسئلة مستخدمة من الملف القديم → نحدّث المفتاح للمسار الجديد
        for doc in used_q_col.find({}, {"_id": 1, "used": 1, "used_km": 1}):
            used    = doc.get("used", {})
            used_km = doc.get("used_km", {})
            changed = False
            if old_key in used:
                used[new_key] = used.pop(old_key)
                changed = True
            if old_key in used_km:
                used_km[new_key] = used_km.pop(old_key)
                changed = True
            if changed:
                used_q_col.update_one(
                    {"_id": doc["_id"]},
                    {"$set": {"used": used, "used_km": used_km}}
                )
        return jsonify({"success": True, "new_path": new_path})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/admin/categories/new-folder", methods=["POST"])
def admin_new_folder():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    folder_name = data.get("name", "").strip()
    if not folder_name or any(c in folder_name for c in ['/', '\\', '..', '<', '>', '|', ':', '*', '?', '"']):
        return jsonify({"error": "اسم الفولدر غير صالح"}), 400
    new_dir = QUESTIONS_DIR / folder_name
    if new_dir.exists():
        return jsonify({"error": "الفولدر موجود بالفعل"}), 400
    try:
        new_dir.mkdir(parents=True)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/admin/matches")
def admin_all_matches():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    matches = list(match_history_col.find(
        {},
        {"user_id": 1, "_id": 1, "played_at": 1,
         "team1_name": 1, "team2_name": 1,
         "team1_score": 1, "team2_score": 1, "winner_name": 1}
    ).sort("played_at", -1).limit(100))
    user_cache = {}
    for m in matches:
        m["_id"] = str(m["_id"])
        uid = m.get("user_id")
        if uid:
            if str(uid) not in user_cache:
                u = users_col.find_one({"_id": uid}, {"username": 1})
                user_cache[str(uid)] = u.get("username", "unknown") if u else "unknown"
            m["username"] = user_cache[str(uid)]
            del m["user_id"]
    return jsonify(matches)


@app.route("/api/admin/questions/preview", methods=["POST"])
def admin_questions_preview():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    file_rel = data.get("file", "").replace("\\", "/")
    if not file_rel:
        return jsonify({"error": "file مطلوب"}), 400
    full_path = BASE_DIR / file_rel
    if not full_path.exists():
        return jsonify({"error": "الملف غير موجود"}), 404
    try:
        raw = smart_load_json(full_path)
        if isinstance(raw, list):
            questions = raw
        elif isinstance(raw, dict):
            questions = raw.get("questions", [])
        else:
            questions = []
        total = len(questions)
        q200 = sum(1 for q in questions if q.get("points") == 200)
        q400 = sum(1 for q in questions if q.get("points") == 400)
        q600 = sum(1 for q in questions if q.get("points") == 600)
        preview = []
        for q in questions[:50]:
            preview.append({
                "points": q.get("points", 0),
                "type": q.get("type", "standard"),
                "question": q.get("question", q.get("subject_name", q.get("title", ""))),
                "correct_answer": q.get("correct_answer", q.get("answer", ""))
            })
        return jsonify({
            "total": total, "q200": q200, "q400": q400, "q600": q600,
            "preview": preview
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/admin/questions/upload", methods=["POST"])
def admin_upload_question_file():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    folder = request.form.get("folder", "").strip()
    if not folder:
        return jsonify({"error": "folder مطلوب"}), 400
    if "file" not in request.files:
        return jsonify({"error": "لم يتم إرسال ملف"}), 400
    f = request.files["file"]
    if not f.filename or not f.filename.lower().endswith(".json"):
        return jsonify({"error": "يجب أن يكون الملف بصيغة JSON"}), 400
    # Sanitize filename
    safe_name = re.sub(r"[^\w.\-]", "_", f.filename)
    dest_dir = QUESTIONS_DIR / folder
    if not dest_dir.exists():
        return jsonify({"error": "الفولدر غير موجود"}), 404
    dest_path = dest_dir / safe_name
    if dest_path.exists():
        return jsonify({"error": "يوجد ملف بنفس الاسم في هذا الفولدر"}), 400
    try:
        content = f.read()
        json.loads(content)          # تحقق من صحة JSON
        dest_path.write_bytes(content)
        rel = str(dest_path.relative_to(BASE_DIR)).replace("\\", "/")
        return jsonify({"success": True, "path": rel, "name": safe_name})
    except json.JSONDecodeError:
        return jsonify({"error": "الملف لا يحتوي على JSON صحيح"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/admin/reset-all", methods=["POST"])
def admin_reset_all():
    if not require_admin():
        return jsonify({"error": "Unauthorized"}), 401
    try:
        used_q_col.delete_many({})
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/admin")
def admin_dashboard():
    return render_template("admin.html")


# ==========================================
# GUESS WORK — خمن العمل من الصور
# ==========================================
GUESS_WORK_DIR = BASE_DIR / "static" / "guess_work"

@app.route("/api/guess-work-list/<subtype>")
def guess_work_list(subtype):
    """Return flat list of titles for autocomplete (movies or shows)."""
    filename = "movies_list.json" if subtype == "movie" else "show_list.json"
    path     = GUESS_WORK_DIR / filename
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        titles = [item["title"] for item in data if "title" in item]
        return jsonify(titles)
    except FileNotFoundError:
        return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==========================================
# RACE GUESSER — خمّن الأصل الجغرافي للعرق
# ==========================================
RACE_DATA_PATH   = BASE_DIR / "static" / "race_data" / "race_guess_final.json"
RACE_POLYGON_DIR = BASE_DIR / "static" / "race_polygons"

# ── CONTEXTINHO paths ──────────────────────────────────────────────────────
CONTEXTINHO_DIR         = BASE_DIR / "static" / "contextinho_data"
CONTEXTINHO_INDEX_PATH  = CONTEXTINHO_DIR / "index.json"
CONTEXTINHO_PUZZLES_DIR = CONTEXTINHO_DIR / "puzzles"

def _ctxi_load_index():
    """يحمّل index.json الخفيف (بدون players list)."""
    try:
        with open(CONTEXTINHO_INDEX_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _ctxi_load_puzzle(puzzle_num):
    """يحمّل puzzle واحدة من الملفات المقسّمة."""
    path = CONTEXTINHO_PUZZLES_DIR / f"puzzle_{int(puzzle_num):04d}.json"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _ctxi_clean(name: str) -> str:
    """يحذف التاريخ من اسم اللاعب: 'Willian (09/08/1988)' → 'willian'"""
    return re.sub(r'\s*\([^)]*\)', '', name).strip().lower()

@app.route("/api/race-questions")
def api_race_questions():
    """Return N random race entries skipping already-used ones."""
    try:
        count   = min(int(request.args.get("count", 6)), 50)
        user    = get_user_by_token()
        user_id = user["_id"] if user else "default"

        with open(RACE_DATA_PATH, encoding="utf-8") as f:
            all_races = json.load(f)

        # Get used race names for this user
        used_doc  = used_q_col.find_one({"user_id": user_id}) or {}
        used_names = set(used_doc.get("used_race", []))

        available = [r for r in all_races if r["name"] not in used_names]

        # Reset if pool exhausted
        if len(available) < count:
            used_q_col.update_one(
                {"user_id": user_id},
                {"$set": {"used_race": []}},
                upsert=True
            )
            available = all_races

        selected = random.sample(available, min(count, len(available)))

        # Mark selected as used
        selected_names = [r["name"] for r in selected]
        used_q_col.update_one(
            {"user_id": user_id},
            {"$addToSet": {"used_race": {"$each": selected_names}}},
            upsert=True
        )

        return jsonify(selected)
    except FileNotFoundError:
        return jsonify({"error": "race data not found – upload race_guess_final.json to static/race_data/"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/race-polygon/<race_name>")
def api_race_polygon(race_name):
    """Return polygon JSON for a race. Tries slug+polygons.json first, then slug.json."""
    import re as _re
    slug = _re.sub(r"[^a-z0-9]", "", race_name.lower())
    # GitHub filenames are like 'bantuidpolygons.json' — try that first
    candidates = [
        RACE_POLYGON_DIR / f"{slug}polygons.json",
        RACE_POLYGON_DIR / f"{slug}.json",
    ]
    poly_path = next((p for p in candidates if p.exists()), None)
    if poly_path is None:
        return jsonify({"error": f"polygon not found for: {slug}"}), 404
    try:
        with open(poly_path, encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/race-questions/used", methods=["POST"])
def api_race_mark_used():
    """Mark race names as used so they don't repeat."""
    try:
        user    = get_user_by_token()
        user_id = user["_id"] if user else "default"
        body    = request.get_json(force=True) or {}
        names   = body.get("names", [])
        if names:
            used_q_col.update_one(
                {"user_id": user_id},
                {"$addToSet": {"used_race": {"$each": names}}},
                upsert=True
            )
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==========================================
# XO-GEOGRAPHY — لعبة الجغرافيا XO
# ==========================================
GEOGRID_BOARDS_PATH = BASE_DIR / "static" / "all_geogrid_boards.json"
COUNTRIES_JSON_PATH = BASE_DIR / "static" / "countries.json"

@app.route("/api/xo-geography/board")
def xo_geography_board():
    """Return a random board from all_geogrid_boards.json."""
    try:
        with open(GEOGRID_BOARDS_PATH, encoding="utf-8") as f:
            all_boards = json.load(f)
        board_keys = list(all_boards.keys())
        if not board_keys:
            return jsonify({"error": "no boards found"}), 404

        # Track used boards per user (like race questions)
        user    = get_user_by_token()
        user_id = user["_id"] if user else "default"
        used_doc = used_q_col.find_one({"user_id": user_id}) or {}
        used_geo = set(used_doc.get("used_geo_boards", []))

        available = [k for k in board_keys if k not in used_geo]
        if not available:
            used_q_col.update_one(
                {"user_id": user_id},
                {"$set": {"used_geo_boards": []}},
                upsert=True
            )
            available = board_keys

        chosen_key = random.choice(available)
        used_q_col.update_one(
            {"user_id": user_id},
            {"$addToSet": {"used_geo_boards": chosen_key}},
            upsert=True
        )
        board = all_boards[chosen_key]
        board["board_key"] = chosen_key
        return jsonify(board)
    except FileNotFoundError:
        return jsonify({"error": "all_geogrid_boards.json not found in static/"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/xo-geography/countries")
def xo_geography_countries():
    """Return country list [{name, code}] for autocomplete."""
    try:
        import re as _re
        with open(COUNTRIES_JSON_PATH, encoding="utf-8") as f:
            raw = f.read()
        # Fix JS-style object literals to valid JSON:
        # 1. Replace single-quoted strings with double-quoted
        raw = raw.replace("'", '"')
        # 2. Add quotes around unquoted object keys (name:, code:)
        raw = _re.sub(r'(?<!["\w])(name|code):', r'"\1":', raw)
        countries = json.loads(raw)
        return jsonify(countries)
    except FileNotFoundError:
        # Build minimal fallback from a hardcoded short list
        return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==========================================

# ══════════════════════════════════════════════════════════════════════════
# CONTEXTINHO ROUTES
# ══════════════════════════════════════════════════════════════════════════

@app.route("/api/contextinho/question")
def contextinho_question():
    """يرجع بيانات puzzle محدد (بدون إجابة أو قائمة)."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    puzzle_num = request.args.get("puzzle_num", type=int)
    if not puzzle_num:
        return jsonify({"error": "puzzle_num مطلوب"}), 400
    # نرجع فقط العدد الكلي — الـ answer والقائمة تبقى server-side
    index = _ctxi_load_index()
    entry = next((e for e in index if e["puzzle"] == puzzle_num), None)
    if not entry:
        return jsonify({"error": "الـ puzzle غير موجود"}), 404
    return jsonify({"puzzle": puzzle_num, "total_players": entry.get("total", 5000)})


@app.route("/api/contextinho/guess", methods=["POST"])
def contextinho_guess():
    """يتحقق من اسم لاعب ويرجع rank في الـ puzzle."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data        = request.json or {}
    puzzle_num  = data.get("puzzle")
    player_name = (data.get("player_name") or "").strip()
    if not puzzle_num or not player_name:
        return jsonify({"error": "بيانات غير مكتملة"}), 400
    puzzle = _ctxi_load_puzzle(puzzle_num)
    if not puzzle:
        return jsonify({"error": "الـ puzzle غير موجود"}), 404
    players    = puzzle["players"]
    name_clean = _ctxi_clean(player_name)
    for i, p in enumerate(players):
        if _ctxi_clean(p) == name_clean:
            rank    = i + 1
            display = re.sub(r'\s*\([^)]*\)', '', p).strip()
            return jsonify({"rank": rank, "correct": rank == 1, "player": display})
    return jsonify({"error": "لاعب غير موجود في قائمة هذا السؤال"}), 404


@app.route("/api/contextinho/reveal", methods=["POST"])
def contextinho_reveal():
    """يكشف اسم اللاعب السري (بعد انتهاء المحاولات)."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    data       = request.json or {}
    puzzle_num = data.get("puzzle")
    if not puzzle_num:
        return jsonify({"error": "puzzle مطلوب"}), 400
    puzzle = _ctxi_load_puzzle(puzzle_num)
    if not puzzle:
        return jsonify({"error": "puzzle غير موجود"}), 404
    answer = re.sub(r'\s*\([^)]*\)', '', puzzle.get("answer", "")).strip()
    return jsonify({"answer": answer})


@app.route("/api/contextinho/search")
def contextinho_search():
    """Autocomplete: يرجع أول 10 أسماء من الـ puzzle تتطابق مع q."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    q          = (request.args.get("q") or "").strip().lower()
    puzzle_num = request.args.get("puzzle", type=int)
    if len(q) < 2 or not puzzle_num:
        return jsonify({"results": []})
    puzzle = _ctxi_load_puzzle(puzzle_num)
    if not puzzle:
        return jsonify({"results": []})
    results = []
    for p in puzzle["players"]:
        p_clean   = _ctxi_clean(p)
        p_display = re.sub(r'\s*\([^)]*\)', '', p).strip()
        words     = p_clean.split()
        if (q in p_clean or any(w.startswith(q) for w in words)) and p_display not in results:
            results.append(p_display)
        if len(results) >= 10:
            break
    return jsonify({"results": results})


# ──────────────────────────────────────────────────────────────────────────────
# WHAT'S MY VALUE — API
# ──────────────────────────────────────────────────────────────────────────────
@app.route("/api/wmv/players")
def wmv_players():
    """Return shuffled player list from a value_*.json file."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    file_path = (request.args.get("file") or "").strip()
    if not file_path:
        return jsonify({"error": "file param required"}), 400
    try:
        full_path = BASE_DIR / file_path
        raw       = smart_load_json(full_path)
        players   = raw if isinstance(raw, list) else raw.get("players", [])
        shuffled  = players.copy()
        random.shuffle(shuffled)
        return jsonify({"players": shuffled})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/wmh/players")
def wmh_players():
    """Return shuffled player list from a height_*.json file."""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    file_path = (request.args.get("file") or "").strip()
    if not file_path:
        return jsonify({"error": "file param required"}), 400
    try:
        full_path = BASE_DIR / file_path
        raw       = smart_load_json(full_path)
        players   = raw if isinstance(raw, list) else raw.get("players", [])
        shuffled  = players.copy()
        random.shuffle(shuffled)
        return jsonify({"players": shuffled})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
