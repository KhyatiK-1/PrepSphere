# import json
# from flask import Flask, render_template, request, session, redirect, url_for, jsonify
# from utils.ai_engine import generate_response
# from utils.planner import generate_study_plan
# from utils.users import create_user, validate_user, load_users, save_users
# import bleach
#
# app = Flask(__name__)
# app.secret_key = "prepsphere-secret-key"
#
# # FIX 4: Whitelist of safe HTML tags allowed in AI output
# ALLOWED_TAGS = ["b", "ul", "li", "br", "p"]
# ALLOWED_ATTRS = {}
#
# # ---------------- SAFE JSON PARSER ----------------
# def safe_json_parse(text):
#     try:
#         return json.loads(text)
#     except:
#         import re
#         match = re.search(r"\[.*\]", text, re.DOTALL)
#         if match:
#             try:
#                 return json.loads(match.group())
#             except:
#                 return None
#         return None
#
# # ---------------- LOGIN ----------------
# @app.route("/login", methods=["GET", "POST"])
# def login():
#     error = ""
#
#     if request.method == "POST":
#         username = request.form.get("username")
#         password = request.form.get("password")
#
#         if validate_user(username, password):
#             session["user"] = username
#             return redirect(url_for("index"))
#         else:
#             error = "Invalid credentials"
#
#     return render_template("login.html", error=error)
#
# # ---------------- REGISTER ----------------
# @app.route("/register", methods=["GET", "POST"])
# def register():
#     error = ""
#
#     if request.method == "POST":
#         username = request.form.get("username")
#         password = request.form.get("password")
#
#         if create_user(username, password):
#             return redirect(url_for("login"))
#         else:
#             error = "User already exists"
#
#     return render_template("register.html", error=error)
#
# # ---------------- LOGOUT ----------------
# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect(url_for("login"))
#
# # ---------------- HOME ----------------
# @app.route("/", methods=["GET", "POST"])
# def index():
#     if "user" not in session:
#         return redirect(url_for("login"))
#
#     response = ""
#     username = session["user"]
#
#     if request.method == "POST":
#         user_input = request.form.get("user_input")
#         plan_days = request.form.get("days")
#         action = request.form.get("action")
#
#         if not user_input:
#             return render_template("index.html", response="Please enter a topic.")
#
#         if action == "plan":
#             # FIX 5: Validate days server-side — reject 0 or negative numbers
#             try:
#                 plan_days = max(1, int(plan_days)) if plan_days else 5
#             except ValueError:
#                 plan_days = 5
#
#             plan_text = generate_study_plan(user_input, str(plan_days))
#             plan_data = safe_json_parse(plan_text)
#
#             if plan_data:
#                 users = load_users()
#
#                 if username not in users:
#                     return redirect(url_for("login"))
#
#                 if "topics" not in users[username]:
#                     users[username]["topics"] = {}
#
#                 users[username]["topics"][user_input] = {
#                     "plan": plan_data,
#                     "progress": {}
#                 }
#
#                 save_users(users)
#                 return redirect(url_for("dashboard"))
#
#             # FIX 6: Clear error message when JSON parsing fails (instead of showing raw AI text)
#             response = "<div class='response'>Could not generate a valid study plan. Please try again with a more specific topic.</div>"
#
#         else:
#             ai_response = generate_response(user_input)
#
#             # FIX 7: Sanitize AI output to prevent XSS — strip any <script> tags etc.
#             ai_response = bleach.clean(ai_response, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)
#
#             # FIX 8: Removed stale session goal prefix from ask responses
#             response = f"<div class='response'>{ai_response}</div>"
#
#     return render_template("index.html", response=response)
#
# # ---------------- DASHBOARD ----------------
# @app.route("/dashboard")
# def dashboard():
#     if "user" not in session:
#         return redirect(url_for("login"))
#
#     username = session["user"]
#     users = load_users()
#
#     if username not in users:
#         return redirect(url_for("login"))
#
#     return render_template(
#         "dashboard.html",
#         topics=users[username].get("topics", {})
#     )
#
# # FIX 9: Changed toggle to POST — GET routes should not mutate state
# @app.route("/toggle/<topic>/<int:day>", methods=["POST"])
# def toggle(topic, day):
#     if "user" not in session:
#         return jsonify({"status": "error"})
#
#     username = session["user"]
#     users = load_users()
#
#     if username not in users:
#         return jsonify({"status": "error"})
#
#     # FIX 10: Verify topic belongs to the session user before mutating
#     user_topics = users[username].get("topics", {})
#     if topic not in user_topics:
#         return jsonify({"status": "error"})
#
#     topic_data = user_topics[topic]
#     progress = topic_data.get("progress", {})
#
#     day_key = str(day)
#     progress[day_key] = not progress.get(day_key, False)
#
#     topic_data["progress"] = progress
#     users[username]["topics"][topic] = topic_data
#
#     save_users(users)
#
#     return jsonify({"status": "success", "new_state": progress[day_key]})
#
# # FIX 11: Changed delete to POST as well for same reason
# @app.route("/delete/<topic>", methods=["POST"])
# def delete_topic(topic):
#     if "user" not in session:
#         return jsonify({"status": "error"})
#
#     username = session["user"]
#     users = load_users()
#
#     if username not in users:
#         return jsonify({"status": "error"})
#
#     # FIX 12: Verify ownership before deleting
#     if topic in users[username].get("topics", {}):
#         del users[username]["topics"][topic]
#         save_users(users)
#
#     return jsonify({"status": "success"})
#
# if __name__ == "__main__":
#     app.run(debug=True)


