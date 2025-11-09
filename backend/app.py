from flask import Flask, request, jsonify
from typing import Dict, List

app = Flask(__name__)

# --- DATI IN MEMORIA (per ora; poi metteremo il database) ---
students: List[Dict] = [
    {"id": 1, "name": "Luca", "points": 120, "badges": []},
    {"id": 2, "name": "Sara", "points": 95, "badges": ["starter"]},
]

missions: List[Dict] = [
    {"code": "WEEKLY_RUN", "title": "Corsa settimanale", "points": 20},
    {"code": "TEAM_WORK",  "title": "Missione di squadra", "points": 15},
]


def find_student(sid: int):
    """Cerca uno studente per id"""
    return next((s for s in students if s["id"] == sid), None)


# --- HEALTHCHECK ---
@app.get("/health")
def health():
    return jsonify(status="ok")


# --- STUDENTI ---
@app.get("/students")
def get_students():
    """Ritorna tutti gli studenti (lista)"""
    return jsonify(students)


@app.get("/students/<int:sid>")
def get_student(sid: int):
    """Dettaglio di uno studente"""
    s = find_student(sid)
    if not s:
        return jsonify(error="student_not_found", id=sid), 404
    return jsonify(s)


@app.post("/students")
def create_student():
    """Crea nuovo studente (id + name)"""
    data = request.get_json(silent=True) or {}
    if "id" not in data or "name" not in data:
        return jsonify(error="invalid_payload", expected={"id": "int", "name": "str"}), 400

    if find_student(int(data["id"])):
        return jsonify(error="student_exists", id=data["id"]), 409

    new_student = {
        "id": int(data["id"]),
        "name": str(data["name"]).strip(),
        "points": 0,
        "badges": [],
    }
    students.append(new_student)
    return jsonify(new_student), 201


# --- PUNTI / CLASSIFICA ---
@app.post("/points")
def add_points():
    """Aggiunge punti a uno studente"""
    data = request.get_json(silent=True) or {}
    try:
        sid = int(data.get("id", -1))
        delta = int(data.get("points", 0))
    except (TypeError, ValueError):
        return jsonify(error="invalid_payload", expected={"id": "int", "points": "int"}), 400

    if delta == 0:
        return jsonify(error="no_points_changed"), 400

    s = find_student(sid)
    if not s:
        return jsonify(error="student_not_found", id=sid), 404

    s["points"] += delta
    if s["points"] < 0:
        s["points"] = 0
    return jsonify(s), 200


@app.get("/leaderboard")
def leaderboard():
    """Classifica decrescente per punti"""
    ordered = sorted(students, key=lambda s: s["points"], reverse=True)
    return jsonify([
        {
            "rank": i + 1,
            "id": s["id"],
            "name": s["name"],
            "points": s["points"],
            "badges": s["badges"]
        }
        for i, s in enumerate(ordered)
    ])


# --- MISSIONI ---
@app.get("/missions")
def get_missions():
    """Mostra le missioni disponibili"""
    return jsonify(missions)


@app.post("/missions/assign")
def assign_mission():
    """Assegna i punti di una missione a uno studente"""
    data = request.get_json(silent=True) or {}
    s = find_student(int(data.get("id", -1)))
    if not s:
        return jsonify(error="student_not_found"), 404

    m = next((m for m in missions if m["code"] == data.get("code")), None)
    if not m:
        return jsonify(error="mission_not_found"), 404

    s["points"] += int(m["points"])
    return jsonify({"student": s, "mission": m})


# --- BADGE ---
@app.post("/badges/grant")
def grant_badge():
    """Concede un badge a uno studente"""
    data = request.get_json(silent=True) or {}
    s = find_student(int(data.get("id", -1)))
    if not s:
        return jsonify(error="student_not_found"), 404

    badge = str(data.get("badge", "")).strip()
    if not badge:
        return jsonify(error="invalid_badge"), 400

    if badge not in s["badges"]:
        s["badges"].append(badge)

    return jsonify(s), 200


if __name__ == "__main__":
    # Sviluppo locale
    app.run(debug=True)

