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
# Routes: Wager Sessions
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
# Route: /api/tiki-board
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
                    "PSG", "Paris Saint-Germain", "Borussia Dortmund", "Ajax",
                    "Porto", "Sevilla", "Valencia", "Napoli", "Roma",
                    "Tottenham", "Lazio", "Bayer Leverkusen", "Lyon", "Monaco"
                ]
            ] or data.get("clubs", []),

            "nations": [
                x for x in data.get("nations", [])
                if x in [
                    "France", "Brazil", "Argentina", "Germany", "Spain",
                    "England", "Portugal", "Italy", "Netherlands", "Belgium",
                    "Morocco", "Senegal", "Croatia", "Uruguay", "Colombia",
                    "Egypt", "Algeria", "Nigeria", "Ivory Coast", "Mexico"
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
        col_types_template, row_types_template = random.choice(BOARD_TEMPLATES)
        col_types = col_types_template[:]
        row_types = row_types_template[:]
        random.shuffle(col_types)
        random.shuffle(row_types)

        cols_out, rows_out = [], []
        used_labels = set()

        def pick_label(category_type):
            source_pool = safe_pools.get(category_type, []) or data.get(category_type, [])
            pool = [x for x in source_pool if x not in used_labels]
            if not pool:
                pool = source_pool or data.get(category_type, [])
            if not pool:
                raise ValueError(f"Empty pool for category: {category_type}")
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

        # تحقق إن الـ types مش بتتكرر جوه الـ cols أو الـ rows (template integrity check)
        col_types_actual = [c["type"] for c in cols_out]
        row_types_actual = [r["type"] for r in rows_out]
        if len(set(col_types_actual)) < 3 or len(set(row_types_actual)) < 3:
            raise ValueError(f"Template violated: cols={col_types_actual}, rows={row_types_actual}")

        return cols_out, rows_out

    def validate_board_with_ai(cols, rows):
        """
        ترجع:
        (True,  {cell_key: player_name})  -> البورد صالح + 9 لاعبين جاهزين للاستسلام
        (False, None)                     -> البورد غير صالح
        (None,  None)                     -> تعذر التحقق (AI غير متاح)
        """
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return None, None

        TYPE_LABELS = {
            "clubs": "Club",
            "nations": "Nation (player must be a capped international AND have actually played for this national team)",
            "managers": "Manager (player must have been DIRECTLY coached by this manager — same club same season, OR manager coached this player's national team)",
            "domestic_leagues": "Domestic League (player must have WON this league title)",
            "continental": "Continental Trophy (player must have WON this trophy — e.g. UCL winner, not just participant)",
            "international": "International Tournament (player must have WON this tournament with their national team — e.g. World Cup winner)",
            "individual": "Individual Award (player must have personally WON this award)",
        }

        cell_keys = []
        cells_text = ""
        for ri, r in enumerate(rows):
            for ci, c in enumerate(cols):
                key = f"R{ri+1}C{ci+1}"
                cell_keys.append(key)
                col_label = f"[{TYPE_LABELS.get(c['type'], c['type'])}] {c['label']}"
                row_label = f"[{TYPE_LABELS.get(r['type'], r['type'])}] {r['label']}"
                cells_text += f"{key}: {col_label}  x  {row_label}\n"

        system_prompt = (
            "You are a football database expert. Knowledge up to 2025/2026 season. "
            "Output only the requested format, nothing else."
        )

        prompt = f"""Fill each cell with ONE real player who satisfies BOTH conditions. Read each condition type carefully.

CRITICAL RULES:
(1) All 9 players must be DIFFERENT people.
(2) For each condition type, the requirement is:
    - [Club]: player played for this club at some point in career.
    - [Nation]: player is a capped international for this nation AND actually played international matches.
    - [Manager]: player was DIRECTLY coached by this manager — they must have been at the SAME CLUB in the SAME SEASON, OR the manager coached this player's national team. Being contemporaries is NOT enough.
    - [Domestic League (WON)]: player WON this league title. Just playing in it is NOT enough.
    - [Continental Trophy (WON)]: player WON this trophy (e.g. Champions League winner medal). Reaching the final or playing in it is NOT enough.
    - [International Tournament (WON)]: player WON this tournament with their national team. Luka Modrić has NOT won the FIFA World Cup — Croatia was runner-up 2018. Dries Mertens has NOT won the UEFA Champions League. Only winners count.
    - [Individual Award (WON)]: player personally WON this award. Nominations do not count.
(3) If you are not 100% certain a player satisfies BOTH conditions → write NONE.

{cells_text}
Output exactly 9 lines:
R1C1: Name
R1C2: Name
...
R3C3: Name"""

        def _call_groq(model, extra_params, timeout_sec):
            """Helper يبعت request لـ Groq ويرجع ai_text أو None"""
            p = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": prompt}
                ],
                "temperature": 0.0,
                "max_tokens": 800,
            }
            p.update(extra_params)
            req = urllib_req.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps(p).encode("utf-8"),
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {api_key}",
                         "User-Agent": "Mozilla/5.0"}
            )
            with urllib_req.urlopen(req, timeout=timeout_sec) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            raw = resp_data["choices"][0]["message"].get("content", "")
            if isinstance(raw, list):
                return " ".join(b.get("text","") for b in raw if isinstance(b,dict) and b.get("type")=="text").strip()
            return (raw or "").strip()

        ai_text = None

        # المحاولة الأولى: compound-mini مع web search
        try:
            ai_text = _call_groq(
                "groq/compound-mini",
                {"search_settings": {"include_domains": ["transfermarkt.com", "transfermarkt.co.uk", "fbref.com", "soccerway.com"]}},
                timeout_sec=45
            )
            print("compound-mini board response:\n", ai_text)
        except Exception as e:
            print(f"compound-mini failed: {e} — falling back to kimi-k2")

        # Fallback: kimi-k2 بدون search
        if not ai_text:
            try:
                ai_text = _call_groq("moonshotai/kimi-k2-instruct", {}, timeout_sec=30)
                print("kimi-k2 fallback board response:\n", ai_text)
            except Exception as e:
                print(f"kimi-k2 also failed: {e}")
                return None, None

        try:
            found = {}
            for line in ai_text.splitlines():
                line = line.strip()
                for key in cell_keys:
                    if line.upper().startswith(key + ":"):
                        name = line[len(key)+1:].strip()
                        if name and name.upper() != "NONE":
                            found[key] = name
                        break

            # لازم يكون 9 خانات مكتملة
            if len(found) < 9:
                print(f"Only {len(found)}/9 cells filled → invalid")
                return False, None

            # لازم كل اللاعبين مختلفين
            names_lower = [v.lower() for v in found.values()]
            if len(set(names_lower)) < 9:
                print(f"Duplicate players → invalid")
                return False, None

            # =====================================================
            # Second pass: تحقق من صحة كل لاعب على حدة
            # =====================================================
            verify_lines = ""
            cell_info = {}
            for ri, r in enumerate(rows):
                for ci, c in enumerate(cols):
                    key = f"R{ri+1}C{ci+1}"
                    if key in found:
                        col_label_v = f"[{TYPE_LABELS.get(c['type'], c['type'])}] {c['label']}"
                        row_label_v = f"[{TYPE_LABELS.get(r['type'], r['type'])}] {r['label']}"
                        cell_info[key] = (col_label_v, row_label_v)
                        verify_lines += f"{key}: Player={found[key]} | Cond1={col_label_v} | Cond2={row_label_v}\n"

            verify_prompt = f"""Verify each player against BOTH conditions. Answer YES or NO for each line.

STRICT RULES:
- [WON]: means the player/nation actually WON the trophy/tournament/award. Runner-up, finalist, participant = NO.
- FIFA World Cup WON: England won in 1966 only. Any England player born after ~1950 who didn't play in 1966 = NO.
- UCL WON: player must have a Champions League winner's medal.
- [Manager]: player was coached directly by that manager — same club same season OR manager coached their national team.
- If uncertain → NO.

{verify_lines}
Output exactly {len(found)} lines, format:
R1C1: YES
R1C2: NO
...only use YES or NO"""

            verify_text = None
            try:
                verify_text = _call_groq(
                    "groq/compound-mini",
                    {"search_settings": {"include_domains": ["transfermarkt.com", "fbref.com", "soccerway.com"]}},
                    timeout_sec=40
                )
                print("Verification pass response:\n", verify_text)
            except Exception as e:
                print(f"Verification pass failed: {e} — skipping second check")

            if verify_text:
                rejected = []
                for line in verify_text.splitlines():
                    line = line.strip()
                    for key in cell_keys:
                        if line.upper().startswith(key + ":"):
                            verdict_str = line[len(key)+1:].strip().upper()
                            if verdict_str.startswith("NO"):
                                rejected.append(key)
                                print(f"  ✗ {key} ({found.get(key)}) rejected by verifier")
                            break
                if rejected:
                    print(f"Board failed verification — {len(rejected)} cells wrong → retrying")
                    return False, None

            print("Board OK — 9 distinct players:", list(found.values()))
            return True, found

        except Exception as e:
            print("Validation parse error:", repr(e))
            return None, None

    # =========================================================
    # الـ loop الرئيسي — البورد لا يُرجع إلا لو AI وافق عليه
    # =========================================================
    MAX_RETRIES = 8

    for attempt in range(MAX_RETRIES):
        try:
            cols, rows = build_smart_board()
        except ValueError as e:
            print(f"Attempt {attempt+1}/{MAX_RETRIES}: board generation failed — {e}, retrying...")
            time.sleep(0.1)
            continue

        verdict, example_players = validate_board_with_ai(cols, rows)

        if verdict is True:
            return jsonify({"cols": cols, "rows": rows, "example_players": example_players})

        if verdict is None:
            # AI فشل في الـ call — جرّب board جديد
            print(f"Attempt {attempt+1}/{MAX_RETRIES}: AI unavailable, retrying with new board...")
            time.sleep(0.5)
            continue

        # verdict is False → البورد مش صالح، جرّب واحد جديد
        print(f"Attempt {attempt+1}/{MAX_RETRIES}: board invalid, retrying...")
        time.sleep(0.35)

    print("No valid tiki board found after all retries")
    return jsonify({"error": "لم يتم العثور على بورد صالح، حاول مرة أخرى"}), 500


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
    used_players = body.get("used_players", [])

    system_prompt = (
        "You are a football expert. Knowledge through 2025/2026 season. "
        "Reply with ONLY the player's full English name. Nothing else."
    )

    used_block = ""
    if used_players:
        used_block = f"\nAlready used — do NOT repeat any of these players: {', '.join(used_players)}\n"

    TYPE_LABELS_EX = {
        "clubs": "Club",
        "nations": "Nation (capped international)",
        "managers": "Manager (DIRECTLY coached by — same club same season OR coached national team)",
        "domestic_leagues": "Domestic League (WON the title)",
        "continental": "Continental Trophy (WON — e.g. UCL winner medal)",
        "international": "International Tournament (WON with national team)",
        "individual": "Individual Award (personally WON)",
    }
    col_display = f"[{TYPE_LABELS_EX.get(col_type, col_type)}] {col_label}"
    row_display = f"[{TYPE_LABELS_EX.get(row_type, row_type)}] {row_label}"

    prompt = f"""Name ONE real player who satisfies BOTH conditions:
- {col_display}
- {row_display}
{used_block}
Rules:
- [Manager]: player must have been DIRECTLY coached — same club same season OR manager coached their national team. Being contemporaries is NOT enough.
- [Continental Trophy / International Tournament / Domestic League]: player must have WON it. Finalist or participant does NOT count.
- [Individual Award]: player must have WON it personally.
- Do NOT suggest a player unless you are certain they satisfy both conditions.
- The player must be different from anyone in the already-used list.
Reply with only the player's full English name."""

    payload = json.dumps({
        "model": "groq/compound-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 100,
        "include_domains": ["transfermarkt.com", "transfermarkt.co.uk", "fbref.com", "soccerway.com"]
    }).encode("utf-8")

    url = "https://api.groq.com/openai/v1/chat/completions"

    try:
        req = urllib_req.Request(url, data=payload, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "Mozilla/5.0"
        })
        with urllib_req.urlopen(req, timeout=25) as resp:
            resp_data = json.loads(resp.read().decode("utf-8"))

        raw_content = resp_data["choices"][0]["message"].get("content", "")
        if isinstance(raw_content, list):
            player = " ".join(
                block.get("text", "") for block in raw_content
                if isinstance(block, dict) and block.get("type") == "text"
            ).strip()
        else:
            player = (raw_content or "").strip()

        player = player.split("\n")[0].strip().rstrip(".")
        # فلترة ردود الـ AI اللي مش أسماء لاعبين
        NO_PLAYER_PHRASES = [
            "no such player", "no player", "does not exist", "cannot find",
            "impossible", "none", "n/a", "not possible", "no one", "no valid",
            "there is no", "i cannot", "i don't know", "unknown"
        ]
        if any(phrase in player.lower() for phrase in NO_PLAYER_PHRASES):
            player = "—"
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
        used_players = body.get("used_players", [])

        system_prompt = (
            "You are a football expert. Knowledge through 2025/2026 season. "
            "Reply ONLY in format: YES: <Full English Name>  OR  NO"
        )

        used_block = ""
        if used_players:
            used_block = f"\nAlready used (reject even if valid): {', '.join(used_players)}\n"

        TYPE_LABELS_J = {
            "clubs": "Club",
            "nations": "Nation (player is a capped international for this nation)",
            "managers": "Manager (player was DIRECTLY coached by this manager — same club same season, OR manager coached this national team)",
            "domestic_leagues": "Domestic League (player WON this league title)",
            "continental": "Continental Trophy (player WON this trophy — e.g. UCL winner medal)",
            "international": "International Tournament (player WON this tournament with their national team)",
            "individual": "Individual Award (player personally WON this award)",
        }
        col_display = f"[{TYPE_LABELS_J.get(col_type, col_type)}] {col_label}"
        row_display = f"[{TYPE_LABELS_J.get(row_type, row_type)}] {row_label}"

        prompt = f"""Player guess: "{guess}"
{used_block}
Cell conditions:
- {col_display}
- {row_display}

RULES — apply strictly:
1. Identify the player from the guess (accept Arabic, nicknames, typos).
2. Check BOTH conditions independently:

   [Club]: Did this player play for this club? ✓/✗
   [Nation]: Is this player a capped international for this nation? ✓/✗
   [Manager]: Was this player DIRECTLY coached by this manager?
      → Same club, same season(s) — OR — manager coached their national team.
      → Being contemporaries in the same era is NOT enough.
      → Example: Müller + Mourinho → NO (Mourinho never managed Bayern or Germany).
   [Domestic League (WON)]: Did this player WIN this league title (not just play in it)? ✓/✗
   [Continental Trophy (WON)]: Did this player WIN this trophy?
      → UCL: player must have a winner's medal. Reaching the final is NOT enough.
      → Mertens has NOT won the UCL. Only actual winners count.
   [International Tournament (WON)]: Did this player WIN this tournament with their nation?
      → FIFA World Cup: player's nation must have won AND player played. Croatia 2018 = runner-up = NO for Modrić.
      → AFCON, Euros, Copa America: same rule — winner only.
   [Individual Award (WON)]: Did this player personally WIN this award? Nominations = NO.

3. Only reply YES if BOTH conditions are clearly satisfied. When in doubt → NO.
4. If used_players list given, reject that player even if valid.

Reply: YES: <canonical English name>  OR  NO"""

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

    # tiki mode يستخدم groq/compound-mini عشان عنده built-in web search
    # باقي الـ modes (diagnosis, football) بيستخدموا kimi-k2 العادي عشان أسرع
    use_compound = (judge_mode == "tiki")

    if use_compound:
        payload_dict = {
            "model": "groq/compound-mini",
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
            "model": "moonshotai/kimi-k2-instruct",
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
# Routes: Match History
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
