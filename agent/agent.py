# will implement soon
from flask import Flask, jsonify, request
from apply import run

app = Flask(__name__)

@app.route('/apply', methods=['POST'])
def apply_policy():
    data = request.get_json(force=True)
    result = run(data.get("artifact_path"))
    return jsonify(result)

app.run(port=5001)
