"""HTTP endpoints for the FaithWalk website. Every route lives under /api."""
import sqlite3

from flask import Blueprint, g, jsonify, request

from auth import (
    check_login,
    create_session,
    delete_session,
    hash_password,
    login_required,
    validate_new_account,
)
from database import get_db

api = Blueprint("api", __name__, url_prefix="/api")


def _credentials():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    return username, password


@api.get("/health")
def health():
    return jsonify(status="ok")


# ----- Accounts -----

@api.post("/auth/signup")
def signup():
    username, password = _credentials()
    error = validate_new_account(username, password)
    if error:
        return jsonify(error=error), 400

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="That username is already taken."), 409

    user = {"id": cursor.lastrowid, "username": username}
    return jsonify(user=user, token=create_session(user["id"])), 201


@api.post("/auth/login")
def login():
    username, password = _credentials()
    if not username or not password:
        return jsonify(error="Please enter your username and password."), 400

    user = check_login(username, password)
    if user is None:
        return jsonify(error="Invalid username or password."), 401
    return jsonify(user=user, token=create_session(user["id"]))


@api.post("/auth/logout")
@login_required
def logout():
    delete_session(g.token)
    return jsonify(message="You have been logged out.")


@api.get("/auth/me")
@login_required
def me():
    return jsonify(user=g.user)


# ----- Site content -----

@api.get("/events")
def list_events():
    rows = get_db().execute(
        """
        SELECT id, title, description, location, starts_at
        FROM events
        WHERE starts_at >= datetime('now', 'localtime')
        ORDER BY starts_at
        """
    ).fetchall()
    return jsonify(events=[dict(row) for row in rows])


@api.get("/teachings")
def list_teachings():
    rows = get_db().execute(
        """
        SELECT id, title, scripture, published_at
        FROM teachings
        ORDER BY published_at DESC, id DESC
        """
    ).fetchall()
    return jsonify(teachings=[dict(row) for row in rows])


@api.get("/teachings/<int:teaching_id>")
def get_teaching(teaching_id):
    row = get_db().execute(
        "SELECT id, title, scripture, body, published_at FROM teachings WHERE id = ?",
        (teaching_id,),
    ).fetchone()
    if row is None:
        return jsonify(error="Teaching not found."), 404
    return jsonify(teaching=dict(row))