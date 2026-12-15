from flask import Flask, request, jsonify, render_template
from db import add_task, get_tasks, get_overdue_tasks, mark_task_done, delete_task, carry_forward_pending, auto_add_tomorrow, get_connection
from apscheduler.schedulers.background import BackgroundScheduler
import datetime

app = Flask(__name__)

# ── Midnight Scheduler ────────────────────────────────────────

def midnight_carry_forward():
    """Runs automatically at 11:59 PM every day."""
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE task_date = %s", (tomorrow.isoformat(),))
    count = cursor.fetchone()[0]
    conn.close()
    if count == 0:
        carry_forward_pending(today, tomorrow)
        default_tasks = ["Morning Exercise", "Daily Coding", "Read Notes"]
        auto_add_tomorrow(today, tomorrow, default_tasks)
        print(f"✅ Auto carry-forward done at {datetime.datetime.now()}")

scheduler = BackgroundScheduler()
scheduler.add_job(midnight_carry_forward, "cron", hour=23, minute=59)

# ── Pages ─────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

# ── API Routes ────────────────────────────────────────────────

@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    date = request.args.get("date", datetime.date.today().isoformat())
    tasks = get_tasks(date)
    return jsonify(tasks)


@app.route("/api/tasks/overdue", methods=["GET"])
def api_get_overdue():
    tasks = get_overdue_tasks()
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    data = request.json
    task_name = data.get("task_name")
    due_date_str = data.get("due_date")
    task_date_str = data.get("task_date", datetime.date.today().isoformat())

    if not task_name:
        return jsonify({"error": "Task name is required"}), 400

    due_date = None
    if due_date_str:
        try:
            due_date = datetime.datetime.strptime(due_date_str, "%Y-%m-%dT%H:%M")
        except ValueError:
            return jsonify({"error": "Invalid due date format"}), 400

    task_date = datetime.datetime.strptime(task_date_str, "%Y-%m-%d").date()
    add_task(task_name, due_date, task_date)
    return jsonify({"message": "Task added successfully"}), 201


@app.route("/api/tasks/<int:task_id>/done", methods=["PATCH"])
def api_mark_done(task_id):
    mark_task_done(task_id)
    return jsonify({"message": "Task marked as done"})


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    delete_task(task_id)
    return jsonify({"message": "Task deleted"})


@app.route("/api/carry-forward", methods=["POST"])
def api_carry_forward():
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE task_date = %s", (tomorrow.isoformat(),))
    count = cursor.fetchone()[0]
    conn.close()
    if count == 0:
        carry_forward_pending(today, tomorrow)
        default_tasks = ["Morning Exercise", "Daily Coding", "Read Notes"]
        auto_add_tomorrow(today, tomorrow, default_tasks)
        return jsonify({"message": "Tasks carried forward successfully!"})
    else:
        return jsonify({"message": f"Tomorrow already has {count} task(s)"})


if __name__ == "__main__":
    scheduler.start()
    app.run(debug=True, use_reloader=False)