import json
from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from utils.ai_engine import generate_response
from utils.planner import generate_study_plan
from utils.users import create_user, validate_user, load_users, save_users
from utils.quiz import generate_quiz
import bleach

app = Flask(__name__)
app.secret_key = "prepsphere-secret-key"

ALLOWED_TAGS = ["b", "ul", "li", "br", "p"]
ALLOWED_ATTRS = {}

# ---------------- SAFE JSON PARSER ----------------
def safe_json_parse(text):
    try:
        return json.loads(text)
    except:
        import re
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                return None
        return None

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if validate_user(username, password):
            session["user"] = username
            return redirect(url_for("index"))
        else:
            error = "Invalid credentials"
    return render_template("login.html", error=error)

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if create_user(username, password):
            return redirect(url_for("login"))
        else:
            error = "User already exists"
    return render_template("register.html", error=error)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- HOME ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    response = ""
    username = session["user"]

    if request.method == "POST":
        user_input = request.form.get("user_input")
        plan_days  = request.form.get("days")
        action     = request.form.get("action")

        if not user_input:
            return render_template("index.html", response="Please enter a topic.")

        if action == "plan":
            try:
                plan_days = max(1, int(plan_days)) if plan_days else 5
            except ValueError:
                plan_days = 5

            plan_text = generate_study_plan(user_input, str(plan_days))
            plan_data = safe_json_parse(plan_text)

            if plan_data:
                users = load_users()
                if username not in users:
                    return redirect(url_for("login"))
                if "topics" not in users[username]:
                    users[username]["topics"] = {}

                users[username]["topics"][user_input] = {
                    "plan":    plan_data,
                    "progress": {},
                    "quizzes":  {}
                }
                save_users(users)
                return redirect(url_for("dashboard"))

            response = "<div class='response'>Could not generate a valid study plan. Please try again with a more specific topic.</div>"

        else:
            ai_response = generate_response(user_input)
            ai_response = bleach.clean(ai_response, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)
            response    = f"<div class='response'>{ai_response}</div>"

    return render_template("index.html", response=response)

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    username = session["user"]
    users    = load_users()

    if username not in users:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        topics=users[username].get("topics", {})
    )

# ---------------- TOGGLE ----------------
@app.route("/toggle/<topic>/<int:day>", methods=["POST"])
def toggle(topic, day):
    if "user" not in session:
        return jsonify({"status": "error"})

    username    = session["user"]
    users       = load_users()

    if username not in users:
        return jsonify({"status": "error"})

    user_topics = users[username].get("topics", {})
    if topic not in user_topics:
        return jsonify({"status": "error"})

    topic_data = user_topics[topic]
    progress   = topic_data.get("progress", {})
    day_key    = str(day)
    progress[day_key] = not progress.get(day_key, False)

    topic_data["progress"]           = progress
    users[username]["topics"][topic] = topic_data
    save_users(users)

    return jsonify({"status": "success", "new_state": progress[day_key]})

