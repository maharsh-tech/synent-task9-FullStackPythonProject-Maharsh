from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.db import get_db

tasks = Blueprint("tasks", __name__, url_prefix="/tasks")


@tasks.route("/")
@login_required
def index():
    db = get_db()
    status_filter = request.args.get("status")

    if status_filter in ("pending", "done"):
        rows = db.execute(
            "SELECT * FROM task WHERE user_id = ? AND status = ? ORDER BY created_at DESC",
            (current_user.id, status_filter),
        ).fetchall()
    else:
        status_filter = None
        rows = db.execute(
            "SELECT * FROM task WHERE user_id = ? ORDER BY created_at DESC",
            (current_user.id,),
        ).fetchall()

    return render_template("tasks/index.html", tasks=rows, current_filter=status_filter)


@tasks.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if not title:
            flash("title cannot be empty", "error")
            return render_template("tasks/new.html")

        db = get_db()
        db.execute(
            "INSERT INTO task (user_id, title, description) VALUES (?, ?, ?)",
            (current_user.id, title, description),
        )
        db.commit()
        flash("Task added.", "success")
        return redirect(url_for("tasks.index"))

    return render_template("tasks/new.html")


@tasks.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()

    # only owner can touch their tasks
    if task is None or task["user_id"] != current_user.id:
        abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "pending")

        if not title:
            flash("title cannot be empty", "error")
            return render_template("tasks/edit.html", task=task)

        db.execute(
            "UPDATE task SET title = ?, description = ?, status = ? WHERE id = ?",
            (title, description, status, task_id),
        )
        db.commit()
        return redirect(url_for("tasks.index"))

    return render_template("tasks/edit.html", task=task)


@tasks.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()

    if task is None or task["user_id"] != current_user.id:
        abort(404)

    db.execute("DELETE FROM task WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("tasks.index"))


@tasks.route("/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()

    if task is None or task["user_id"] != current_user.id:
        abort(404)

    # flip status
    new_status = "done" if task["status"] == "pending" else "pending"
    db.execute("UPDATE task SET status = ? WHERE id = ?", (new_status, task_id))
    db.commit()
    return redirect(url_for("tasks.index"))
