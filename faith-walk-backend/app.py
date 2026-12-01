"""FaithWalk backend: ceates the Flask app and starts the server."""
import os

from flask import Flask
from flask_cors import CORS

from database import close_db, init_db
from routes import api

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE=os.environ.get("FAITHWALK_DATABASE", os.path.join(BASE_DIR, "faithwalk.db")),
        # websites allowed to call the API. Port 5500 is VS Code's Live server default.
        ALLOWED_ORIGINS=["http://127.0.0.1:5500", "http://localhost:5500"],
    )
    if test_config:
        app.config.update(test_config)

    CORS(app, resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"]}})
    app.teardown_appcontext(close_db)
    init_db(app)
    app.register_blueprint(api)
    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)

    