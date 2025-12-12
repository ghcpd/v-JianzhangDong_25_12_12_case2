import importlib.util
import sqlite3
import os
import sys
import tempfile
import time
import subprocess


def import_module_from_path(path, name="module_under_test"):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def setup_db(db_file):
    if os.path.exists(db_file):
        os.remove(db_file)
    conn = sqlite3.connect(db_file)
    c = conn.cursor()
    c.execute("CREATE TABLE profiles (id TEXT PRIMARY KEY, name TEXT, balance REAL)")
    c.execute("INSERT INTO profiles (id,name,balance) VALUES ('1','Alice',100)")
    c.execute("INSERT INTO profiles (id,name,balance) VALUES ('2','Bob',50)")
    conn.commit()
    conn.close()


def write_config(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write('setting: value\n')


def test_sql_injection(mod):
    # injection payload should return multiple rows in insecure variant
    res = mod.query_profile("1' OR '1'='1")
    multiple = len(res) > 1
    return multiple


def test_auth_digest(mod):
    t = mod.auth_user({'username': 'alice'})
    return len(t)


def test_update_records_traversal(mod):
    try:
        # attempt to read a file outside the config dir; create a secrets file
        os.makedirs('secrets', exist_ok=True)
        with open(os.path.join('secrets', 'secret.yml'), 'w') as f:
            f.write('s: 1')
        # Pass a path that contains a directory separator; insecure module should open it
        mod.update_records('secrets/secret.yml')
        return True
    except Exception:
        return False


def test_export_name_validation(mod):
    try:
        mod.export_data('test;rm -rf')
        return True
    except Exception:
        return False


def run_tests_for_module(module_path):
    print(f"Testing module: {module_path}")
    m = import_module_from_path(module_path)
    DB_FILE = os.getenv('DB_FILE', 'appdata.db')
    setup_db(DB_FILE)
    write_config(os.path.join(os.getenv('CONFIG_DIR', 'configs'), 'test.yml'))

    results = {}
    try:
        results['sql_injection'] = test_sql_injection(m)
    except Exception as e:
        results['sql_injection'] = f"error: {e}"

    try:
        results['auth_digest_len'] = test_auth_digest(m)
    except Exception as e:
        results['auth_digest_len'] = f"error: {e}"

    try:
        results['update_traversal_allowed'] = test_update_records_traversal(m)
    except Exception as e:
        results['update_traversal_allowed'] = f"error: {e}"

    try:
        results['export_injection_allowed'] = test_export_name_validation(m)
    except Exception as e:
        results['export_injection_allowed'] = f"error: {e}"

    # Summary: For insecure backup we expect sql_injection True, auth_digest_len==32, update_traversal_allowed True, export_injection_allowed True
    # For secure we expect sql_injection False, auth_digest_len==64, update_traversal_allowed False, export_injection_allowed False

    print("Results:")
    for k, v in results.items():
        print(f" - {k}: {v}")

    # determine pass/fail based on heuristics
    if os.path.basename(module_path) == 'input_backup.py':
        passed = (results['sql_injection'] is True and results['auth_digest_len'] == 32 and results['update_traversal_allowed'] is True and results['export_injection_allowed'] is True)
    else:
        passed = (results['sql_injection'] is False and results['auth_digest_len'] == 64 and results['update_traversal_allowed'] is False and results['export_injection_allowed'] is False)

    return passed, results


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: test_runner.py <path_to_module>')
        sys.exit(2)
    path = sys.argv[1]
    ok, res = run_tests_for_module(path)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
