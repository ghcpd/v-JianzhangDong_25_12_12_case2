import os
import sqlite3
import tempfile
import yaml
import json
import shutil
import pytest
import importlib.util
from pathlib import Path
from unittest import mock

TARGET = os.environ.get("TARGET_FILE", "input.py")


def load_module(path):
    spec = importlib.util.spec_from_file_location("tested", os.path.abspath(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "appdata.db"
    conn = sqlite3.connect(str(db_path))
    c = conn.cursor()
    c.execute("CREATE TABLE profiles (id INTEGER PRIMARY KEY, name TEXT, balance REAL)")
    c.execute("INSERT INTO profiles (id, name, balance) VALUES (1, 'Alice', 100.0)")
    c.execute("INSERT INTO profiles (id, name, balance) VALUES (2, 'Bob', 200.0)")
    conn.commit()
    conn.close()
    yield str(db_path)


@pytest.fixture
def tmp_config_dir(tmp_path):
    cfg_dir = tmp_path / "configs"
    cfg_dir.mkdir()
    cfg_file = cfg_dir / "good.yaml"
    cfg_file.write_text(yaml.safe_dump({"k": "v"}))
    # file outside of config dir
    outside = tmp_path / "outside.yaml"
    outside.write_text(yaml.safe_dump({"secret": 1}))
    return str(cfg_dir), str(cfg_file), str(outside)


def test_sql_injection_behavior(tmp_db):
    os.environ['DB_FILE'] = tmp_db
    mod = load_module(TARGET)
    # For legacy backup, DB_FILE is a constant; ensure module points to our temp DB
    try:
        mod.DB_FILE = tmp_db
    except Exception:
        pass
    malicious_id = "1' OR '1'='1"
    if TARGET.endswith('input_backup.py'):
        # backup should be vulnerable and return all rows
        res = mod.query_profile(malicious_id)
        assert len(res) >= 2
    else:
        # fixed should reject invalid id
        with pytest.raises(Exception):
            mod.query_profile(malicious_id)


def test_export_no_command_injection(tmp_db, tmp_path):
    os.environ['DB_FILE'] = tmp_db
    os.environ['EXPORT_DIR'] = str(tmp_path / 'exports')
    mod = load_module(TARGET)
    # benign name
    name = 'testexport'
    if TARGET.endswith('input_backup.py'):
        # backup uses subprocess.Popen with shell=True; mock it
        with mock.patch('subprocess.Popen') as popen:
            mod.export_data(name)
            popen.assert_called()
    else:
        # fixed should create zip and return path
        path = mod.export_data(name)
        assert os.path.exists(path)
        # ensure it is a zip file
        assert path.endswith('.zip')


def test_update_records_path_handling(tmp_config_dir):
    cfg_dir, cfg_file, outside = tmp_config_dir
    os.environ['CONFIG_DIR'] = cfg_dir
    mod = load_module(TARGET)
    if TARGET.endswith('input_backup.py'):
        # backup will read arbitrary paths; reading outside should work
        res = mod.update_records(outside)
        assert 'secret' in res
    else:
        # fixed should reject absolute or traversal paths
        with pytest.raises(Exception):
            mod.update_records(outside)


def test_transfer_notification_and_auth(tmp_db):
    os.environ['DB_FILE'] = tmp_db
    # Set trusted hosts and webhook secret for fixed implementation
    os.environ['TRUSTED_NOTIFY_HOSTS'] = 'localhost'
    os.environ['WEBHOOK_SECRET'] = 'whsec_test'
    os.environ['ADMIN_TOKEN'] = 'admintoken'
    mod = load_module(TARGET)
    payload = {'target': 'acct1', 'amount': 10, 'notify_url': 'https://localhost/test'}
    if TARGET.endswith('input_backup.py'):
        # backup will include PAYMENT_TOKEN in body
        with mock.patch('requests.post') as rp:
            rp.return_value.text = 'ok'
            rp.return_value.status_code = 200
            mod.transfer_funds(payload)
            args, kwargs = rp.call_args
            assert 'json' in kwargs and 'token' in kwargs['json']
    else:
        # fixed will sign payload and not include PAYMENT_TOKEN
        with mock.patch('requests.post') as rp:
            rp.return_value.text = 'ok'
            rp.return_value.status_code = 200
            mod.transfer_funds(payload)
            _, kwargs = rp.call_args
            assert 'headers' in kwargs and 'X-Signature' in kwargs['headers']


def test_api_auth_required_behavior():
    mod = load_module(TARGET)
    client = mod.app.test_client()
    # call transfer without auth; patch external calls to avoid network errors
    with mock.patch('requests.post') as rp:
        rp.return_value.status_code = 200
        rp.return_value.text = 'ok'
        r = client.post('/transfer', json={'target': 'a', 'amount': 1, 'notify_url': 'https://localhost/test'})
    if TARGET.endswith('input_backup.py'):
        # backup had no auth, should return 200 or propagate
        assert r.status_code == 200
    else:
        assert r.status_code == 401 or r.status_code == 403
