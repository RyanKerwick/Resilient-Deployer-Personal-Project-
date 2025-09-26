from flask import Flask, jsonify
from .db import init_db

def create_app():
    app = Flask(__name__)
    # DB init (no-op until models exist)
    init_db()

    @app.get('/health')
    def health():
        return jsonify(ok=True)

    # route modules (placeholders for now)
    # from .routes import releases, channels, nodes, rollout
    # app.register_blueprint(releases.bp)
    # app.register_blueprint(channels.bp)
    # app.register_blueprint(nodes.bp)
    # app.register_blueprint(rollout.bp)

    return app

# WSGI entrypoint for 'flask run'
app = create_app()
