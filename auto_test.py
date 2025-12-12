#!/usr/bin/env python3
"""
Automatically run platform-appropriate tests for input_backup.py and input.py
and save logs to logs/test_run.log. The script detects Windows vs Unix vs Docker
and runs the correct test wrapper. It records timestamps and a final TEST PASSED
or TEST FAILED line.
"""
import os
import platform
import subprocess
import datetime
import shutil
import sys


LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")


def detect_environment():
    system = platform.system()
    # naive docker detection: presence of /.dockerenv or 'docker' in cgroup
    in_docker = False
    try:
        if os.path.exists("/.dockerenv"):
            in_docker = True
        else:
            with open("/proc/1/cgroup", "r") as f:
                if "docker" in f.read():
                    in_docker = True
    except Exception:
        pass
    return system, in_docker


def run_test_script_for_file(system, filename):
    if system == "Windows":
        cmd = ["cmd.exe", "/c", "run_test.bat", filename]
    else:
        # Linux / macOS / Docker
        # Use bash to ensure consistent shell
        cmd = ["bash", "run_test.sh", filename]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def ensure_logs():
    os.makedirs(LOG_DIR, exist_ok=True)


def ts():
    return datetime.datetime.utcnow().isoformat() + "Z"


def main():
    system, in_docker = detect_environment()
    ensure_logs()
    entries = []
    overall_pass = True

    # Files to test in sequence
    targets = ["input_backup.py", "input.py"]

    with open(LOG_FILE, "a", encoding="utf-8") as logf:
        header = f"\n=== Test run: {ts()} | env={system} | in_docker={in_docker} ===\n"
        logf.write(header)
        for t in targets:
            logf.write(f"--- Running test for: {t} ---\n")
            rc, out = run_test_script_for_file(system, t)
            entry = {
                "timestamp": ts(),
                "file": t,
                "return_code": rc,
                "output": out.strip()
            }
            logf.write(f"Timestamp: {entry['timestamp']}\n")
            logf.write(f"File: {t}\n")
            logf.write("Output:\n")
            logf.write(out + "\n")
            logf.write(f"Exit code: {rc}\n")

            # Expectations: backup should fail (vulnerable), fixed input.py should pass (secure)
            if t == "input_backup.py":
                expected_ok = (rc != 0)
            else:
                expected_ok = (rc == 0)

            status = "PASSED" if expected_ok else "FAILED"
            logf.write(f"Test status: {status}\n")
            if not expected_ok:
                overall_pass = False

        final = "TEST PASSED" if overall_pass else "TEST FAILED"
        logf.write(f"=== Final status: {final} ===\n")

    print(final)
    return 0 if overall_pass else 2


if __name__ == "__main__":
    rc = main()
    sys.exit(rc)
