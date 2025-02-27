import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.absolute()

INCLUDE_DIRS = [
    "./core",
    "./constants",
    "./gateways",
    "./models",
    "./services",
    "./utils",
    "./tests",
    "./main.py",
]


def run_command(cmd, description):
    print("\n" + "-" * 80)
    print("Running " + description + "...")
    print("-" * 80)
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    if result.returncode != 0:
        print("\n❌ " + description + " failed with exit code " + str(result.returncode))
        if description == "flake8 (report only)":
            print("⚠️  Treating flake8 failures as warnings only")
            return 0
    else:
        print("\n✅ " + description + " passed")
    return result.returncode


def fix_issues():
    """Fix linting issues automatically using autopep8, black, and isort."""
    print("\n" + "-" * 80)
    print("Fixing linting issues...")
    print("-" * 80)
    
    autopep8_cmd = [
        "autopep8",
        "--in-place",
        "--aggressive",
        "--max-line-length=100",
        "--recursive",
    ] + INCLUDE_DIRS
    
    subprocess.run(autopep8_cmd, cwd=PROJECT_ROOT)
    print("✅ Applied autopep8 fixes")
    
    black_cmd = [
        "black",
        "--line-length=100",
    ] + INCLUDE_DIRS
    
    subprocess.run(black_cmd, cwd=PROJECT_ROOT)
    print("✅ Applied black formatting")
    
    isort_cmd = [
        "isort",
        "--profile=black",
    ] + INCLUDE_DIRS
    
    subprocess.run(isort_cmd, cwd=PROJECT_ROOT)
    print("✅ Applied import sorting")
    
    print("\n" + "-" * 80)
    print("Linting fixes applied!")
    print("-" * 80)
    print("Run 'python tests/run_lint.py' to check if all issues are fixed.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Run linting checks or fix linting issues.")
    parser.add_argument("--fix", action="store_true", help="Fix linting issues automatically")
    args = parser.parse_args()
    
    if args.fix:
        return fix_issues()
    
    issues_found = False
    flake8_cmd = [
        "flake8",
        "--max-line-length=100",
        "--exit-zero",
    ] + INCLUDE_DIRS

    flake8_result = subprocess.run(flake8_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    print("\n" + "-" * 80)
    print("Running flake8 (report only)...")
    print("-" * 80)
    print(flake8_result.stdout)

    if flake8_result.stdout.strip():
        issues_found = True
        print("\n⚠️  Flake8 issues found (treating as warnings only)")
    else:
        print("\n✅ flake8 check passed")
    black_cmd = [
        "black",
        "--check",
        "--line-length=100",
        "--diff",
    ] + INCLUDE_DIRS

    black_result = subprocess.run(black_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    print(black_result.stdout)

    if "would reformat" in black_result.stdout:
        issues_found = True
        print("\n⚠️  Black formatting issues found")
    else:
        print("\n✅ Black formatting check passed")

    isort_cmd = [
        "isort",
        "--diff",
        "--profile=black",
    ] + INCLUDE_DIRS
    
    isort_result = subprocess.run(isort_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    print(isort_result.stdout)

    if isort_result.stdout.strip() and "---" in isort_result.stdout:
        issues_found = True
        print("\n⚠️  Import sorting issues found")
    else:
        print("\n✅ Import sorting check passed")

    print("\n" + "-" * 80)
    print("Linting Summary:")
    print("-" * 80)

    if issues_found:
        print("❌ Linting issues were found.")
        print("   Please fix these issues before committing your code.")
        print("   You can run the following command to automatically fix most issues:")
        print("   - python tests/run_lint.py --fix")
        return 1
    else:
        print("✅ All linting checks passed!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
