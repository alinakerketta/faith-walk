# AlinaProject

# FaithWalk Backend

A small Flask + SQLite server for the FaithWalk website. It handles sign up, login, logout, and serves the Events and Teachings content.

## 1. Run the server (Windows)

Install Python 3.10 or newer from python.org. Tick **"Add Python to PATH"** during install.

Open a terminal in this folder and run:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Leave that window open. Then open http://127.0.0.1:5000/api/health in your browser. You should see `{"status": "ok"}`.

The database file `faithwalk.db` is created automatically the first time the server starts.

## 2. Connect the website

1. Copy `frontend/js/api.js` into your site folder, for example `faith-community-web/js/api.js`.
2. At the bottom of each HTML page, just before `</body>`, add:
   ```html
   <script src="js/api.js"></script>
   ```
3. On the login page, give these elements these ids:
   - Username input: `id="username"`
   - Password input: `id="password"`
   - Login button: `id="loginBtn"`
   - Sign Up button: `id="signupBtn"`
4. Where Events and Teachings should appear, add empty containers:
   ```html
   <div id="events-list"></div>
   <div id="teachings-list"></div>
   ```
5. Open the site with VS Code's **Live Server** (http://127.0.0.1:5500). Don't double-click the HTML file, because the browser will block the requests.

## 3. API endpoints

| Method | Path | Login needed | Purpose |
|---|---|---|---|
| GET | `/api/health` | No | Check the server is running |
| POST | `/api/auth/signup` | No | Body: `{"username", "password"}`. Creates an account and returns a token |
| POST | `/api/auth/login` | No | Body: `{"username", "password"}`. Returns a token |
| POST | `/api/auth/logout` | Yes | Ends the current session |
| GET | `/api/auth/me` | Yes | Returns the logged-in user |
| GET | `/api/events` | No | Upcoming events, soonest first |
| GET | `/api/teachings` | No | All teachings, newest first |
| GET | `/api/teachings/<id>` | No | One teaching, with its full body |

Logged-in requests send the token in a header: `Authorization: Bearer <token>`. The `api.js` helper does this for you.

Usernames are 3 to 30 letters, numbers or underscores. Passwords are at least 8 characters. Logins last 7 days.

## 4. Editing events and teachings

The starter content is in `database.py` (`STARTER_EVENTS` and `STARTER_TEACHINGS`). These are only added when a table is empty, so editing them later won't change an existing database.

To add or edit real content, install **DB Browser for SQLite** (free), open `faithwalk.db`, and edit the `events` or `teachings` tables directly. Event times use the format `YYYY-MM-DD HH:MM`. Events in the past are hidden automatically.

To start fresh, stop the server, delete `faithwalk.db`, and run `python app.py` again.

## 5. Before going live

- Change `debug=True` in `app.py` to `False`, and use a production server such as `waitress` on Windows.
- Add the real domain to `ALLOWED_ORIGINS` in `app.py`.
- Serve the site and API over HTTPS.
- Add rate limiting to the login endpoint to slow down password guessing.
