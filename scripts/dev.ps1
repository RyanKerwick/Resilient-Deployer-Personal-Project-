# Runs the Flask dev server on port 8000
$env:FLASK_APP = "server.app"
$env:FLASK_ENV = "development"
flask run --port 8000
