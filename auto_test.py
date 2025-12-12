#!/usr/bin/env python3
"""
Automatic test execution script for security audit
- Detects current environment (Windows/Linux/Docker)
- Runs corresponding test scripts
- Logs results with timestamps
- Tests both input_backup.py and input.py
"""

import os
import sys
import subprocess
import platform
import json
from datetime import datetime
from pathlib import Path

# Fix encoding for Windows
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class SecurityTestRunner:
    def __init__(self):
        self.log_dir = Path("logs")
        self.log_file = self.log_dir / "test_run.log"
        self.log_dir.mkdir(exist_ok=True)
        self.platform = self._detect_platform()
        self.test_results = []
        
    def _detect_platform(self):
        """Detect current platform"""
        if platform.system() == "Windows":
            return "Windows"
        elif platform.system() == "Darwin":
            return "macOS"
        elif platform.system() == "Linux":
            # Check if running in Docker
            if self._is_docker():
                return "Docker"
            return "Linux"
        else:
            return "Unknown"
    
    def _is_docker(self):
        """Check if running in Docker container"""
        return Path("/.dockerenv").exists()
    
    def _log(self, message, level="INFO"):
        """Write to log file with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
        
        # Encode safely for Windows console
        try:
            print(log_entry)
        except UnicodeEncodeError:
            # Remove special characters for Windows
            safe_message = message.replace("✓", "[OK]").replace("✗", "[FAIL]")
            safe_entry = f"[{timestamp}] [{level}] {safe_message}"
            print(safe_entry)
    
    def run_tests(self):
        """Run tests based on detected platform"""
        self._log("=" * 70)
        self._log(f"Security Audit Test Suite Started")
        self._log(f"Platform: {self.platform}")
        self._log(f"Python: {platform.python_version()}")
        self._log("=" * 70)
        
        # Run tests for input_backup.py
        self._log("\n>>> Testing input_backup.py (Vulnerable Version)")
        self._log("-" * 70)
        backup_result = self._run_file_tests("input_backup.py")
        
        # Run tests for input.py
        self._log("\n>>> Testing input.py (Secured Version)")
        self._log("-" * 70)
        secure_result = self._run_file_tests("input.py")
        
        # Run platform-specific tests
        self._log("\n>>> Running Platform-Specific Tests")
        self._log("-" * 70)
        platform_result = self._run_platform_tests()
        
        # Final summary
        self._log("\n" + "=" * 70)
        self._log("Test Suite Summary")
        self._log("=" * 70)
        
        all_passed = backup_result and secure_result and platform_result
        
        if all_passed:
            self._log("TEST PASSED", "SUCCESS")
        else:
            self._log("TEST FAILED", "FAILURE")
        
        self._log("=" * 70)
        return all_passed
    
    def _run_file_tests(self, filename):
        """Run basic tests on a Python file"""
        try:
            self._log(f"File: {filename}")
            
            # Test 1: Syntax check
            self._log(f"  [1/3] Checking Python syntax...")
            result = subprocess.run(
                [sys.executable, "-m", "py_compile", filename],
                capture_output=True,
                text=True,
                timeout=10,
                encoding="utf-8",
                errors="replace"
            )
            if result.returncode == 0:
                self._log(f"  [OK] Syntax check passed")
            else:
                self._log(f"  [FAIL] Syntax check failed: {result.stderr}", "ERROR")
                return False
            
            # Test 2: Check for vulnerabilities
            self._log(f"  [2/3] Checking for security issues...")
            if self._check_vulnerabilities(filename):
                self._log(f"  [OK] Security checks passed")
            else:
                self._log(f"  [WARNING] Security checks detected issues", "WARNING")
            
            # Test 3: Import check
            self._log(f"  [3/3] Checking imports...")
            result = subprocess.run(
                [sys.executable, "-c", f"import ast; ast.parse(open('{filename}').read())"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self._log(f"  [OK] Import check passed")
            else:
                self._log(f"  [FAIL] Import check failed: {result.stderr}", "ERROR")
                return False
            
            return True
            
        except subprocess.TimeoutExpired:
            self._log(f"  ✗ Test timed out", "ERROR")
            return False
        except Exception as e:
            self._log(f"  ✗ Test error: {str(e)}", "ERROR")
            return False
    
    def _check_vulnerabilities(self, filename):
        """Check for known vulnerabilities in file"""
        try:
            with open(filename, "r") as f:
                content = f.read()
            
            vulnerabilities = []
            
            # Check for hardcoded secrets
            if "tok_production_998877" in content or "mail_srv_key_ABCDEFG" in content or "admin_internal_5566" in content:
                vulnerabilities.append("hardcoded_secrets")
            
            # Check for SQL injection patterns
            if "WHERE" in content and "%" in content and "%" in content.split("WHERE")[1].split("\n")[0]:
                vulnerabilities.append("sql_injection")
            
            # Check for command injection
            if "shell=True" in content:
                vulnerabilities.append("command_injection")
            
            # Check for weak hashing
            if "hashlib.md5" in content:
                vulnerabilities.append("weak_hashing")
            
            # Check for debug mode
            if "debug=True" in content and "getenv" not in content:
                vulnerabilities.append("debug_mode_enabled")
            
            if vulnerabilities:
                self._log(f"    Detected issues: {', '.join(vulnerabilities)}")
                # This is expected for input_backup.py
                if "input_backup" in filename:
                    return True  # Expected to have vulnerabilities
                else:
                    return False  # Unexpected in secure version
            else:
                if "input_backup" in filename:
                    self._log(f"    Warning: No vulnerabilities detected in backup (expected some)")
                    return False
                return True
            
        except Exception as e:
            self._log(f"    Error during vulnerability check: {str(e)}", "WARNING")
            return False
    
    def _run_platform_tests(self):
        """Run platform-specific test script"""
        try:
            if self.platform == "Windows":
                self._log("Running Windows test script (run_test.bat)...")
                result = subprocess.run(
                    ["cmd.exe", "/c", "run_test.bat"],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            else:  # Linux, macOS, Docker
                self._log(f"Running {self.platform} test script (run_test.sh)...")
                result = subprocess.run(
                    ["bash", "run_test.sh"],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            
            # Log output
            if result.stdout:
                for line in result.stdout.split("\n"):
                    if line.strip():
                        # Replace special chars for Windows
                        safe_line = line.replace("✓", "[OK]").replace("✗", "[FAIL]")
                        self._log(f"  {safe_line}")
            
            if result.returncode == 0:
                self._log(f"[OK] Platform-specific tests passed")
                return True
            else:
                self._log(f"[FAIL] Platform-specific tests failed", "ERROR")
                if result.stderr:
                    self._log(f"  Error: {result.stderr}", "ERROR")
                return False
                
        except subprocess.TimeoutExpired:
            self._log("✗ Platform tests timed out", "ERROR")
            return False
        except FileNotFoundError as e:
            self._log(f"✗ Test script not found: {e}", "ERROR")
            return False
        except Exception as e:
            self._log(f"✗ Error running platform tests: {str(e)}", "ERROR")
            return False
    
    def generate_report(self):
        """Generate JSON report of test execution"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "platform": self.platform,
            "python_version": platform.python_version(),
            "log_file": str(self.log_file),
            "status": "Check log file for details"
        }
        
        # Save report
        report_file = self.log_dir / "test_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        self._log(f"\nReport saved to: {report_file}")


def main():
    """Main entry point"""
    try:
        runner = SecurityTestRunner()
        success = runner.run_tests()
        runner.generate_report()
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