# ---------------- DELETE TOPIC ----------------
@app.route("/delete/<topic>", methods=["POST"])
def delete_topic(topic):
    if "user" not in session:
        return jsonify({"status": "error"})

    username = session["user"]
    users    = load_users()

    if username not in users:
        return jsonify({"status": "error"})

    if topic in users[username].get("topics", {}):
        del users[username]["topics"][topic]
        save_users(users)

    return jsonify({"status": "success"})


# ================================================================
#  QUIZ ROUTES
# ================================================================

@app.route("/quiz/generate", methods=["POST"])
def quiz_generate():
    """AJAX: generate questions, store in session, return redirect URL."""
    if "user" not in session:
        return jsonify({"status": "error", "message": "Not logged in"})

    topic    = request.form.get("topic")
    day      = request.form.get("day")
    username = session["user"]
    users    = load_users()

    if username not in users:
        return jsonify({"status": "error", "message": "User not found"})

    topic_data = users[username].get("topics", {}).get(topic)
    if not topic_data:
        return jsonify({"status": "error", "message": "Topic not found"})

    day_int  = int(day)
    day_item = next((item for item in topic_data["plan"] if item["day"] == day_int), None)
    if not day_item:
        return jsonify({"status": "error", "message": "Day not found"})

    questions = generate_quiz(day_item["topic"], day_item["task"], day_int)

    if not questions:
        return jsonify({"status": "error", "message": "Could not generate quiz. Please try again."})

    session["quiz"] = {
        "topic":     topic,
        "day":       day,
        "day_topic": day_item["topic"],
        "day_task":  day_item["task"],
        "questions": questions
    }

    return jsonify({"status": "success", "redirect": url_for("quiz_page")})


@app.route("/quiz")
def quiz_page():
    """Renders the quiz with questions from session."""
    if "user" not in session:
        return redirect(url_for("login"))

    quiz_data = session.get("quiz")
    if not quiz_data:
        return redirect(url_for("dashboard"))

    return render_template("quiz.html", quiz=quiz_data)


@app.route("/quiz/submit", methods=["POST"])
def quiz_submit():
    """Grade answers, save to users.json, redirect to results."""
    if "user" not in session:
        return redirect(url_for("login"))

    quiz_data = session.get("quiz")
    if not quiz_data:
        return redirect(url_for("dashboard"))

    username  = session["user"]
    topic     = quiz_data["topic"]
    day       = quiz_data["day"]
    questions = quiz_data["questions"]

    results = []
    score   = 0

    for i, q in enumerate(questions):
        user_answer    = request.form.get(f"q{i}", "")
        correct_answer = q["answer"].upper()
        is_correct     = user_answer.upper() == correct_answer

        if is_correct:
            score += 1

        results.append({
            "question":    q["question"],
            "options":     q["options"],
            "user_answer": user_answer.upper() if user_answer else "—",
            "correct":     correct_answer,
            "is_correct":  is_correct,
            "explanation": q.get("explanation", "")
        })

    # Persist result
    users      = load_users()
    topic_data = users[username].get("topics", {}).get(topic)

    if topic_data is not None:
        if "quizzes" not in topic_data:
            topic_data["quizzes"] = {}
        topic_data["quizzes"][str(day)] = {
            "score":   score,
            "total":   len(questions),
            "results": results
        }
        users[username]["topics"][topic] = topic_data
        save_users(users)

    session["quiz_results"] = {
        "topic":     topic,
        "day":       day,
        "day_topic": quiz_data["day_topic"],
        "score":     score,
        "total":     len(questions),
        "results":   results
    }
    session.pop("quiz", None)

    return redirect(url_for("quiz_results"))


@app.route("/quiz/results")
def quiz_results():
    """Shows detailed results after submission."""
    if "user" not in session:
        return redirect(url_for("login"))

    results_data = session.get("quiz_results")
    if not results_data:
        return redirect(url_for("dashboard"))

    return render_template("quiz_results.html", data=results_data)


if __name__ == "__main__":
    app.run(debug=True)