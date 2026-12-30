
from flask import Flask, render_template, request, redirect
import sqlite3
import os
from pathlib import Path

app = Flask(__name__)


# Check whether the application is running on Cloudflare
def get_d1():
    env = request.environ.get("workers.env")

    if env is not None:
        return env.student_task_manager_db

    return None


# Execute a query on Cloudflare D1

def d1_query(sql, params=()):
    from pyodide.ffi import run_sync

    db = get_d1()
    statement = db.prepare(sql)

    if params:
        statement = statement.bind(*params)

    if sql.strip().upper().startswith("SELECT"):
        result = run_sync(statement.all())
        return result.results

    return run_sync(statement.run())



# Connect to local SQLite
def get_db():
    db_path = os.getenv("DB_PATH", "tasks.db")
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    return conn


# Initialize the local database

def initialize_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
    }

    if "description" not in columns:
        conn.execute(
            "ALTER TABLE tasks ADD COLUMN description TEXT DEFAULT ''"
        )

    if "status" not in columns:
        conn.execute(
            "ALTER TABLE tasks ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'"
        )

        if "completed" in columns:
            conn.execute("""
                UPDATE tasks
                SET status = CASE
                    WHEN completed = 1 THEN 'completed'
                    ELSE 'pending'
                END
            """)

    if "created_at" not in columns:
        conn.execute("ALTER TABLE tasks ADD COLUMN created_at DATETIME")
        conn.execute(
            "UPDATE tasks SET created_at = CURRENT_TIMESTAMP "
            "WHERE created_at IS NULL"
        )

    conn.commit()
    conn.close()


# Homepage
@app.route("/")
def home():
    if get_d1() is not None:
        tasks = d1_query(
            "SELECT * FROM tasks ORDER BY id DESC"
        )
    else:
        conn = get_db()
        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()
        conn.close()

    return render_template("index.html", tasks=tasks)


# Add task
@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title:
        if get_d1() is not None:
            d1_query(
                "INSERT INTO tasks (title, description, status) "
                "VALUES (?, '', 'pending')",
                (title,)
            )
        else:
            conn = get_db()
            conn.execute(
                "INSERT INTO tasks (title) VALUES (?)",
                (title,)
            )
            conn.commit()
            conn.close()

    return redirect("/")


# Complete task
@app.route("/complete/<int:task_id>")
def complete_task(task_id):
    if get_d1() is not None:
        d1_query(
            "UPDATE tasks SET status = 'completed' WHERE id = ?",
            (task_id,)
        )
    else:
        conn = get_db()
        conn.execute(
            "UPDATE tasks SET status = 'completed' WHERE id = ?",
            (task_id,)
        )
        conn.commit()
        conn.close()

    return redirect("/")


# Delete task
@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    if get_d1() is not None:
        d1_query(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
    else:
        conn = get_db()
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
        conn.commit()
        conn.close()

    return redirect("/")


# Health check
@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    initialize_db()
    app.run(host="0.0.0.0", port=5001)
