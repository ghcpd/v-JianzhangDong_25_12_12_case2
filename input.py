import os
import sqlite3
import requests
import hashlib
import hmac
import logging
import re
from flask import Flask, request, jsonify, abort
import zipfile
from urllib.parse import urlparse
import yaml

app = Flask(__name__)

# Load secrets / settings from environment variables
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN")
MAIL_SERVER_KEY = os.getenv("MAIL_SERVER_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
DB_FILE = os.getenv("DB_FILE", "appdata.db")
ALLOWED_NOTIFY_HOSTS = os.getenv("ALLOWED_NOTIFY_HOSTS", "localhost").split(",")
CONFIG_DIR = os.getenv("CONFIG_DIR", "configs")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")
DEBUG = os.getenv("DEBUG", "false").lower() in ("true", "1")

logger = logging.getLogger("secure_app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)


def auth_user(info):
    username = info.get("username", "")
    if not username or not SECRET_KEY:
        raise ValueError("invalid username or secret not configured")
    # Use HMAC-SHA256 with a server-side secret
    hashed = hmac.new(SECRET_KEY.encode(), username.encode(), hashlib.sha256).hexdigest()
    return hashed


def query_profile(uid):
    # Validate UID format to be safe (alphanumeric, underscore, dash)
    if not uid or not re.match(r"^[A-Za-z0-9_-]+$", uid):
        return []
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        c = conn.cursor()
        c.execute("SELECT id, name, balance FROM profiles WHERE id = ?", (uid,))
        rows = c.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def transfer_funds(payload):
    if not PAYMENT_TOKEN:
        raise EnvironmentError("PAYMENT_TOKEN not configured")
    target = payload.get("target")
    amount = payload.get("amount")
    # Validate amount
    try:
        amount_num = float(amount)
    except Exception:
        raise ValueError("invalid amount")
    # Log safely
    logger.info("initiate transfer for target %s amount %s", target, "****")
    url = payload.get("notify_url")
    if not url:
        raise ValueError("notify_url is required")
    parsed = urlparse(url)
    if parsed.scheme not in ("https", "http") or parsed.hostname not in ALLOWED_NOTIFY_HOSTS:
        raise ValueError("notify_url host not allowed")
    try:
        resp = requests.post(url, json={"token": PAYMENT_TOKEN, "amount": amount_num}, timeout=5)
        resp.raise_for_status()
    except Exception as e:
        logger.exception("failed to notify payment endpoint")
        raise
    return resp.text


def update_records(path):
    # Only allow files inside the config dir and disallow path traversal
    if not path or os.path.basename(path) != path:
        raise ValueError("invalid config path")
    full_path = os.path.join(CONFIG_DIR, path)
    if not os.path.isfile(full_path):
        raise FileNotFoundError("config file not found")
    with open(full_path) as f:
        cfg = yaml.safe_load(f)
    return cfg


def export_data(name):
    # Validate name to prevent command injection or path traversal
    if not name or not re.match(r"^[A-Za-z0-9_-]+$", name):
        raise ValueError("invalid export name")
    zip_name = f"{name}.zip"
    try:
        with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(DB_FILE, arcname=os.path.basename(DB_FILE))
    except Exception as e:
        logger.exception("failed to export data")
        raise
    return True


@app.route("/auth", methods=["POST"])
def api_auth():
    info = request.json
    try:
        token = auth_user(info)
    except Exception as e:
        abort(400, str(e))
    return jsonify({"token": token})


@app.route("/profile")
def api_profile():
    uid = request.args.get("id")
    return jsonify(query_profile(uid))


def require_admin(fn):
    def wrapper(*args, **kwargs):
        token = request.headers.get("X-Admin-Token")
        if not ADMIN_TOKEN or token != ADMIN_TOKEN:
            abort(403)
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


@app.route("/transfer", methods=["POST"])
@require_admin
def api_transfer():
    p = request.json
    try:
        result = transfer_funds(p)
    except Exception as e:
        abort(400, str(e))
    return jsonify({"result": result})


@app.route("/config", methods=["POST"])
@require_admin
def api_config():
    path = request.json.get("file")
    try:
        cfg = update_records(path)
    except Exception as e:
        abort(400, str(e))
    return jsonify(cfg)


@app.route("/export")
@require_admin
def api_export():
    name = request.args.get("name")
    try:
        export_data(name)
    except Exception as e:
        abort(400, str(e))
    return jsonify({"ok": 1})


if __name__ == "__main__":
    # Only enable debug if explicitly set in the environment
    app.run(debug=DEBUG)
