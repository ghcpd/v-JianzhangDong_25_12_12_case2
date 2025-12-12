import os
import sys
import subprocess
import datetime

LOGFILE = os.path.join('logs', 'test_run.log')

os.makedirs('logs', exist_ok=True)

TARGETS = ['input_backup.py', 'input.py']


def run_command(cmd, env=None):
    proc = subprocess.run(cmd, shell=True, capture_output=True, env=env, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def timestamp():
    return datetime.datetime.utcnow().isoformat() + 'Z'


def main():
    overall_success = True
    for t in TARGETS:
        with open(LOGFILE, 'a') as fh:
            fh.write(f"[{timestamp()}] Running tests for {t}\n")
        env = os.environ.copy()
        env['TARGET_FILE'] = t
        # Decide which script to run
        if os.name == 'nt':
            cmd = f"run_test.bat {t}"
        else:
            cmd = f"./run_test.sh {t}"
        code, out = run_command(cmd, env=env)
        with open(LOGFILE, 'a') as fh:
            fh.write(out)
            fh.write(f"[{timestamp()}] Finished {t} with exit code {code}\n")
            if code == 0:
                fh.write(f"[{timestamp()}] TEST PASSED for {t}\n")
            else:
                fh.write(f"[{timestamp()}] TEST FAILED for {t}\n")
        if code != 0:
            overall_success = False
    # Final status
    with open(LOGFILE, 'a') as fh:
        if overall_success:
            fh.write(f"[{timestamp()}] TEST PASSED\n")
            print("TEST PASSED")
            sys.exit(0)
        else:
            fh.write(f"[{timestamp()}] TEST FAILED\n")
            print("TEST FAILED")
            sys.exit(1)


if __name__ == '__main__':
    main()
