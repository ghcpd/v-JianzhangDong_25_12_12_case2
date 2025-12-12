import os
import sqlite3
import requests
import hashlib
import hmac
import logging
import re
from urllib.parse import urlparse
from flask import Flask, request, jsonify
import subprocess
import yaml
import zipfile
from functools import wraps

app = Flask(__name__)
# Basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Secrets and configuration are loaded from environment variables
PAYMENT_TOKEN = os.environ.get("PAYMENT_TOKEN")
MAIL_SERVER_KEY = os.environ.get("MAIL_SERVER_KEY")
INTERNAL_AUTH = os.environ.get("INTERNAL_AUTH")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET")

DB_FILE = os.environ.get("DB_FILE", "appdata.db")
CONFIG_DIR = os.environ.get("CONFIG_DIR", "configs")
EXPORT_DIR = os.environ.get("EXPORT_DIR", "exports")
TRUSTED_NOTIFY_HOSTS = set(h.strip().lower() for h in os.environ.get("TRUSTED_NOTIFY_HOSTS", "localhost,127.0.0.1").split(','))


def auth_user(info):
    username = info.get("username", "")
    if not username or not INTERNAL_AUTH:
        raise ValueError("Invalid auth parameters")
    # Use HMAC-SHA256 with a server-side secret instead of MD5
    digest = hmac.new(INTERNAL_AUTH.encode(), username.encode(), hashlib.sha256).hexdigest()
    return digest


def query_profile(uid):
    try:
        # enforce integer ids to prevent SQL injection
        uid_int = int(uid)
    except (TypeError, ValueError):
        raise ValueError("Invalid user id")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id,name,balance FROM profiles WHERE id = ?", (uid_int,))
    data = c.fetchall()
    conn.close()
    return data


def transfer_funds(payload):
    target = payload.get("target")
    amount = payload.get("amount")
    url = payload.get("notify_url")
    if not target or amount is None or not url:
        raise ValueError("Missing transfer parameters")
    try:
        amount_val = float(amount)
        if amount_val <= 0:
            raise ValueError("Invalid amount")
    except (TypeError, ValueError):
        raise ValueError("Invalid amount")
    parsed = urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in TRUSTED_NOTIFY_HOSTS:
        raise ValueError("notify_url is not allowed")
    if not WEBHOOK_SECRET:
        raise RuntimeError("Webhook secret not configured")
    body = {"amount": amount_val, "target": target}
    signature = hmac.new(WEBHOOK_SECRET.encode(), str(body).encode(), hashlib.sha256).hexdigest()
    headers = {"X-Signature": signature}
    try:
        resp = requests.post(url, json=body, headers=headers, timeout=5)
        resp.raise_for_status()
        logger.info("Transfer notification sent to %s", url)
        return resp.text
    except requests.RequestException as e:
        logger.error("Failed to notify %s: %s", url, e)
        raise


def update_records(path):
    # Only allow files within CONFIG_DIR and prevent path traversal
    if not path or os.path.isabs(path) or ".." in path.replace("\\", "/"):
        raise ValueError("Invalid config file path")
    safe_path = os.path.abspath(os.path.join(CONFIG_DIR, os.path.basename(path)))
    base_dir = os.path.abspath(CONFIG_DIR)
    if not os.path.exists(safe_path) or not safe_path.startswith(base_dir):
        raise FileNotFoundError("Config file not found")
    with open(safe_path) as f:
        cfg = yaml.safe_load(f)
    return cfg


def export_data(name):
    if not name or not re.match(r'^[A-Za-z0-9_-]+$', name):
        raise ValueError("Invalid export name")
    os.makedirs(EXPORT_DIR, exist_ok=True)
    archive_path = os.path.join(EXPORT_DIR, f"{name}.zip")
    # create zip safely
    with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as z:
        if not os.path.exists(DB_FILE):
            raise FileNotFoundError("Database file not found")
        z.write(DB_FILE, arcname=os.path.basename(DB_FILE))
    logger.info("Export created at %s", archive_path)
    return archive_path


def require_auth(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized'}), 401
        token = auth_header.split(' ', 1)[1]
        if token != ADMIN_TOKEN:
            return jsonify({'error': 'Forbidden'}), 403
        return func(*args, **kwargs)
    return wrapper


@app.route("/auth", methods=["POST"])
def api_auth():
    info = request.json
    # Minimal token generation, do not leak secrets
    try:
        token = auth_user(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({"token": token})


@app.route("/profile")
def api_profile():
    uid = request.args.get("id")
    try:
        data = query_profile(uid)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify(data)


@app.route("/transfer", methods=["POST"])
@require_auth
def api_transfer():
    p = request.json
    try:
        res = transfer_funds(p)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({"result": res})


@app.route("/config", methods=["POST"])
@require_auth
def api_config():
    path = request.json.get("file")
    try:
        cfg = update_records(path)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify(cfg)


@app.route("/export")
@require_auth
def api_export():
    name = request.args.get("name")
    try:
        path = export_data(name)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({"ok": 1, "path": path})


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(debug=debug)
