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
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient

app = Flask(__name__)

BASE_DIR = Path(__file__).parent
QUESTIONS_DIR = BASE_DIR / "questions"

# ── تيكي تاكا تو: بيانات الكاتيجوريز ──
TIKI_DATA_PATH = BASE_DIR / "tiki_data.json"
try:
    with open(TIKI_DATA_PATH, encoding="utf-8") as _f:
        TIKI_DATA = json.load(_f)
except Exception:
    TIKI_DATA = {}

TIKI_TYPE_EMOJI = {
    "club":            "⚽",
    "nation":          "🌍",
    "manager":         "🧑\u200d💼",
    "domestic_league": "🏆",
    "continental":     "🌟",
    "international":   "🌐",
    "individual":      "🥇",
}
TIKI_TYPE_LABEL = {
    "club":            "نادٍ",
    "nation":          "منتخب",
    "manager":         "مدرب",
    "domestic_league": "دوري / كأس محلي",
    "continental":     "بطولة قارية",
    "international":   "بطولة دولية",
    "individual":      "جائزة فردية",
}
TIKI_TYPE_KEYS = list(TIKI_TYPE_EMOJI.keys())

# ==========================================
# إعدادات قاعدة البيانات MongoDB
# ==========================================
# بيتم استدعاء الرابط بأمان من إعدادات Vercel
MONGO_URI = os.environ.get("MONGO_URI")

# التعديل هنا: لو ملقاش الرابط، هيوقف الكود ويرمي إيرور واضح بدل ما يروح لـ localhost
if not MONGO_URI:
    raise ValueError("CRITICAL ERROR: MONGO_URI is missing from Vercel Environment Variables!")

client = MongoClient(MONGO_URI)
db = client["hamdy_quiz_db"]
users_col = db["users"]
used_q_col = db["used_questions"]


def smart_load_json(filepath):
    """
    ذكي في قراءة JSON - بيتعامل مع:
    - Comments بـ // أو /* */
    - Trailing commas
    - BOM characters
    - Different encodings
    """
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

    # حل ذكي لمسح التعليقات (//) مع تجاهلها لو كانت داخل نص زي روابط الصور (https://)
    content = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) if m.group(1) else '', content)
    # حل ذكي لمسح التعليقات المتعددة (/* */) مع تجاهلها داخل النصوص
    content = re.sub(r'("(?:\\.|[^"\\])*")|/\*.*?\*/', lambda m: m.group(1) if m.group(1) else '', content, flags=re.DOTALL)
    # Remove trailing commas before } or ]
    content = re.sub(r',\s*([}\]])', r'\1', content)
    # Remove BOM if still present
    content = content.lstrip('\ufeff')

    return json.loads(content)


def get_user_by_token():
    """
    دالة بتجيب بيانات المستخدم من قاعدة البيانات بناءً على التوكن المبعوت في الهيدر
    """
    token = request.headers.get("Authorization")
    if not token:
        return None
    return users_col.find_one({"token": token})


# ==========================================
# Routes: Auth (تسجيل الدخول وحساب جديد)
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
        token = str(uuid.uuid4()) # تجديد التوكن للأمان مع كل تسجيل دخول
        users_col.update_one({"_id": user["_id"]}, {"$set": {"token": token}})
        return jsonify({"token": token, "username": username})
        
    return jsonify({"error": "بيانات الدخول غير صحيحة"}), 400


