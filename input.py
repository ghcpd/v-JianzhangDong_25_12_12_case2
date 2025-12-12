import os
import sqlite3
import requests
import hashlib
import hmac
from flask import Flask, request, jsonify
import subprocess
import yaml
import re
import logging
from pathlib import Path
import shlex

app = Flask(__name__)

# Load secrets from environment variables
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN")
MAIL_SERVER_KEY = os.getenv("MAIL_SERVER_KEY")
INTERNAL_AUTH = os.getenv("INTERNAL_AUTH")

# Validate required environment variables
if not all([PAYMENT_TOKEN, MAIL_SERVER_KEY, INTERNAL_AUTH]):
    raise ValueError("Missing required environment variables: PAYMENT_TOKEN, MAIL_SERVER_KEY, INTERNAL_AUTH")

DB_FILE = "appdata.db"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def auth_user(info):
    raw = info.get("username", "") + INTERNAL_AUTH
    # Use SHA-256 with HMAC instead of MD5
    hashed = hmac.new(INTERNAL_AUTH.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return hashed


def query_profile(uid):
    # Validate uid format - alphanumeric only
    if not re.match(r"^[a-zA-Z0-9_-]+$", uid):
        logger.warning(f"Invalid uid format attempted: {uid}")
        return []
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Use parameterized queries to prevent SQL injection
    q = "SELECT id,name,balance FROM profiles WHERE id = ?"
    c.execute(q, (uid,))
    data = c.fetchall()
    conn.close()
    return data


def transfer_funds(payload):
    # Validate payload
    target = payload.get("target", "").strip()
    amount = payload.get("amount")
    notify_url = payload.get("notify_url", "").strip()
    
    # Validate amount
    if not isinstance(amount, (int, float)) or amount <= 0:
        logger.warning("Invalid amount provided for transfer")
        return {"error": "Invalid amount"}
    
    # Validate target and URL format
    if not target or len(target) > 50:
        logger.warning("Invalid target provided")
        return {"error": "Invalid target"}
    
    if not notify_url.startswith(("https://", "http://")) or len(notify_url) > 200:
        logger.warning("Invalid notify_url provided")
        return {"error": "Invalid URL"}
    
    log = f"transfer:{target}:{amount}"
    logger.info(log)
    
    try:
        resp = requests.post(notify_url, json={"token": PAYMENT_TOKEN, "amount": amount}, timeout=5)
        return resp.text
    except requests.exceptions.RequestException as e:
        logger.error(f"Transfer request failed: {e}")
        return {"error": "Transfer failed"}


def update_records(path):
    # Prevent path traversal attacks
    allowed_dir = Path("config").resolve()
    requested_path = Path(path).resolve()
    
    if not str(requested_path).startswith(str(allowed_dir)):
        logger.warning(f"Path traversal attempt detected: {path}")
        raise ValueError("Invalid config path")
    
    try:
        with open(requested_path) as f:
            cfg = yaml.safe_load(f)
        return cfg
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        raise


def export_data(name):
    # Validate filename to prevent command injection
    if not re.match(r"^[a-zA-Z0-9_-]+$", name):
        logger.warning(f"Invalid export name: {name}")
        raise ValueError("Invalid export name")
    
    try:
        # Use shell=False and provide arguments as a list for safety
        cmd = ["zip", f"{name}.zip", DB_FILE]
        subprocess.run(cmd, check=True, capture_output=True, timeout=30)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Export failed: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during export: {e}")
        return False


@app.route("/auth", methods=["POST"])
def api_auth():
    try:
        info = request.json
        if not info or "username" not in info:
            return jsonify({"error": "Missing username"}), 400
        return jsonify({"token": auth_user(info)})
    except Exception as e:
        logger.error(f"Auth error: {e}")
        return jsonify({"error": "Authentication failed"}), 500


@app.route("/profile")
def api_profile():
    try:
        uid = request.args.get("id")
        if not uid:
            return jsonify({"error": "Missing id parameter"}), 400
        return jsonify(query_profile(uid))
    except Exception as e:
        logger.error(f"Profile error: {e}")
        return jsonify({"error": "Profile retrieval failed"}), 500


@app.route("/transfer", methods=["POST"])
def api_transfer():
    try:
        p = request.json
        if not p:
            return jsonify({"error": "Missing request body"}), 400
        result = transfer_funds(p)
        return jsonify({"result": result})
    except Exception as e:
        logger.error(f"Transfer error: {e}")
        return jsonify({"error": "Transfer failed"}), 500


@app.route("/config", methods=["POST"])
def api_config():
    try:
        file_path = request.json.get("file") if request.json else None
        if not file_path:
            return jsonify({"error": "Missing file parameter"}), 400
        return jsonify(update_records(file_path))
    except ValueError as e:
        logger.warning(f"Config error: {e}")
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        logger.error(f"Config error: {e}")
        return jsonify({"error": "Config update failed"}), 500


@app.route("/export")
def api_export():
    try:
        name = request.args.get("name")
        if not name:
            return jsonify({"error": "Missing name parameter"}), 400
        success = export_data(name)
        if success:
            return jsonify({"ok": 1})
        else:
            return jsonify({"error": "Export failed"}), 500
    except ValueError as e:
        logger.warning(f"Export error: {e}")
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Export error: {e}")
        return jsonify({"error": "Export failed"}), 500


if __name__ == "__main__":
    # Disable debug mode in production
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    app.run(debug=debug_mode, host="127.0.0.1", port=5000)
