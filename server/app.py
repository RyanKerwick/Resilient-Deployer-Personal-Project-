from flask import Flask, jsonify
import os

from .db import init_db, SessionLocal
from .routes.rollout import create_rollout_blueprint

def create_app():
    app = Flask(__name__)
    
    # Config
    app.config["AGENT_BASE_URL"] = os.getenv("AGENT_BASE_URL", "http://localhost:5001")
    app.config['JSON_AS_ASCII'] = False
    # Add shared secrets later
    
    # DB init (no-op until models exist)
    init_db()

    deps = {
        "SessionLocal": SessionLocal,
        "AGENT_BASE_URL": app.config["AGENT_BASE_URL"],
    }
    
    app.register_blueprint(create_rollout_blueprint(deps), url_prefix="")

    @app.get('/health')
    def health():
        return jsonify({"ok": True, "agent": app.config["AGENT_BASE_URL"]})

    return app

# WSGI entrypoint for 'flask run'
if __name__ == "__main__":
    app = create_app()
    app.run(host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", 5000)), debug=True)