# ==========================================
# Routes: Game Logic
# ==========================================
def get_categories_structure(user_id):
    """Returns folders as groups with JSON files as categories and filters by user's used questions"""
    structure = {}
    if not QUESTIONS_DIR.exists():
        return structure

    # استدعاء الأسئلة المستخدمة لليوزر ده من قاعدة البيانات
    used_doc = used_q_col.find_one({"user_id": user_id})
    used = used_doc.get("used", {}) if used_doc else {}

    for folder in sorted(QUESTIONS_DIR.iterdir()):
        if folder.is_dir():
            group_name = folder.name
            structure[group_name] = []
            for json_file in sorted(folder.glob("*.json")):
                try:
                    data = smart_load_json(json_file)
                    category_name = data.get("category", json_file.stem)
                    all_q = data.get("questions", [])

                    # توحيد مسارات الملفات عشان تشتغل صح على كل أنظمة التشغيل (Windows/Linux)
                    file_key = str(json_file.relative_to(BASE_DIR)).replace("\\", "/") 
                    used_indices = set(used.get(file_key, []))

                    # --- معالجة خاصة لبعض أنماط الكاتيجوري ---
                    is_lineup = any(q.get("type") == "lineup" for q in all_q[:3])
                    is_diagnosis = any(q.get("type") == "diagnosis_clues" for q in all_q[:3])
                    is_tiki = any(q.get("type") == "tiki" for q in all_q[:3])
                    if is_tiki:
                        # تيكي: البورد عشوائي دايماً — unlimited
                        possible_games = 99
                    elif is_lineup:
                        available_lineups = [i for i, q in enumerate(all_q) if i not in used_indices]
                        possible_games = len(available_lineups) // 2
                    elif is_diagnosis:
                        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
                        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
                        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
                        possible_games = min(len(available_200) // 2, len(available_400) // 2, len(available_600) // 2)
                    else:
                        # Count available games (each game uses 6 questions: 2x200, 2x400, 2x600)
                        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
                        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
                        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
                        possible_games = min(len(available_200) // 2, len(available_400) // 2, len(available_600) // 2)

                    structure[group_name].append({
                        "name": category_name,
                        "file": file_key,
                        "possible_games": possible_games,
                        "is_tiki": bool(is_tiki)
                    })
                except Exception as e:
                    print(f"Error reading {json_file}: {e}")

    return structure


def pick_questions_for_category(file_rel_path, user_id):
    """Pick 2x200, 2x400, 2x600 unused questions from a file for a specific user"""
    full_path = BASE_DIR / file_rel_path
    data = smart_load_json(full_path)

    # جلب سجل الأسئلة المستخدمة للمستخدم من الداتا بيز
    used_doc = used_q_col.find_one({"user_id": user_id})
    used = used_doc.get("used", {}) if used_doc else {}
    
    file_key = file_rel_path.replace("\\", "/")
    used_indices = set(used.get(file_key, []))

    all_q = data.get("questions", [])

    # --- معالجة خاصة لبعض أنماط الكاتيجوري ---
    is_lineup = any(q.get("type") == "lineup" for q in all_q[:3])
    is_diagnosis = any(q.get("type") == "diagnosis_clues" for q in all_q[:3])
    is_tiki = any(q.get("type") == "tiki" for q in all_q[:3])
    if is_tiki:
        # تيكي: البورد عشوائي من tiki_data.json — مش بنتتبع الأسئلة المستخدمة
        return {
            "category": data.get("category", ""),
            "questions": [all_q[0].copy()]
        }
    elif is_lineup:
        available = [i for i, q in enumerate(all_q) if i not in used_indices]
        if len(available) < 2:
            return None  # Not enough matches
        all_chosen = random.sample(available, 2)
    elif is_diagnosis:
        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]
        if len(available_200) < 2 or len(available_400) < 2 or len(available_600) < 2:
            return None  # Not enough diagnosis cases
        chosen_200 = random.sample(available_200, 2)
        chosen_400 = random.sample(available_400, 2)
        chosen_600 = random.sample(available_600, 2)
        all_chosen = chosen_200 + chosen_400 + chosen_600
    else:
        available_200 = [i for i, q in enumerate(all_q) if q.get("points") == 200 and i not in used_indices]
        available_400 = [i for i, q in enumerate(all_q) if q.get("points") == 400 and i not in used_indices]
        available_600 = [i for i, q in enumerate(all_q) if q.get("points") == 600 and i not in used_indices]

        if len(available_200) < 2 or len(available_400) < 2 or len(available_600) < 2:
            return None  # Not enough questions

        chosen_200 = random.sample(available_200, 2)
        chosen_400 = random.sample(available_400, 2)
        chosen_600 = random.sample(available_600, 2)
        all_chosen = chosen_200 + chosen_400 + chosen_600

    # Mark as used in the dictionary
    used.setdefault(file_key, [])
    used[file_key].extend(all_chosen)
    
    # تحديث قاعدة البيانات بالأسئلة الجديدة اللي اتلعبت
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

@app.route("/")
def index():
    return render_template("index.html")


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

    # Pick one random question for double points
    all_q_flat = []
    for ci, cat in enumerate(game_categories):
        for qi, q in enumerate(cat["questions"]):
            all_q_flat.append((ci, qi))

    double_index = random.choice(all_q_flat)

    return jsonify({
        "categories": game_categories,
        "double_points": {"cat_index": double_index[0], "q_index": double_index[1]}
    })


@app.route("/api/reset-category", methods=["POST"])
def reset_category():
    """Reset used questions for a specific file for the logged-in user"""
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
    """Refund unused questions back to the pool for a user"""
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
# Routes: Wager Sessions (الرهان السري)
# ==========================================
wager_sessions_col = db["wager_sessions"]

@app.route("/api/wager/create", methods=["POST"])
def create_wager_session():
    """ينشئ جلسة رهان جديدة ويرجع session_id"""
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
    """الفريق يبعت قيمة الرهان فقط ثم يفتح له السؤال على لينكه"""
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
    """الفريق يبعت إجابته بعد ما يكون راهن بالفعل"""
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
    """Backward-compatible endpoint: لو وصله wager+answer معاً يحفظ الاثنين"""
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
    """يرجع حالة جلسة الرهان ويكشف السؤال للينكات السرية بعد تأكيد الرهان"""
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
    """حذف الجلسة بعد الانتهاء"""
    wager_sessions_col.delete_one({"session_id": session_id.upper()})
    return jsonify({"success": True})


@app.route("/wager")
def wager_page():
    """صفحة الرهان السري للفريق"""
    return render_template("wager.html")


@app.route("/api/final-wager-question", methods=["POST"])
def final_wager_question():
    """Get a 600pt question from selected categories first, fallback to any category in DB"""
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

    # 1st pass: try selected categories
    cats_shuffled = list(played_categories)
    random.shuffle(cats_shuffled)

    def is_endgame_excluded(file_key):
        try:
            cat_data = smart_load_json(BASE_DIR / file_key)
            all_q = cat_data.get("questions", [])
            return any(q.get("type") in ["lineup", "globe", "goal_sort", "jersey_number", "diagnosis_clues"] for q in all_q[:6])
        except Exception:
            return False
    for cat in cats_shuffled:
        file_key = cat.get("file", "").replace("\\", "/")
        if is_endgame_excluded(file_key):
            continue
        result = try_get_question(file_key, cat.get("name", ""))
        if result:
            return jsonify(result)

    # Fallback: any 600pt question from selected categories not in THIS game (even if played before)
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
                if idx not in used[file_key]: used[file_key].append(idx)
                used_q_col.update_one({"user_id": user["_id"]}, {"$set": {"used": used}}, upsert=True)
                return jsonify({"question": q, "category": cat_data.get("category", cat.get("name", "")), "file": file_key})
        except Exception as e:
            print(f"Error in final_wager_question fallback: {e}")

    return jsonify({"error": "لا توجد أسئلة ٦٠٠ متاحة للرهان في الكاتيجوريز المختارة"}), 400


@app.route("/api/gemini-judge", methods=["POST"])
def ai_judge():
    """Proxy endpoint: يستقبل التخمين وقائمة الإجابات/اللاعبين ويتصل بـ Groq سيرفر-سايد"""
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
        """تحويل صوتي من العربي للإنجليزي مع توحيد الأصوات المتشابهة"""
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
        """مفتاح صوتي: بيشيل الحركات ويوحّد الأصوات المتشابهة"""
        text = text.lower()
        subs = [
            (r'ou|oo', 'u'),(r'ei|ey', 'i'),(r'ai|ay', 'i'),(r'ph', 'f'),
            (r'ck', 'k'),(r'qu', 'k'),(r'gh', 'g'),(r'sch', 'sh'),
            (r'tch', 'ch'),(r'[aeiou]+', ''),(r'(.)\1+', r'\1'),
        ]
        for p, r in subs:
            text = re.sub(p, r, text)
        return re.sub(r'[^a-z]', '', text)

    # ══════════════════════════════════════════════════════
    # قاموس الأسماء الأوروبية الصعبة:
    # مفتاح = أشكال النطق العربي الشائعة (lowercase)
    # قيمة = الاسم الإنجليزي الأصلي أو جزء منه (lowercase)
    # الـ fuzzy بيبحث في القاموس ده أولاً قبل أي حسابات
    # ══════════════════════════════════════════════════════
    HARD_NAMES = {
        # بلجيكي / هولندي
        "الدرفيلد": "alderweireld", "الدرويلد": "alderweireld",
        "الدرفيرلد": "alderweireld", "الديرفيلد": "alderweireld",
        "فان بيرسي": "van persie", "فان بيرسى": "van persie",
        "فيرتونغن": "vertonghen", "فيرتونجن": "vertonghen",
        "دي بروين": "de bruyne", "دي برويني": "de bruyne", "دي برين": "de bruyne",
        "ازار": "hazard", "هازار": "hazard", "ايزار": "hazard",
        "لوكاكو": "lukaku", "لوكاكيو": "lukaku", "لوكاكو": "lukaku",
        "كومباني": "kompany", "كومباني": "kompany",
        "فيتسيل": "witsel", "ويتسيل": "witsel",
        "دنبيلي": "dembele", "دمبيلي": "dembele", "دومبيلي": "dembele",
        "كيان": "tielemans", "تيليمانس": "tielemans",
        "كاستاني": "castagne", "كارسداورب": "carsdalorp",
        # ألماني / نمساوي
        "كيميتش": "kimmich", "كيميش": "kimmich", "كيميتش": "kimmich",
        "جوريتزكا": "goretzka", "جوريتسكا": "goretzka", "جوريتشكا": "goretzka",
        "نويير": "neuer", "نوير": "neuer",
        "ميولر": "muller", "مولر": "muller", "ميلر": "muller",
        "ليفاندوفسكي": "lewandowski", "ليفاندوفسكى": "lewandowski",
        "ليفا": "lewandowski", "ليفاندوفسك": "lewandowski",
        "ريبيري": "ribery", "ريبري": "ribery",
        "روبن": "robben", "روبين": "robben",
        "هوميلس": "hummels", "هوميلز": "hummels",
        "بوتينج": "boateng", "بواتينج": "boateng",
        "شفاينشتايغر": "schweinsteiger", "شفاينشتيجر": "schweinsteiger",
        "كروس": "kroos", "توني كروس": "kroos",
        "درازلر": "draxler", "دراكسلر": "draxler",
        "سانيه": "sane", "ساني": "sane",
        "هافرتز": "havertz", "هافيرتز": "havertz",
        "وارنر": "werner", "ويرنر": "werner",
        "شولتس": "schulz", "زيلكه": "selke",
        "زيملر": "simmler",
        "فولاند": "volland",
        "جنابري": "gnabry", "جنابري": "gnabry",
        "كلوسه": "klose", "كلوزه": "klose",
        "بالاك": "ballack",
        "فريدريش": "friedrich",
        # إسباني / كتالوني
        "رودريجو": "rodrygo", "رودريغو": "rodrygo",
        "رودري": "rodri",
        "فاييخو": "vallejo",
        "فاسكيز": "vazquez", "فازكويز": "vazquez",
        "كوندي": "kounde", "كونديه": "kounde",
        "جافي": "gavi",
        "بيدري": "pedri",
        "يامال": "yamal", "لامين": "yamal", "لامين يامال": "yamal",
        "فيني": "vinicius", "فينيسيوس": "vinicius", "فينيشيوس": "vinicius",
        "اسينسيو": "asensio", "اسينثيو": "asensio",
        "موراتا": "morata",
        "فيران": "ferran torres", "فيران توريس": "ferran torres",
        "اولمو": "olmo", "داني اولمو": "olmo",
        "ياماسا": "yamasaki",
        # برتغالي / برازيلي
        "فيرمينو": "firmino", "فيرمينيو": "firmino",
        "ميليتاو": "militao", "ميليتاوف": "militao",
        "ديبالا": "dybala", "دي بالا": "dybala",
        "فابينيو": "fabinho", "فابينيو": "fabinho",
        "اليسون": "alisson",
        "ثياغو": "thiago",
        "رافينيا": "raphinha", "رافينيا": "raphinha",
        "ريتشارليسون": "richarlison", "ريتشارلسون": "richarlison",
        "فريد": "fred",
        "كاسيميرو": "casemiro", "كاسيميرو": "casemiro",
        "ويليان": "willian",
        "كوتينيو": "coutinho", "كوتينهو": "coutinho",
        # فرنسي / أفريقي الأصل
        "مبابي": "mbappe", "كيليان": "mbappe", "كيلي": "mbappe",
        "بنزيمة": "benzema", "بنزيما": "benzema",
        "جيرو": "giroud",
        "بوغبا": "pogba",
        "كانتي": "kante", "انتي": "kante", "كانتي": "kante",
        "زيدان": "zidane",
        "تريزيجيه": "trezeguet",
        "ريبيري": "ribery",
        "فارانه": "varane", "فاران": "varane",
        "لوريس": "lloris",
        "ديمبيلي": "dembele", "دمبيلي": "dembele",
        "كومان": "koeman",
        "ماتيدي": "matuidi",
        "ليمار": "lemar",
        "نزو": "enzo fernandez",
        "تيليمانس": "tielemans",
        "سيسوكو": "sissoko",
        "اوسمان": "dembele",
        # إيطالي
        "فيراتي": "verratti", "فيراتى": "verratti",
        "إيمسي": "immobile", "ايموبيلي": "immobile",
        "بيلوتي": "belotti",
        "باراتشي": "barella", "باريلا": "barella",
        "كيسا": "chiesa",
        "بوتاتشي": "bonucci", "بونوتشي": "bonucci",
        "كيليني": "chiellini",
        "دوناروما": "donnarumma", "دوناروما": "donnarumma",
        "توري": "totti",
        "بيرلو": "pirlo",
        "دي روسي": "de rossi",
        "كاساني": "cassano",
        "فيولا": "viola",
        "زانيولو": "zaniolo",
        "بيتاني": "veretout",
        # إنجليزي / بريطاني
        "راشفورد": "rashford", "راشفورد": "rashford",
        "ساكا": "saka", "بوكايو": "saka",
        "ماونت": "mount", "مونت": "mount",
        "سانشو": "sancho", "سانتشو": "sancho",
        "ستيرلينج": "sterling",
        "هندرسون": "henderson",
        "ميلنر": "milner",
        "لينجارد": "lingard",
        "تريبيير": "trippier",
        "ووكر": "walker",
        "ماجواير": "maguire", "ماكواير": "maguire",
        "شو": "shaw",
        "بيلينجهام": "bellingham", "بيلينجهام": "bellingham",
        "فودين": "foden",
        "فيل فودين": "foden",
        "جيمس": "james",
        "ريس جيمس": "james",
        # هولندي
        "فان ديك": "van dijk", "فيرجيل": "van dijk",
        "دي ليخت": "de ligt", "دي ليت": "de ligt",
        "دي يونج": "de jong", "دي يونغ": "de jong",
        "دي بيك": "van de beek", "فان دي بيك": "van de beek",
        "ستيجن": "ter stegen",
        "بيبي": "depay", "ديباي": "depay", "ميمفيس": "depay",
        "رابهيلوت": "raphael varane",
        # سكندنافي / شمال أوروبا
        "هالاند": "haaland", "إيرلينج": "haaland",
        "اريكسن": "eriksen", "إريكسن": "eriksen", "إريكسون": "eriksen",
        "سبالتي": "spaletti",
        "لينهارت": "lindelof", "ليندلوف": "lindelof",
        "فورسبرغ": "forsberg",
        "ايكسن": "eksen",
        "بيرج": "berg",
        # أوروبا الشرقية
        "فلاهوفيتش": "vlahovic", "فلاهوفيش": "vlahovic",
        "زيليتسكي": "zinchenko", "زاليتسكي": "zinchenko",
        "جوانتيك": "jovic",
        "ميليفوييفيتش": "milivojevic",
        "لازوفيتش": "lazovic",
        "تاديتش": "tadic",
        "بيوانيتش": "brekalo",
        "بيريسيتش": "perisic", "بريسيتش": "perisic",
        "مودريتش": "modric", "مودريش": "modric",
        "راكيتيتش": "rakitic", "راكيتيش": "rakitic",
        "ماندزوكيتش": "mandzukic", "ماندزوكيش": "mandzukic",
        "سريتش": "srna",
        "جيوكريش": "djokovic", "جيوكريس": "djokovic",
        # أفريقي
        "أوبامايانج": "aubameyang", "أوباميانج": "aubameyang", "أوبامياك": "aubameyang",
        "اونانا": "onana", "أندريه أونانا": "onana",
        "محرز": "mahrez",
        "منير": "munir",
        "بولاهي": "brahimi",
        "سليماني": "slimani",
        "فيكير": "fekir",
        "زيلالي": "zelalem",
        "توريه": "toure", "يايا توريه": "yaya toure",
        "دروجبا": "drogba",
        "إيسكو": "isco",
        "ايتو": "eto o", "إيتو": "eto o",
        "مانه": "mane", "ساديو": "mane",
        "ديالو": "diallo",
        "مينيه": "mendy",
        "كوليبالي": "koulibaly",
        "فناندي": "fanende",
    }

    def _lookup_hard_name(guess_ar, candidates):
        """
        بيبحث في قاموس الأسماء الصعبة ويرجع الاسم الصحيح من القائمة لو لقاه.
        الفكرة: بيحول التخمين لمفتاح إنجليزي من القاموس،
        ثم بيدور على أي candidate يحتوي على المفتاح ده.
        """
        guess_clean = guess_ar.strip().lower()
        # جرب التطابق المباشر في القاموس
        en_key = HARD_NAMES.get(guess_clean)
        if not en_key:
            # جرب بعد إزالة المسافات الزائدة أو الـ ال-التعريف
            guess_no_al = re.sub(r'^ال', '', guess_clean).strip()
            en_key = HARD_NAMES.get(guess_no_al)
        if not en_key:
            # جرب كل كلمة في التخمين منفردة
            for word in guess_clean.split():
                en_key = HARD_NAMES.get(word)
                if en_key:
                    break
        if not en_key:
            return None
        # دور على الـ en_key في الـ candidates
        for candidate in candidates:
            if en_key in candidate.lower():
                return candidate
        return None

    def _fuzzy_football(guess_raw, candidates):
        """محاولة مطابقة ذكية قبل إرسال للـ AI — ثلاث طبقات"""

        # ── طبقة 1: قاموس الأسماء الصعبة ──
        is_arabic = any('؀' <= ch <= 'ۿ' for ch in guess_raw)
        if is_arabic:
            hard = _lookup_hard_name(guess_raw, candidates)
            if hard:
                return hard

        # ── طبقة 2: exact / case-insensitive / substring ──
        guess_lower = guess_raw.strip().lower()
        for candidate in candidates:
            if guess_lower == candidate.strip().lower():
                return candidate
            parts = candidate.strip().lower().split()
            if guess_lower in parts and len(guess_lower) > 2:
                return candidate

        # ── طبقة 3: مطابقة صوتية ──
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

    if judge_mode == "diagnosis":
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

    elif judge_mode == "tiki":
        # ── تيكي تاكا تو: هل اللاعب يستحق خانة التقاطع بين كاتيجوريين؟ ──
        player_name = body.get("player", guess).strip()
        col_cat = body.get("col_cat", {})
        row_cat = body.get("row_cat", {})
        col_label = col_cat.get("label", "")
        col_type  = col_cat.get("type", "club")
        row_label = row_cat.get("label", "")
        row_type  = row_cat.get("type", "nation")

        def _tiki_condition(cat_type, label):
            if cat_type == "club":
                return (f'played for {label} at any point in their professional career '
                        f'(including loan spells, short stints, and academy to first-team transitions)')
            elif cat_type == "nation":
                return (f'represented the {label} national football team in official international matches '
                        f'(including World Cup, continental tournaments, and qualifiers)')
            elif cat_type == "manager":
                return (f'was coached/managed by {label} at any club or national team '
                        f'for at least part of a season')
            elif cat_type == "domestic_league":
                return (f'won the {label} title (as a registered player who appeared in the competition '
                        f'or was on the official winning squad list)')
            elif cat_type == "continental":
                return (f'won the {label} with any club '
                        f'(appeared in the tournament or was on the winning squad list)')
            elif cat_type == "international":
                return (f'won the {label} with their national team '
                        f'(as an active squad member during the tournament)')
            elif cat_type == "individual":
                return f'won/received the {label} individual award at least once'
            return f'is associated with "{label}"'

        cond1 = _tiki_condition(col_type, col_label)
        cond2 = _tiki_condition(row_type, row_label)

        system_prompt = (
            "You are a strict and highly knowledgeable football fact-checker "
            "with comprehensive knowledge of football history from 1950 to 2025. "
            "Answer ONLY with YES or NO — no explanation, no punctuation."
        )
        prompt = f"""TIKI-TAKA-TOE ELIGIBILITY CHECK

Player claimed: "{player_name}"
Cell intersection: [{col_label}] × [{row_label}]

For this player to be ELIGIBLE, BOTH conditions must be true:
• Condition A: The player {cond1}
• Condition B: The player {cond2}

ARABIC NAME HANDLING (accept all these variants as the same player):
- "ميسي" / "ليونيل ميسي" = Lionel Messi
- "رونالدو" / "كريستيانو" = Cristiano Ronaldo  
- "بنزيمة" / "كريم بنزيمة" = Karim Benzema
- "مبابي" / "كيليان مبابي" = Kylian Mbappe
- "نيمار" = Neymar Jr
- "صلاح" / "محمد صلاح" = Mohamed Salah
- "هالاند" / "إيرلينج هالاند" = Erling Haaland
- "ديبروين" / "دي بروين" = Kevin De Bruyne
- Accept last name, first name, nickname, or transliteration variants

VERIFICATION RULES:
1. Both conditions must be verified from factual football history
2. If the player is ambiguous (e.g., "Ronaldo" could be R9 or CR7), check if ANY of them satisfies BOTH conditions
3. Loan periods, short-term contracts, and emergency signings COUNT for club conditions
4. A player who earned a winner's medal without playing counts as winning the trophy
5. If you are unsure or lack knowledge about the player, answer NO

Answer: YES (both conditions true) or NO (either condition false or uncertain)

Player: "{player_name}"
Condition A: {cond1}
Condition B: {cond2}"""

    else:
        # ── محاولة مطابقة صوتية سريعة قبل الـ AI ──
        fuzzy_result = _fuzzy_football(guess, remaining)
        if fuzzy_result:
            return jsonify({"result": fuzzy_result})

        system_prompt = "You are a football expert assistant. Match the user's guessed player name to the exact name in the English roster."
        prompt = f"""User Guess: "{guess}"
English Roster: [{remaining_str}]

Rules:
1. Be highly flexible with Arabic/English transliterations, nicknames, and typos.
2. If it's the same real-world player, return the EXACT text from the roster.
3. If not, return: NO

Examples:
- Guess: "Mo Salah", Roster: ["Mohamed Salah", "Mane"] -> Mohamed Salah
- Guess: "هالاند", Roster: ["Erling Haaland", "Foden"] -> Erling Haaland
- Guess: "KDB", Roster: ["Kevin De Bruyne", "Rodri"] -> Kevin De Bruyne
- Guess: "ميسي", Roster: ["Ronaldo", "Neymar"] -> NO

Now, process this:
Guess: "{guess}"
Roster: [{remaining_str}]"""

    payload = json.dumps({
        "model": "moonshotai/kimi-k2-instruct", # أذكى موديل على Groq 
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }).encode("utf-8")

    url = "https://api.groq.com/openai/v1/chat/completions"

    MAX_RETRIES = 3
    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            # إضافة User-Agent لتخطي نظام حماية Cloudflare
            req = urllib_req.Request(url, data=payload, headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            })
            with urllib_req.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            
            ai_response = data["choices"][0]["message"]["content"].strip()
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


