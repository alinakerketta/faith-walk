"""Accounts and sessions: password hashing, login tokens and the login_required decorator."""
import hashlib
import re
import secrets
import time
from functools import wraps

from flask import g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

SESSION_SECONDS = 7 * 24 * 60 * 60  # a login lasts 7 days
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,30}$")

# Checked when a username doesn't exist, so a failed login takes about as long as
# a real one. This stops attackers from discovering which usernames are registered.
_DUMMY_HASH = generate_password_hash("placeholder-password")


def validate_new_account(username, password):
    """Return an error message, or None if the username and password are acceptable."""
    if not USERNAME_PATTERN.match(username):
        return "Username must be 3 to 30 characters: letters, numbers or underscores."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if len(password) > 128:
        return "Password must be 128 characters or fewer."
    return None


def hash_password(password):
    return generate_password_hash(password)


def check_login(username, password):
    """Return {'id', 'username'} if the credentials are correct, otherwise None."""
    row = get_db().execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    stored_hash = row["password_hash"] if row else _DUMMY_HASH
    password_ok = check_password_hash(stored_hash, password)
    if row is None or not password_ok:
        return None
    return {"id": row["id"], "username": row["username"]}


def _hash_token(token):
    # Only a hash of each token is stored, so a copy of the database can't be used to log in.
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(user_id):
    """Create a login token for a user. The raw token is returned once and never stored."""
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db = get_db()
    db.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
    db.execute(
        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (_hash_token(token), user_id, now + SESSION_SECONDS),
    )
    db.commit()
    return token


def delete_session(token):
    db = get_db()
    db.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))
    db.commit()


def login_required(view):
    """Only let a request through if it carries a valid 'Authorization: Bearer <token>' header."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        token = header[len("Bearer "):].strip() if header.startswith("Bearer ") else ""
        if not token:
            return jsonify(error="Please log in to continue."), 401

        row = get_db().execute(
            """
            SELECT users.id, users.username, sessions.expires_at
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE sessions.token_hash = ?
            """,
            (_hash_token(token),),
        ).fetchone()

        if row is None or row["expires_at"] < int(time.time()):
            return jsonify(error="Your session has expired. Please log in again."), 401

        g.user = {"id": row["id"], "username": row["username"]}
        g.token = token
        return view(*args, **kwargs)

    return wrapper