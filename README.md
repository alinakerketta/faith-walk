# AlinaProject

# FaithWalk

A faith community website built with a Python Flask REST API and an SQLite database. Visitors can sign up, log in, log out, and browse events and teachings loaded from the database.

## Demo
[Watch the demo video](https://youtu.be/MSqjtZiSx0M)

## Features
- Sign up and log in, with hashed passwords and session tokens
- Logout, and a Start Journey button that routes by login status
- Events and teachings loaded from a REST API and SQLite database
- Presentation slideshow and photo gallery
- About page and a responsive layout for phones and desktops

## Tech stack
- **Backend:** Python, Flask, Flask-CORS, SQLite
- **Frontend:** HTML, CSS, JavaScript (Fetch API)

## Project structure
```
AlinaProject/
├── faith-walk-backend/     Flask server, database, and API routes
└── faith-community-web/    HTML, CSS, and JavaScript pages
```

## Run locally
1. **Start the backend**
   ```
   cd faith-walk-backend
   python -m venv venv
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   .\venv\Scripts\python.exe app.py
   ```
   Keep this running. The server listens on http://127.0.0.1:5000.

2. **Open the website**
   Open `faith-community-web` in VS Code and click **Go Live**. The site must run on http://127.0.0.1:5500, because the backend only accepts requests from that address.

## Notes
The database is created the first time the server starts, with starter events and teachings. The project runs on a local machine and isn't hosted online.