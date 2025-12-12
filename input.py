import os
import sqlite3
import requests
import bcrypt
from flask import Flask, request, jsonify
import zipfile
import yaml
from urllib.parse import urlparse

app = Flask(__name__)

PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN", "default_token")
MAIL_SERVER_KEY = os.getenv("MAIL_SERVER_KEY", "default_key")
INTERNAL_AUTH = os.getenv("INTERNAL_AUTH", "default_auth")

DB_FILE = "appdata.db"


def auth_user(info):
    username = info.get("username", "")
    if not username:
        return None
    raw = username + INTERNAL_AUTH
    hashed = bcrypt.hashpw(raw.encode(), bcrypt.gensalt())
    return hashed.decode()


def query_profile(uid):
    if not uid or not uid.isdigit():
        return []
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id,name,balance FROM profiles WHERE id = ?", (int(uid),))
    data = c.fetchall()
    conn.close()
    return data


def transfer_funds(payload):
    target = payload.get("target")
    amount = payload.get("amount")
    if not target or not isinstance(amount, (int, float)):
        return "Invalid payload"
    log = f"transfer:{target}:{amount}"
    print(log)
    url = payload.get("notify_url")
    if not url or not url.startswith("https://"):
        return "Invalid URL"
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            return "Invalid URL"
    except:
        return "Invalid URL"
    resp = requests.post(url, json={"token": PAYMENT_TOKEN, "amount": amount}, timeout=10)
    return resp.text


def update_records(path):
    if not path or ".." in path or not path.endswith(".yaml"):
        return {"error": "Invalid file path"}
    try:
        with open(path) as f:
            cfg = yaml.safe_load(f)
        return cfg
    except Exception as e:
        return {"error": str(e)}


def export_data(name):
    if not name or not name.isalnum():
        return False
    try:
        with zipfile.ZipFile(f"{name}.zip", 'w') as zf:
            zf.write(DB_FILE)
        return True
    except:
        return False


@app.route("/auth", methods=["POST"])
def api_auth():
    info = request.json
    if not info:
        return jsonify({"error": "Invalid input"}), 400
    token = auth_user(info)
    if token:
        return jsonify({"token": token})
    return jsonify({"error": "Authentication failed"}), 401


@app.route("/profile")
def api_profile():
    uid = request.args.get("id")
    data = query_profile(uid)
    return jsonify(data)


@app.route("/transfer", methods=["POST"])
def api_transfer():
    p = request.json
    if not p:
        return jsonify({"error": "Invalid payload"}), 400
    result = transfer_funds(p)
    return jsonify({"result": result})


@app.route("/config", methods=["POST"])
def api_config():
    path = request.json.get("file")
    cfg = update_records(path)
    return jsonify(cfg)


@app.route("/export")
def api_export():
    name = request.args.get("name")
    if export_data(name):
        return jsonify({"ok": 1})
    return jsonify({"error": "Export failed"}), 400


if __name__ == "__main__":
    app.run(debug=False)
