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

# ==========================================
# إعدادات قاعدة البيانات MongoDB
# ==========================================
# بيتم استدعاء الرابط بأمان من إعدادات Vercel
MONGO_URI = os.environ.get("MONGO_URI")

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

    # مسح التعليقات (//) مع تجاهلها لو كانت داخل نص زي روابط الصور
    content = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) if m.group(1) else '', content)
    # مسح التعليقات المتعددة (/* */)
    content = re.sub(r'("(?:\\.|[^"\\])*")|/\*.*?\*/', lambda m: m.group(1) if m.group(1) else '', content, flags=re.DOTALL)
    # Remove trailing commas
    content = re.sub(r',\s*([}\]])', r'\1', content)
    # Remove BOM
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
        token = str(uuid.uuid4()) # تجديد التوكن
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
                        "name": "تيكي تاكا تو ⚽",
                        "file": file_key,
                        "possible_games": 999,
                        "is_tiki": True,
                        "questions": [{"type": "tiki"}]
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
    if Path(file_rel_path).stem == "tiki_data":
        return {
            "category": "تيكي تاكا تو",
            "questions": [
                {"type": "tiki", "points": 0},
                {"type": "tiki", "points": 0},
                {"type": "tiki", "points": 0},
            ]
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
# Routes: Wager Sessions (الرهان السري)
# ==========================================
wager_sessions_col = db["wager_sessions"]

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
        if Path(file_key).stem == "tiki_data":
            return True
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
# Route: /api/tiki-board (Balanced Templates + AI Validation)
# ==========================================
@app.route("/api/tiki-board", methods=["POST"])
def tiki_board():
    """يولّد بورد 3×3 متوازن ويستخدم الذكاء الاصطناعي للتحقق من صلاحية التقاطعات"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    tiki_path = QUESTIONS_DIR / "tiki_data.json"

    if not tiki_path.exists():
        found_files = list(QUESTIONS_DIR.rglob("tiki_data.json"))
        if found_files:
            tiki_path = found_files[0]
        else:
            return jsonify({"error": "tiki_data.json not found"}), 404

    try:
        data = smart_load_json(tiki_path)
    except Exception as e:
        return jsonify({"error": f"Failed to load tiki_data: {e}"}), 500

    TYPE_EMOJI = {
        "clubs": "⚽",
        "nations": "🌍",
        "managers": "🧑‍💼",
        "domestic_leagues": "🏆",
        "continental": "🌐",
        "international": "🥇",
        "individual": "🎖️",
    }

    BOARD_TEMPLATES = [
        (["clubs", "nations", "domestic_leagues"], ["clubs", "managers", "individual"]),
        (["clubs", "nations", "continental"], ["clubs", "managers", "international"]),
        (["clubs", "nations", "individual"], ["clubs", "managers", "domestic_leagues"]),
        (["clubs", "domestic_leagues", "nations"], ["managers", "clubs", "individual"]),
        (["clubs", "nations", "domestic_leagues"], ["clubs", "international", "managers"]),
        (["clubs", "nations", "continental"], ["clubs", "individual", "managers"]),
    ]

    def build_safe_pools():
        return {
            "clubs": [
                x for x in data.get("clubs", [])
                if x in [
                    "Real Madrid", "Barcelona", "Manchester City", "Liverpool",
                    "Manchester United", "Chelsea", "Arsenal", "Bayern Munich",
                    "Juventus", "Inter Milan", "AC Milan", "Atletico Madrid",
                    "PSG", "Paris Saint-Germain"
                ]
            ] or data.get("clubs", []),

            "nations": [
                x for x in data.get("nations", [])
                if x in [
                    "France", "Brazil", "Argentina", "Germany", "Spain",
                    "England", "Portugal", "Italy", "Netherlands", "Belgium"
                ]
            ] or data.get("nations", []),

            "managers": [
                x for x in data.get("managers", [])
                if x in [
                    "Pep Guardiola", "Jurgen Klopp", "Carlo Ancelotti",
                    "Jose Mourinho", "Zinedine Zidane", "Thomas Tuchel",
                    "Diego Simeone", "Luis Enrique", "Antonio Conte",
                    "Alex Ferguson", "Mikel Arteta"
                ]
            ] or data.get("managers", []),

            "domestic_leagues": [
                x for x in data.get("domestic_leagues", [])
                if x in ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1"]
            ] or data.get("domestic_leagues", []),

            "continental": [
                x for x in data.get("continental", [])
                if x in ["UEFA Champions League", "UEFA Europa League", "FIFA Club World Cup"]
            ] or data.get("continental", []),

            "international": [
                x for x in data.get("international", [])
                if x in ["FIFA World Cup", "UEFA European Championship", "Copa America", "Africa Cup of Nations"]
            ] or data.get("international", []),

            "individual": [
                x for x in data.get("individual", [])
                if x in [
                    "Ballon d'Or",
                    "FIFA Best Men's Player",
                    "UEFA Men's Player of the Year",
                    "Premier League Golden Boot",
                    "Champions League Top Scorer"
                ]
            ] or data.get("individual", []),
        }

    def build_smart_board():
        safe_pools = build_safe_pools()
        col_types, row_types = random.choice(BOARD_TEMPLATES)
        col_types = col_types[:]
        row_types = row_types[:]
        random.shuffle(col_types)
        random.shuffle(row_types)

        cols_out, rows_out = [], []
        used_labels = set()

        def pick_label(category_type):
            source_pool = safe_pools.get(category_type, []) or data.get(category_type, [])
            pool = [x for x in source_pool if x not in used_labels]
            if not pool:
                pool = source_pool or data.get(category_type, [])
            label = random.choice(pool)
            used_labels.add(label)
            return {
                "label": label,
                "type": category_type,
                "emoji": TYPE_EMOJI.get(category_type, "⚽")
            }

        for t in col_types:
            cols_out.append(pick_label(t))

        for t in row_types:
            rows_out.append(pick_label(t))

        return cols_out, rows_out

    def validate_board_with_ai(cols, rows):
        """
        ترجع:
        True  -> البورد صالح (9 لاعبين مختلفين بالفعل، كل واحد في خانته)
        False -> البورد غير صالح
        None  -> تعذر التحقق
        """
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            print("Missing GROQ_API_KEY in environment variables")
            return None

        # ابني نص الـ 9 خانات بشكل صريح
        cells_text = ""
        cell_keys = []
        for ri, r in enumerate(rows):
            for ci, c in enumerate(cols):
                key = f"R{ri+1}C{ci+1}"
                cell_keys.append(key)
                cells_text += (
                    f"{key}: "
                    f"[{c['type']}={c['label']}] ∩ [{r['type']}={r['label']}]\n"
                )

        system_prompt = (
            "You are a strict football database expert with complete knowledge "
            "up to the 2025/2026 season. "
            "Follow the output format exactly. No explanations."
        )

        prompt = f"""For each of the 9 grid cells below, name ONE real football player who satisfies BOTH conditions SIMULTANEOUSLY (the two conditions must have overlapped in time during their career).

{cells_text}
⚠️ Hard constraints:
1. Both conditions per cell must have been true AT THE SAME TIME (temporal overlap).
   - Club × Manager: player and manager must have been at the SAME club or national team at the SAME time.
   - Club × League: player must have played in that league WHILE at a club in that league.
   - Club × International tournament (Copa America, AFCON, World Cup, Euros): player must have ACTUALLY WON OR PLAYED in that tournament — nationality/eligibility alone is not enough. A Portuguese player has NEVER played in Copa America → invalid.
   - Club × Individual award (Ballon d'Or etc.): player must have won/been nominated for the award WHILE at that club.
2. All 9 players must be DIFFERENT people.
3. If ANY cell has no valid player, or you cannot find 9 distinct players, output only: INVALID

Output format (if valid):
R1C1: <Full English Name>
R1C2: <Full English Name>
R1C3: <Full English Name>
R2C1: <Full English Name>
R2C2: <Full English Name>
R2C3: <Full English Name>
R3C1: <Full English Name>
R3C2: <Full English Name>
R3C3: <Full English Name>

If not possible: INVALID"""

        payload = json.dumps({
            "model": "moonshotai/kimi-k2-instruct",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": prompt}
            ],
            "temperature": 0.0,
            "max_tokens": 300
        }).encode("utf-8")

        url = "https://api.groq.com/openai/v1/chat/completions"

        try:
            req = urllib_req.Request(url, data=payload, headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent":    "Mozilla/5.0"
            })
            with urllib_req.urlopen(req, timeout=30) as resp:
                response_data = json.loads(resp.read().decode("utf-8"))

            ai_text = response_data["choices"][0]["message"]["content"].strip()
            print("AI tiki board response:\n", ai_text)

            # لو رجع INVALID
            if "INVALID" in ai_text.upper():
                return False

            # استخرج الأسماء من الرد
            found = {}
            for line in ai_text.splitlines():
                line = line.strip()
                for key in cell_keys:
                    if line.upper().startswith(key + ":"):
                        name = line[len(key)+1:].strip()
                        if name:
                            found[key] = name
                        break

            # لازم يكون عندنا 9 خانات
            if len(found) < 9:
                print(f"AI only filled {len(found)}/9 cells → invalid")
                return False

            # تحقق إن الأسماء كلها مختلفة (case-insensitive)
            names_lower = [v.lower() for v in found.values()]
            if len(set(names_lower)) < 9:
                dupes = [n for n in names_lower if names_lower.count(n) > 1]
                print(f"Duplicate players detected: {dupes} → invalid")
                return False

            print("Board validated — 9 distinct players confirmed")
            return True

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="ignore")
            print("AI HTTP Error in tiki validation:", e.code, error_body)
            return None
        except Exception as e:
            print("AI Validation Error:", repr(e))
            return None

    MAX_RETRIES = 8
    last_generated_board = None

    for attempt in range(MAX_RETRIES):
        cols, rows = build_smart_board()
        last_generated_board = {"cols": cols, "rows": rows}
        verdict = validate_board_with_ai(cols, rows)

        if verdict is True:
            return jsonify(last_generated_board)

        if verdict is None:
            # لو الـ AI وقع، نرجع آخر بورد متوازن متولد بدل fallback ثابت
            print("AI unavailable during tiki validation; returning balanced generated board")
            return jsonify(last_generated_board)

        time.sleep(0.35)

    # لو فشل التحقق في كل المحاولات، نرجع آخر بورد متولد بدل safe fallback
    if last_generated_board:
        print("No AI-approved tiki board found after retries; returning last balanced generated board")
        return jsonify(last_generated_board)

    return jsonify({"error": "Failed to generate tiki board"}), 500


@app.route("/api/tiki-example-player", methods=["POST"])
def tiki_example_player():
    """يرجع لاعب كمثال لتقاطع معين في البورد (لاستخدامه في حالة الاستسلام)"""
    user = get_user_by_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return jsonify({"player": "—"}), 200

    body = request.json or {}
    col_cat = body.get("col_cat", {})
    row_cat = body.get("row_cat", {})
    col_label = col_cat.get("label", "")
    row_label = row_cat.get("label", "")
    col_type  = col_cat.get("type", "")
    row_type  = row_cat.get("type", "")

    TYPE_AR = {
        "clubs":            "ناديه",
        "nations":          "جنسيته",
        "managers":         "اشتغل معه كمدرب",
        "domestic_leagues": "فاز بدوري",
        "continental":      "فاز بـ",
        "international":    "فاز بـ",
        "individual":       "كسب جائزة",
    }
    col_desc = TYPE_AR.get(col_type, col_type)
    row_desc = TYPE_AR.get(row_type, row_type)

    system_prompt = (
        "You are an elite football historian with complete knowledge up to the 2025/2026 season. "
        "Reply ONLY with the player's full English name. No explanations, no punctuation, nothing else."
    )
    prompt = f"""Name ONE real football player who satisfies BOTH conditions at any point in their career:
Condition 1 ({col_type}): {col_label}
Condition 2 ({row_type}): {row_label}

Rules:
- Clubs: counts if the player ever played, was loaned, or registered at the club.
- Managers/Coaches: counts if the manager ever worked with the player at ANY club OR national team — even briefly.
- Leagues/Competitions: counts if the player ever competed in or won it.
- National teams: counts if the player ever represented or was eligible for that country.
- Individual awards: counts if the player ever won or was officially nominated.
- Use data up to and including the 2025/2026 season.
- Reply with ONLY the player's full English name. Nothing else."""

    payload = json.dumps({
        "model": "moonshotai/kimi-k2-instruct",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 30
    }).encode("utf-8")

    url = "https://api.groq.com/openai/v1/chat/completions"

    try:
        req = urllib_req.Request(url, data=payload, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "Mozilla/5.0"
        })
        with urllib_req.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        player = data["choices"][0]["message"]["content"].strip()
        # Clean up any unexpected output
        player = player.split("\n")[0].strip().rstrip(".")
        return jsonify({"player": player or "—"})
    except Exception as e:
        print(f"tiki-example-player error: {e}")
        return jsonify({"player": "—"}), 200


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

    HARD_NAMES = {
        "الدرفيلد": "alderweireld", "الدرويلد": "alderweireld",
        "الدرفيرلد": "alderweireld", "الديرفيلد": "alderweireld",
        "فان بيرسي": "van persie", "فان بيرسى": "van persie",
        "فيرتونغن": "vertonghen", "فيرتونجن": "vertonghen",
        "دي بروين": "de bruyne", "دي برويني": "de bruyne", "دي برين": "de bruyne",
        "ازار": "hazard", "هازار": "hazard", "ايزار": "hazard",
        "لوكاكو": "lukaku", "لوكاكيو": "lukaku",
        "كومباني": "kompany",
        "فيتسيل": "witsel", "ويتسيل": "witsel",
        "دنبيلي": "dembele", "دمبيلي": "dembele", "دومبيلي": "dembele",
        "كيان": "tielemans", "تيليمانس": "tielemans",
        "كاستاني": "castagne", "كارسداورب": "carsdalorp",
        "كيميتش": "kimmich", "كيميش": "kimmich",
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
        "جنابري": "gnabry",
        "كلوسه": "klose", "كلوزه": "klose",
        "بالاك": "ballack",
        "فريدريش": "friedrich",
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
        "فيرمينو": "firmino", "فيرمينيو": "firmino",
        "ميليتاو": "militao", "ميليتاوف": "militao",
        "ديبالا": "dybala", "دي بالا": "dybala",
        "فابينيو": "fabinho",
        "اليسون": "alisson",
        "ثياغو": "thiago",
        "رافينيا": "raphinha",
        "ريتشارليسون": "richarlison", "ريتشارلسون": "richarlison",
        "فريد": "fred",
        "كاسيميرو": "casemiro",
        "ويليان": "willian",
        "كوتينيو": "coutinho", "كوتينهو": "coutinho",
        "مبابي": "mbappe", "كيليان": "mbappe", "كيلي": "mbappe",
        "بنزيمة": "benzema", "بنزيما": "benzema",
        "جيرو": "giroud",
        "بوغبا": "pogba",
        "كانتي": "kante", "انتي": "kante",
        "زيدان": "zidane",
        "تريزيجيه": "trezeguet",
        "فارانه": "varane", "فاران": "varane",
        "لوريس": "lloris",
        "ديمبيلي": "dembele", "دمبيلي": "dembele",
        "كومان": "koeman",
        "ماتيدي": "matuidi",
        "ليمار": "lemar",
        "نزو": "enzo fernandez",
        "سيسوكو": "sissoko",
        "اوسمان": "dembele",
        "فيراتي": "verratti", "فيراتى": "verratti",
        "إيمسي": "immobile", "ايموبيلي": "immobile",
        "بيلوتي": "belotti",
        "باراتشي": "barella", "باريلا": "barella",
        "كيسا": "chiesa",
        "بوتاتشي": "bonucci", "بونوتشي": "bonucci",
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
        "بيلينجهام": "bellingham",
        "فودين": "foden",
        "فيل فودين": "foden",
        "جيمس": "james",
        "ريس جيمس": "james",
        "فان ديك": "van dijk", "فيرجيل": "van dijk",
        "دي ليخت": "de ligt", "دي ليت": "de ligt",
        "دي يونج": "de jong", "دي يونغ": "de jong",
        "دي بيك": "van de beek", "فان دي بيك": "van de beek",
        "ستيجن": "ter stegen",
        "بيبي": "depay", "ديباي": "depay", "ميمفيس": "depay",
        "رابهيلوت": "raphael varane",
        "هالاند": "haaland", "إيرلينج": "haaland",
        "اريكسن": "eriksen", "إريكسن": "eriksen", "إريكسون": "eriksen",
        "سبالتي": "spaletti",
        "لينهارت": "lindelof", "ليندلوف": "lindelof",
        "فورسبرغ": "forsberg",
        "ايكسن": "eksen",
        "بيرج": "berg",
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
        "أوبامايانج": "aubameyang", "أوباميانج": "aubameyang", "أوبامياك": "aubameyang",
        "اونانا": "onana", "أندريه أونانا": "onana",
        "محرز": "mahrez",
        "منير": "munir",
        "بولاهي": "brahimi",
        "سليماني": "slimani",
        "فيكير": "fekir",
        "زيلالي": "zelalem",
        "توريه": "toure", "يايا توريه": "yaya توريه",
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

    if judge_mode == "tiki":
        col_cat  = body.get("col_cat", {})
        row_cat  = body.get("row_cat", {})
        col_label = col_cat.get("label", "")
        row_label = row_cat.get("label", "")
        col_type  = col_cat.get("type", "")
        row_type  = row_cat.get("type", "")
        used_players = body.get("used_players", [])  # لاعبين اتأكدوا في نفس البورد

        system_prompt = (
            "You are an elite football historian and database expert. "
            "Your knowledge covers ALL transfers, coaching appointments, tournament results, "
            "and individual awards up to and including the 2025/2026 season. "
            "You reply in a strict format: either 'YES: <Full English Name>' or 'NO'. Nothing else."
        )

        used_block = ""
        if used_players:
            used_list = ", ".join(used_players)
            used_block = f"""
⛔ ALREADY USED in this board (do NOT accept these players even if they qualify):
{used_list}
If the guessed player matches any name above (same player, any spelling) → reply NO.
"""

        prompt = f"""Target Player Guess: "{guess}"
{used_block}
Step 1 — Identify the real-world player.
Be highly flexible with Arabic/English transliterations, nicknames (e.g. 'صلاح', 'KDB', 'هالاند', 'ابو مكة'), abbreviations, and spelling mistakes.

Step 2 — Verify SIMULTANEOUS overlap of BOTH conditions.
Condition 1 ({col_type}): {col_label}
Condition 2 ({row_type}): {row_label}

⚠️ CRITICAL OVERLAP RULE — read carefully:
Both conditions must have been TRUE AT THE SAME TIME during the player's career.
It is NOT enough that they happened at different points in time.

Examples of what does NOT count:
• A player played for Club X in 2010, and Manager Y joined Club X in 2016 — they never overlapped → NO
• A player won Award Z in 2015, and played for Club X in 2020 — if Award Z was not won while at Club X → check if condition is club-based; if so → NO unless the award was won during the club spell

What DOES count (overlap examples):
• Clubs: player was registered/playing at the club at the same time the manager was coaching there → YES
• Managers: manager was the head coach (or assistant) of the club OR national team WHILE the player was there → YES
• Leagues/Competitions: player competed in the league/competition DURING a season they were at a qualifying club → YES
• National teams: player represented the country in a match → YES (nationality is permanent)
• Individual awards (Ballon d'Or etc.): player won or was officially nominated in that specific award cycle → YES

Additional rules:
• Clubs: includes loans, short stints, youth academy, reserve team — but ONLY while the manager was also there.
• Managers at national teams count equally to club managers — must overlap with player's time in that squad.
• Use data through the full 2025/2026 season.
• If the player is unclear, fictional, or the overlap cannot be confirmed → reply NO.

Reply format — STRICTLY one of:
YES: <player's full canonical English name>
NO"""

    elif judge_mode == "diagnosis":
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

    else:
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
        "model": "moonshotai/kimi-k2-instruct",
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
            req = urllib_req.Request(url, data=payload, headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Mozilla/5.0"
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
# Routes: Match History (Leaderboard)
# ==========================================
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


if __name__ == "__main__":
    app.run(debug=True, port=5000)
