"""Flask application entry point.

Run with:
    python -m app.main
(from the backend/ directory, with the venv activated)
"""

from flask import Flask
from flask_cors import CORS

from app.api.chat import chat_bp
from app.core import config


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})
    app.register_blueprint(chat_bp, url_prefix="/api")
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=config.FLASK_HOST, port=config.FLASK_PORT, debug=config.FLASK_DEBUG, use_reloader=False)
