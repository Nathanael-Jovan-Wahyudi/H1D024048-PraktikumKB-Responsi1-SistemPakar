from flask import Flask, jsonify, render_template, request, session

from expert.engine import build_result_payload, evaluate_rules
from expert.knowledge_base import QUESTIONS, get_next_question_id, get_question_text, get_total_questions


app = Flask(__name__)
app.config["SECRET_KEY"] = "gachaprofile-secret-key"


def _get_answers():
    """Mengambil jawaban dari session."""
    if "answers" not in session:
        session["answers"] = {}
    return session["answers"]


def _to_bool(value):
    """Konversi berbagai format input jawaban ke boolean."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ["ya", "y", "yes", "true", "1"]:
            return True
        if lowered in ["tidak", "t", "no", "false", "0"]:
            return False
    if isinstance(value, int):
        return bool(value)
    return None


def _question_payload(question_id, answers):
    nomor = len(answers) + 1
    return {
        "selesai": False,
        "id": question_id,
        "nomor": nomor,
        "total": get_total_questions(),
        "pertanyaan": get_question_text(question_id),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/question")
def question():
    answers = _get_answers()
    next_qid = get_next_question_id(answers)

    if next_qid is None:
        profile_key, _ = evaluate_rules(answers)
        return jsonify(build_result_payload(profile_key, answers))

    return jsonify(_question_payload(next_qid, answers))


@app.route("/answer", methods=["POST"])
def answer():
    payload = request.get_json(silent=True) or {}
    question_id = payload.get("question_id")
    answer_value = _to_bool(payload.get("answer"))

    if answer_value is None:
        return jsonify({"error": "Jawaban harus Ya/Tidak"}), 400

    answers = _get_answers()
    if question_id is None:
        question_id = get_next_question_id(answers)

    if question_id not in QUESTIONS:
        return jsonify({"error": "ID pertanyaan tidak valid"}), 400

    answers[question_id] = answer_value
    session["answers"] = answers
    session.modified = True

    next_qid = get_next_question_id(answers)
    if next_qid is None:
        profile_key, _ = evaluate_rules(answers)
        return jsonify(build_result_payload(profile_key, answers))

    return jsonify(_question_payload(next_qid, answers))


@app.route("/restart")
def restart():
    session.pop("answers", None)
    return jsonify({"ok": True, "message": "Sesi direset"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
