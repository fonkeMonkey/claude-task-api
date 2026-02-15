#!/usr/bin/env python3
"""
Crash Simulator - Tests edge cases that could crash the Task API
Simulates various failure scenarios to identify vulnerabilities
"""
import requests
import json
import os
import shutil
import time
from pathlib import Path

# API Configuration
BASE_URL = "http://localhost:5001"
DATA_DIR = "data"
DB_FILE = "data/tasks.json"


class Colors:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}\n")


def print_test(name, description=""):
    """Print test information"""
    print(f"{Colors.BOLD}{Colors.BLUE}TEST:{Colors.RESET} {name}")
    if description:
        print(f"  {Colors.MAGENTA}→{Colors.RESET} {description}")


def print_result(crashed, error_msg="", expected=False):
    """Print test result"""
    if crashed:
        if expected:
            print(f"  {Colors.YELLOW}⚠ CRASHED (Expected):{Colors.RESET} {error_msg}")
        else:
            print(f"  {Colors.RED}✗ CRASHED:{Colors.RESET} {error_msg}")
    else:
        print(f"  {Colors.GREEN}✓ HANDLED GRACEFULLY{Colors.RESET}")
    print()


def backup_data():
    """Backup current data directory"""
    if os.path.exists(DATA_DIR):
        backup_dir = f"{DATA_DIR}_backup_{int(time.time())}"
        shutil.copytree(DATA_DIR, backup_dir)
        return backup_dir
    return None


def restore_data(backup_dir):
    """Restore data from backup"""
    if backup_dir and os.path.exists(backup_dir):
        if os.path.exists(DATA_DIR):
            shutil.rmtree(DATA_DIR)
        shutil.copytree(backup_dir, DATA_DIR)
        shutil.rmtree(backup_dir)


def test_api_available():
    """Check if API is running"""
    try:
        response = requests.get(f"{BASE_URL}/tasks", timeout=2)
        return True
    except requests.exceptions.RequestException:
        return False


# ==============================================================================
# FILE SYSTEM CRASH TESTS
# ==============================================================================

def test_missing_data_directory():
    """Test: Data directory doesn't exist"""
    print_test("Missing Data Directory", "Remove data/ folder entirely")

    backup = backup_data()
    if os.path.exists(DATA_DIR):
        shutil.rmtree(DATA_DIR)

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json={"title": "Test task"},
            timeout=2
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=True)
    except Exception as e:
        print_result(True, str(e), expected=True)
    finally:
        restore_data(backup)


def test_corrupted_json_file():
    """Test: JSON file is corrupted"""
    print_test("Corrupted JSON File", "Write invalid JSON to tasks.json")

    backup = backup_data()
    os.makedirs(DATA_DIR, exist_ok=True)

    # Write corrupted JSON
    with open(DB_FILE, 'w') as f:
        f.write("{invalid json, missing bracket")

    try:
        response = requests.get(f"{BASE_URL}/tasks", timeout=2)
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}: {response.text[:100]}"
        print_result(crashed, error_msg, expected=True)
    except Exception as e:
        print_result(True, str(e), expected=True)
    finally:
        restore_data(backup)


def test_permission_denied():
    """Test: File has no read/write permissions"""
    print_test("Permission Denied", "Make tasks.json read-only")

    backup = backup_data()
    os.makedirs(DATA_DIR, exist_ok=True)

    # Create file and make it read-only
    with open(DB_FILE, 'w') as f:
        json.dump([], f)
    os.chmod(DB_FILE, 0o000)  # No permissions

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json={"title": "Test"},
            timeout=2
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=True)
    except Exception as e:
        print_result(True, str(e), expected=True)
    finally:
        os.chmod(DB_FILE, 0o644)  # Restore permissions
        restore_data(backup)


def test_disk_full_simulation():
    """Test: Simulate disk full (can't actually test without filling disk)"""
    print_test("Disk Full Simulation", "Would fail on actual disk full")
    print(f"  {Colors.YELLOW}⚠ SKIPPED:{Colors.RESET} Cannot safely simulate disk full\n")


# ==============================================================================
# INPUT VALIDATION CRASH TESTS
# ==============================================================================

def test_invalid_json_syntax():
    """Test: Invalid JSON syntax in request"""
    print_test("Invalid JSON Syntax", "Send malformed JSON")

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            data="{ invalid json",
            headers={"Content-Type": "application/json"},
            timeout=2
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=True)


def test_null_values():
    """Test: Null/None values in required fields"""
    print_test("Null Values", "Send null for required field")

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json={"title": None},
            timeout=2
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}: {response.text[:100]}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=True)