@app.route("/api/tiki-board", methods=["POST"])
def tiki_board():
    """يولّد بورد تيكي-تاكا-تو عشوائي من tiki_data.json — ٣ أعمدة + ٣ صفوف من نوعين مختلفين"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    if not TIKI_DATA:
        return jsonify({"error": "tiki_data.json غير موجود"}), 500

    # اختر نوعين مختلفين عشوائياً
    all_types = [t for t in TIKI_TYPE_KEYS if t in TIKI_DATA and len(TIKI_DATA[t]) >= 3]
    if len(all_types) < 2:
        return jsonify({"error": "بيانات غير كافية"}), 500

    shuffled = random.sample(all_types, len(all_types))
    col_type = shuffled[0]
    row_type = shuffled[1]

    col_items = random.sample(TIKI_DATA[col_type], 3)
    row_items = random.sample(TIKI_DATA[row_type], 3)

    def make_cat(label, ctype):
        return {
            "label":  label,
            "type":   ctype,
            "emoji":  TIKI_TYPE_EMOJI.get(ctype, "⚽"),
            "ar_type": TIKI_TYPE_LABEL.get(ctype, ctype)
        }

    return jsonify({
        "cols": [make_cat(c, col_type) for c in col_items],
        "rows": [make_cat(r, row_type) for r in row_items],
    })


@app.route("/api/lineup-count")
def lineup_count():
    """حساب عدد الألعاب المتبقية لكاتيجوري التشكيلات (كل ماتشين = لعبة واحدة)"""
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


if __name__ == "__main__":
    app.run(debug=True, port=5000)


@app.route("/api/wager/set-question/<session_id>", methods=["POST"])
def set_wager_question(session_id):
    """يضيف السؤال للجلسة بعد جلبه"""
    data = request.json
    wager_sessions_col.update_one(
        {"session_id": session_id.upper()},
        {"$set": {"question": data.get("question"), "category": data.get("category", "")}}
    )
    return jsonify({"success": True})

# ==========================================
# Routes: Match History (Leaderboard)
# ==========================================
match_history_col = db["match_history"]

@app.route("/api/match/save", methods=["POST"])
def save_match():
    """يحفظ نتيجة الماتش في تاريخ الأكونت"""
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
    """يرجع تاريخ الماتشات مرتبة بأعلى نقاط"""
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
    """يرجع تفاصيل ماتش واحد كامل"""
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
