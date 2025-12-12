import platform
import subprocess
import datetime
import os

def detect_environment():
    system = platform.system()
    if system == 'Windows':
        return 'Windows'
    elif os.path.exists('/.dockerenv'):
        return 'Docker'
    else:
        return 'Linux'

def run_test(script, file):
    if platform.system() == 'Windows':
        cmd = ['cmd', '/c', script, file]
    else:
        cmd = ['bash', script, file]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def main():
    env = detect_environment()
    if env == 'Windows':
        test_script = 'run_test.bat'
    else:
        test_script = './run_test.sh'

    log_file = 'logs/test_run.log'
    with open(log_file, 'w') as log:
        for file in ['input_backup.py', 'input.py']:
            timestamp = datetime.datetime.now().isoformat()
            log.write(f"[{timestamp}] Testing {file}\n")
            print(f"Testing {file}...")
            exit_code, stdout, stderr = run_test(test_script, file)
            print(f"Exit code: {exit_code}")
            print(f"Stdout: {stdout}")
            print(f"Stderr: {stderr}")
            log.write(f"Output:\n{stdout}\n{stderr}\n")
            status = "TEST PASSED" if exit_code == 0 else "TEST FAILED"
            log.write(f"Exit Code: {exit_code}\n{status}\n\n")
            print(f"{status} for {file}")

if __name__ == "__main__":
    main()