def test_empty_string_title():
    """Test: Empty string or whitespace-only title"""
    print_test("Empty/Whitespace Title", "Title is empty or only spaces")

    for title in ["", "   ", "\t\n", "  \n  \t  "]:
        try:
            response = requests.post(
                f"{BASE_URL}/tasks",
                json={"title": title},
                timeout=2
            )
            if response.status_code == 200:
                print(f"  {Colors.YELLOW}⚠ ACCEPTED:{Colors.RESET} Empty title '{repr(title)}' was accepted")
            else:
                print(f"  {Colors.GREEN}✓ REJECTED:{Colors.RESET} Status {response.status_code}")
        except Exception as e:
            print(f"  {Colors.RED}✗ ERROR:{Colors.RESET} {str(e)}")
    print()


def test_extremely_long_title():
    """Test: Extremely long title (DoS attack)"""
    print_test("Extremely Long Title", "10MB title string")

    huge_title = "A" * (10 * 1024 * 1024)  # 10 MB

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json={"title": huge_title},
            timeout=5
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=False)


def test_unicode_and_emoji():
    """Test: Unicode and emoji in titles"""
    print_test("Unicode/Emoji Characters", "Test various Unicode characters")

    test_strings = [
        "🔥 Hot task 🔥",
        "Task with 中文字符",
        "Emojis: 😀😃😄😁",
        "Math: ∑∫∂√π",
        "Box: ┌─┐│ │└─┘"
    ]

    for test_str in test_strings:
        try:
            response = requests.post(
                f"{BASE_URL}/tasks",
                json={"title": test_str},
                timeout=2
            )
            if response.status_code < 500:
                print(f"  {Colors.GREEN}✓{Colors.RESET} '{test_str[:30]}...' - Status {response.status_code}")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} '{test_str[:30]}...' - Status {response.status_code}")
        except Exception as e:
            print(f"  {Colors.RED}✗ ERROR:{Colors.RESET} {str(e)}")
    print()


def test_sql_injection_attempts():
    """Test: SQL injection patterns (should be safe with JSON)"""
    print_test("SQL Injection Patterns", "Common SQL injection strings")

    sql_patterns = [
        "'; DROP TABLE tasks; --",
        "1' OR '1'='1",
        "admin'--",
        "<script>alert('xss')</script>"
    ]

    for pattern in sql_patterns:
        try:
            response = requests.post(
                f"{BASE_URL}/tasks",
                json={"title": pattern},
                timeout=2
            )
            if response.status_code == 200:
                print(f"  {Colors.GREEN}✓{Colors.RESET} Safely stored: '{pattern[:40]}'")
            else:
                print(f"  {Colors.YELLOW}⚠{Colors.RESET} Status {response.status_code}: '{pattern[:40]}'")
        except Exception as e:
            print(f"  {Colors.RED}✗{Colors.RESET} {str(e)}")
    print()


def test_invalid_tag_types():
    """Test: Invalid tag data types"""
    print_test("Invalid Tag Types", "Tags with wrong types")

    invalid_tags = [
        {"title": "Task", "tags": "not-array"},
        {"title": "Task", "tags": [1, 2, 3]},
        {"title": "Task", "tags": [None, "valid"]},
        {"title": "Task", "tags": {"key": "value"}},
        {"title": "Task", "tags": [[]]},
    ]

    for payload in invalid_tags:
        try:
            response = requests.post(
                f"{BASE_URL}/tasks",
                json=payload,
                timeout=2
            )
            if response.status_code == 400:
                print(f"  {Colors.GREEN}✓ REJECTED:{Colors.RESET} {payload['tags']}")
            elif response.status_code >= 500:
                print(f"  {Colors.RED}✗ CRASHED:{Colors.RESET} {payload['tags']}")
            else:
                print(f"  {Colors.YELLOW}⚠ ACCEPTED:{Colors.RESET} {payload['tags']}")
        except Exception as e:
            print(f"  {Colors.RED}✗ ERROR:{Colors.RESET} {str(e)}")
    print()


def test_extremely_long_tag_list():
    """Test: Thousands of tags"""
    print_test("Extremely Long Tag List", "10,000 tags")

    huge_tags = [f"tag{i}" for i in range(10000)]

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json={"title": "Task", "tags": huge_tags},
            timeout=5
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=False)


# ==============================================================================
# DATA INTEGRITY CRASH TESTS
# ==============================================================================

