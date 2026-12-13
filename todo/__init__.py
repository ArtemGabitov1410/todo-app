import os
import sqlite3

from flask import (
    Flask, render_template, request,
    redirect, url_for, Response
)
from prometheus_client import (
    Counter, generate_latest, CONTENT_TYPE_LATEST
)

app = Flask(__name__)

DB_PATH = os.getenv("DB_PATH", "tasks.db")

VISITS = Counter(
    "todo_page_visits",
    "Number of main page visits"
)


def get_db():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER DEFAULT 0
            )
        """)


init_db()


@app.route("/")
def index():
    VISITS.inc()

    with get_db() as db:
        tasks = db.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    return render_template("index.html", tasks=tasks)


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()

    if title:
        with get_db() as db:
            db.execute(
                "INSERT INTO tasks (title) VALUES (?)",
                (title,)
            )

    return redirect(url_for("index"))


@app.post("/edit/<int:task_id>")
def edit(task_id):
    title = request.form.get("title", "").strip()

    if title:
        with get_db() as db:
            db.execute(
                "UPDATE tasks SET title = ? WHERE id = ?",
                (title, task_id)
            )

    return redirect(url_for("index"))


@app.post("/toggle/<int:task_id>")
def toggle(task_id):
    with get_db() as db:
        db.execute(
            "UPDATE tasks SET done = 1 - done WHERE id = ?",
            (task_id,)
        )

    return redirect(url_for("index"))


@app.post("/delete/<int:task_id>")
def delete(task_id):
    with get_db() as db:
        db.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

    return redirect(url_for("index"))


@app.route("/health")
def health():
    try:
        with get_db() as db:
            db.execute("SELECT COUNT(*) FROM tasks").fetchone()

        return {"status": "healthy"}, 200

    except sqlite3.Error:
        return {"status": "unhealthy"}, 503


@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        content_type=CONTENT_TYPE_LATEST
    )