#!/usr/bin/env python3
"""
Lightweight security test runner for this exercise.
Exit code: 0 = no issues found; 1 = issues detected

This runner performs a mixture of static checks and dynamic checks (safe) to
detect the vulnerabilities that were present in the original input.py.
"""
import sys
import os
import re
import importlib.util
import sqlite3
import time


def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def load_module_from_path(path):
    name = f"tested_module_{int(time.time()*1000)}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_hardcoded_secrets(content):
    findings = []
    for var in ("PAYMENT_TOKEN", "MAIL_SERVER_KEY", "INTERNAL_AUTH"):
        if re.search(rf"^{var}\s*=\s*[\'\"]", content, re.M):
            findings.append(("Hardcoded secret", var))
    return findings


def check_md5_usage(content):
    return ["MD5 hashing used"] if "hashlib.md5(" in content else []


def check_shell_execution(content):
    if "subprocess.Popen" in content and "shell=True" in content:
        return ["Shell execution with shell=True detected"]
    return []


def check_debug_mode(content):
    if re.search(r"app\.run\([^)]*debug\s*=\s*True", content):
        return ["Flask debug=True is enabled"]
    return []


def check_unauthenticated_endpoints(content):
    if "@app.route" in content and ("require_api_key" not in content and "Authorization" not in content):
        return ["Flask endpoints defined without authentication"]
    return []


def check_open_path_yaml(content):
    # Detect pattern of opening a user supplied path directly and passing to yaml.safe_load
    if "def update_records" in content:
        block = re.search(r"def update_records\((?:.|\n)*?\n\n", content)
    if "open(path)" in content and "yaml.safe_load" in content:
        return ["Arbitrary file read via open(path) and yaml.safe_load"]
    return []


def dynamic_sql_injection_test(mod):
    findings = []
    db_path = getattr(mod, "DB_FILE", "appdata.db")
    # backup existing DB if present
    backed_up = False
    backup_path = None
    try:
        if os.path.exists(db_path):
            backup_path = db_path + ".testrunner.bak"
            os.replace(db_path, backup_path)
            backed_up = True
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS profiles (id TEXT PRIMARY KEY, name TEXT, balance REAL)")
        c.execute("DELETE FROM profiles")
        c.execute("INSERT INTO profiles (id,name,balance) VALUES (?, ?, ?)", ("1", "Alice", 100.0))
        c.execute("INSERT INTO profiles (id,name,balance) VALUES (?, ?, ?)", ("2", "Bob", 200.0))
        conn.commit()
        conn.close()

        # Run the query_profile function with an injection payload
        try:
            result = mod.query_profile("1' OR '1'='1")
            if isinstance(result, list) and len(result) > 1:
                findings.append("SQL injection: query_profile returned multiple rows for injected id")
        except Exception as e:
            # If the module raises an error, assume it's handled (safer) unless it's a different error
            pass
    finally:
        try:
            if os.path.exists(db_path):
                os.remove(db_path)
        except Exception:
            pass
        if backed_up and backup_path and os.path.exists(backup_path):
            os.replace(backup_path, db_path)

    return findings


def dynamic_ssrf_test(mod):
    findings = []
    called = {"called": False}

    def fake_post(url, json=None, headers=None, timeout=None):
        called["called"] = True
        class Resp:
            text = "ok"
            status_code = 200
            def raise_for_status(self):
                return None
        return Resp()

    # Patch the module's requests.post
    orig_post = None
    if hasattr(mod, "requests") and hasattr(mod.requests, "post"):
        orig_post = mod.requests.post
        mod.requests.post = fake_post

    try:
        try:
            # Use a likely-external URL to test whether the function attempts to call it
            payload = {"target": "1", "amount": 10, "notify_url": "http://example.com/notify"}
            try:
                mod.transfer_funds(payload)
            except Exception:
                # If transfer_funds validates and rejects the URL then that's good; do nothing
                pass
            if called["called"]:
                findings.append("SSRF: transfer_funds called out to a user-supplied URL without proper validation")
        except Exception:
            pass
    finally:
        if orig_post is not None:
            mod.requests.post = orig_post

    return findings


def main():
    if len(sys.argv) < 2:
        print("Usage: test_runner.py <file-to-test.py>")
        sys.exit(2)
    target = sys.argv[1]
    if not os.path.exists(target):
        print(f"File not found: {target}")
        sys.exit(2)

    content = read_file(target)
    findings = []

    # Static checks
    findings += [f for f in check_hardcoded_secrets(content)]
    findings += check_md5_usage(content)
    findings += check_shell_execution(content)
    findings += check_debug_mode(content)
    findings += check_unauthenticated_endpoints(content)
    findings += check_open_path_yaml(content)

    # Dynamic checks require importing the module
    try:
        mod = load_module_from_path(target)
        findings += dynamic_sql_injection_test(mod)
        findings += dynamic_ssrf_test(mod)
    except Exception as e:
        print(f"Warning: failed to import module for dynamic tests: {e}")

    # Pretty-print results
    if findings:
        print("SECURITY CHECKS FAILED:\n")
        for i, f in enumerate(findings, 1):
            if isinstance(f, tuple):
                print(f"{i}. {f[0]}: {f[1]}")
            else:
                print(f"{i}. {f}")
        print("\nResult: vulnerabilities detected.")
        sys.exit(1)
    else:
        print("No issues found by lightweight checks.")
        sys.exit(0)


if __name__ == "__main__":
    main()
