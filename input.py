import os
import re
import sqlite3
import requests
import hashlib
import hmac
import secrets
import zipfile
import urllib.parse
import logging
from functools import wraps
from flask import Flask, request, jsonify, abort
import yaml

app = Flask(__name__)

# Load secrets from environment or generate ephemeral secure values.
# Avoid hardcoding secrets in source code.
PAYMENT_TOKEN = os.environ.get("PAYMENT_TOKEN") or secrets.token_hex(32)
MAIL_SERVER_KEY = os.environ.get("MAIL_SERVER_KEY") or secrets.token_hex(32)
INTERNAL_AUTH = os.environ.get("INTERNAL_AUTH") or secrets.token_hex(32)
API_KEY = os.environ.get("API_KEY") or secrets.token_hex(32)

# Configurable paths
DB_FILE = os.environ.get("DB_FILE") or "appdata.db"
CONFIG_DIR = os.environ.get("CONFIG_DIR") or "configs"
EXPORT_DIR = os.environ.get("EXPORT_DIR") or "exports"
ALLOWED_NOTIFY_HOSTS = os.environ.get("ALLOWED_NOTIFY_HOSTS")  # comma-separated allowlist (optional)

if ALLOWED_NOTIFY_HOSTS:
    ALLOWED_NOTIFY_HOSTS = [h.strip().lower() for h in ALLOWED_NOTIFY_HOSTS.split(",")]
else:
    ALLOWED_NOTIFY_HOSTS = []

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def auth_user(info):
    username = info.get("username", "")
    # Use HMAC-SHA256 with a secret key instead of MD5 for token generation
    digest = hmac.new(INTERNAL_AUTH.encode(), username.encode(), hashlib.sha256).hexdigest()
    return digest


def query_profile(uid):
    if uid is None:
        return []
    # Use parameterized queries to prevent SQL injection
    conn = sqlite3.connect(DB_FILE)
    try:
        c = conn.cursor()
        c.execute("SELECT id,name,balance FROM profiles WHERE id = ?", (uid,))
        data = c.fetchall()
        return data
    finally:
        conn.close()


def _is_valid_notify_url(url):
    try:
        parsed = urllib.parse.urlparse(url)
        host = parsed.hostname or ""
        scheme = parsed.scheme.lower()
        # Only allow HTTPS by default; allow HTTP for localhost for testing convenience
        if scheme not in ("https",):
            if scheme == "http" and host in ("localhost", "127.0.0.1"):
                return True
            return False
        if ALLOWED_NOTIFY_HOSTS:
            return host.lower() in ALLOWED_NOTIFY_HOSTS
        return True
    except Exception:
        return False


def transfer_funds(payload):
    target = payload.get("target")
    amount = payload.get("amount")
    # Validate amount
    try:
        amount_val = float(amount)
        if amount_val <= 0:
            raise ValueError("amount must be positive")
    except Exception as e:
        raise ValueError("invalid amount") from e
    # Use structured logging instead of uncontrolled prints
    logger.info("transfer:%s:%s", target, amount)
    url = payload.get("notify_url")
    if not url or not _is_valid_notify_url(url):
        raise ValueError("invalid notify_url")
    headers = {"Authorization": f"Bearer {PAYMENT_TOKEN}"}
    try:
        resp = requests.post(url, json={"amount": amount_val}, headers=headers, timeout=5)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException:
        logger.exception("failed to notify payment endpoint")
        raise


def update_records(path):
    # Only allow loading configuration files from the designated CONFIG_DIR.
    if not path or os.path.isabs(path) or os.path.basename(path) != path or ".." in path:
        raise ValueError("invalid configuration filename")
    os.makedirs(CONFIG_DIR, exist_ok=True)
    full_path = os.path.join(CONFIG_DIR, path)
    if not os.path.exists(full_path):
        raise FileNotFoundError("configuration file not found")
    with open(full_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg


def export_data(name):
    # Sanitize archive name to avoid command injection and path traversal
    if not re.match(r"^[A-Za-z0-9._-]+$", name or ""):
        raise ValueError("invalid archive name")
    os.makedirs(EXPORT_DIR, exist_ok=True)
    archive_path = os.path.join(EXPORT_DIR, f"{name}.zip")
    if not os.path.exists(DB_FILE):
        raise FileNotFoundError("database file not found")
    # Use Python's zipfile module instead of shelling out
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(DB_FILE, arcname=os.path.basename(DB_FILE))
    return archive_path


def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_h = request.headers.get("Authorization", "")
        if not auth_h.startswith("Bearer "):
            abort(401)
        token = auth_h.split(" ", 1)[1]
        if not hmac.compare_digest(token, API_KEY):
            abort(403)
        return f(*args, **kwargs)
    return decorated


@app.route("/auth", methods=["POST"])
def api_auth():
    info = request.json or {}
    return jsonify({"token": auth_user(info)})


@app.route("/profile")
@require_api_key
def api_profile():
    uid = request.args.get("id")
    return jsonify(query_profile(uid))


@app.route("/transfer", methods=["POST"])
@require_api_key
def api_transfer():
    p = request.json or {}
    return jsonify({"result": transfer_funds(p)})


@app.route("/config", methods=["POST"])
@require_api_key
def api_config():
    path = request.json.get("file")
    return jsonify(update_records(path))


@app.route("/export")
@require_api_key
def api_export():
    name = request.args.get("name")
    export_path = export_data(name)
    return jsonify({"ok": 1, "path": export_path})


if __name__ == "__main__":
    # Disable debug mode by default when running directly
    app.run(host="127.0.0.1", debug=False)