def test_concurrent_writes():
    """Test: Simultaneous writes (race condition)"""
    print_test("Concurrent Writes", "Multiple simultaneous POST requests")

    import threading
    results = []

    def create_task(n):
        try:
            response = requests.post(
                f"{BASE_URL}/tasks",
                json={"title": f"Concurrent task {n}"},
                timeout=2
            )
            results.append(response.json())
        except Exception as e:
            results.append({"error": str(e)})

    # Create 10 tasks simultaneously
    threads = [threading.Thread(target=create_task, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Check for duplicate IDs
    ids = [r.get('id') for r in results if 'id' in r]
    duplicates = len(ids) - len(set(ids))

    if duplicates > 0:
        print(f"  {Colors.RED}✗ DATA CORRUPTION:{Colors.RESET} {duplicates} duplicate IDs found")
    else:
        print(f"  {Colors.GREEN}✓ NO DUPLICATES:{Colors.RESET} All IDs unique")
    print()


def test_invalid_task_id():
    """Test: Invalid task ID formats"""
    print_test("Invalid Task IDs", "Non-integer, negative, zero IDs")

    invalid_ids = ["abc", "-1", "0", "999999999999", "1.5", "null"]

    for task_id in invalid_ids:
        try:
            response = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=2)
            if response.status_code == 404:
                print(f"  {Colors.GREEN}✓{Colors.RESET} ID '{task_id}' - 404 Not Found")
            elif response.status_code >= 500:
                print(f"  {Colors.RED}✗{Colors.RESET} ID '{task_id}' - Server Error")
            else:
                print(f"  {Colors.YELLOW}⚠{Colors.RESET} ID '{task_id}' - Status {response.status_code}")
        except Exception as e:
            print(f"  {Colors.RED}✗{Colors.RESET} ID '{task_id}' - {str(e)}")
    print()


# ==============================================================================
# NETWORK/API CRASH TESTS
# ==============================================================================

def test_missing_content_type():
    """Test: POST without Content-Type header"""
    print_test("Missing Content-Type", "POST without Content-Type header")

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            data='{"title": "Test"}',
            timeout=2
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=False)


def test_wrong_http_method():
    """Test: Wrong HTTP method"""
    print_test("Wrong HTTP Method", "PUT instead of POST")

    try:
        response = requests.put(
            f"{BASE_URL}/tasks",
            json={"title": "Test"},
            timeout=2
        )
        if response.status_code == 405:
            print_result(False, "Correctly returned 405 Method Not Allowed")
        else:
            print_result(True, f"Unexpected status {response.status_code}")
    except Exception as e:
        print_result(True, str(e))


def test_very_large_request():
    """Test: Extremely large request body"""
    print_test("Very Large Request", "100MB request body")

    huge_payload = {
        "title": "Test",
        "tags": ["tag"] * 1000000  # 1 million tags
    }

    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json=huge_payload,
            timeout=10
        )
        crashed = response.status_code >= 500
        error_msg = f"Status {response.status_code}"
        print_result(crashed, error_msg, expected=False)
    except Exception as e:
        print_result(True, str(e), expected=False)


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    """Run all crash tests"""
    print(f"\n{Colors.BOLD}{Colors.MAGENTA}")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║             TASK API - CRASH SIMULATOR                             ║")
    print("║                                                                    ║")
    print("║  Testing edge cases that could crash the application              ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}\n")

    # Check if API is running
    if not test_api_available():
        print(f"{Colors.RED}✗ ERROR: API is not running at {BASE_URL}{Colors.RESET}")
        print(f"Please start the API with: python main.py\n")
        return

    print(f"{Colors.GREEN}✓ API is running at {BASE_URL}{Colors.RESET}\n")

    # Run all tests
    print_header("FILE SYSTEM CRASH TESTS")
    test_missing_data_directory()
    test_corrupted_json_file()
    test_permission_denied()
    test_disk_full_simulation()

    print_header("INPUT VALIDATION CRASH TESTS")
    test_invalid_json_syntax()
    test_null_values()
    test_empty_string_title()
    test_extremely_long_title()
    test_unicode_and_emoji()
    test_sql_injection_attempts()
    test_invalid_tag_types()
    test_extremely_long_tag_list()

    print_header("DATA INTEGRITY CRASH TESTS")
    test_concurrent_writes()
    test_invalid_task_id()

    print_header("NETWORK/API CRASH TESTS")
    test_missing_content_type()
    test_wrong_http_method()
    test_very_large_request()

    print(f"\n{Colors.BOLD}{Colors.CYAN}")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║                     CRASH SIMULATION COMPLETE                      ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}\n")


if __name__ == "__main__":
    main()
