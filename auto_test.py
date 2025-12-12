import os
import subprocess
import platform
import datetime
import sys

LOG_DIR = 'logs'
LOG_FILE = os.path.join(LOG_DIR, 'test_run.log')
MODULES = ['input_backup.py', 'input.py']

os.makedirs(LOG_DIR, exist_ok=True)

def log(msg):
    ts = datetime.datetime.utcnow().isoformat() + 'Z'
    with open(LOG_FILE, 'a') as f:
        f.write(f"[{ts}] {msg}\n")


def run_script(script, module):
    # script: path to run_test.sh or run_test.bat
    cmd = [script, module]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, shell=(platform.system()=='Windows'))
        out = res.stdout + '\n' + res.stderr
        log(f"Running {script} for {module}")
        log(out)
        if res.returncode == 0:
            log(f"TEST PASSED: {module}")
            return True
        else:
            log(f"TEST FAILED: {module}")
            return False
    except Exception as e:
        log(f"ERROR running test script: {e}")
        return False


if __name__ == '__main__':
    is_windows = platform.system() == 'Windows'
    script = 'run_test.bat' if is_windows else './run_test.sh'
    overall = True
    for mod in MODULES:
        log(f"Starting test for module: {mod}")
        ok = run_script(script, mod)
        overall = overall and ok
    final = 'TEST PASSED' if overall else 'TEST FAILED'
    log(final)
    print(final)
    sys.exit(0 if overall else 1)
