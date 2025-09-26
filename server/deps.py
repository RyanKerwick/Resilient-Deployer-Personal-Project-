import os
from flask import request, abort

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "change-me-admin")
AGENT_TOKEN = os.getenv("AGENT_TOKEN", "change-me-agents")

def require_admin():
    token = request.headers.get("X-Admin-Token")
    if token != ADMIN_TOKEN:
        abort(401)

def require_agent():
    token = request.headers.get("X-Agent-Token")
    if token != AGENT_TOKEN:
        abort(401)
