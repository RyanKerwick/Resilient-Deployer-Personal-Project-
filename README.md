# Resilient Deployer (Flask edition)

This project contains:
- Flask control plane (server/)
- Python agent (agent/)
- CLI tools (tools/)
- CLI observability (tools/status.py)

Requirements: Python 3.11+, Windows PowerShell, Git (optional).


## How to Work on This Project (Every Time)

# 1. Navigate to project
cd path\to\resilient-deployer

# 2. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Start the Flask Server
.\scripts\dev.ps1

# 4. Open a new PowerShell window for agents/tools
cd path\to\resilient-deployer
.\.venv\Scripts\Activate.ps1

# 5. Run agents (each in its own window)
python agent\agent.py --node-id n1 --name canary-1 --channel canary
python agent\agent.py --node-id n2 --name stable-1 --channel stable

# 6. Use CLI tools
### Package a new release:
python tools\pack_release.py demo\hello-service --version 1.0.1
### Seed channels (first time only):
python tools\seed.py
### Check fleet health
python tools\status.py

# 7. Stop when done
# Press Ctrl + C in server/agent windows
# Deactivate the virtualenv (optional)
deactivate 


## Project Directory Structure

resilient-deployer/
├── server/ # Control plane (Flask API)
│ ├── init.py # Marks package
│ ├── app.py # Flask app, /health endpoint, registers blueprints
│ ├── db.py # SQLAlchemy engine, Base, init_db()
│ ├── models.py # ORM models: Release, Channel, Node, Event, DeployReport
│ ├── deps.py # Auth helpers (require_admin, require_agent)
│ └── routes/ # API route handlers
│ ├── init.py
│ ├── releases.py # POST /releases, GET /releases
│ ├── channels.py # GET /channels, POST /channels/<name>/promote
│ ├── nodes.py # GET /nodes, POST /nodes/heartbeat,
│ │ # GET /nodes/assignment/<node_id>, POST /nodes/deploy_report
│ └── rollout.py # GET /rollouts/health, POST /rollouts/canary-to-stable
│
├── agent/ # Node agent (polls server & applies updates)
│ ├── agent.py # Main loop: heartbeat, poll assignment, apply updates
│ ├── apply.py # Local update logic: verify SHA-256, write current_version.txt
│ ├── net.py # Networking helpers (requests to server)
│ └── config.yaml # Agent config (server URL, channel, poll intervals)
│
├── tools/ # CLI tools for packaging, status, and seeding
│ ├── pack_release.py # Zip up a directory, compute SHA-256, register with server
│ ├── status.py # CLI observability (calls /nodes, /rollouts/health)
│ └── seed.py # Seed DB with default channels (canary, stable)
│
├── demo/ # Demo application for simulated deployments
│ └── hello-service/
│ ├── VERSION # Plain text version (e.g. "1.0.0")
│ └── run.bat # Prints VERSION (simulated service)
│
├── artifacts/ # Built artifacts (zips + manifests) land here
│
├── scripts/
│ └── dev.ps1 # Starts Flask server in development mode
│
├── .env.example # Example environment variables (tokens, DB URL)
├── .gitignore # Git ignores venv, DB, artifacts, etc.
└── README.md # Project overview and instructions