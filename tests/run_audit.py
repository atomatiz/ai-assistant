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
    print(f"\n{'-' * 80}")
    print(f"Running {description}...")
    print(f"{'-' * 80}")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    if result.returncode != 0:
        print(f"\n❌ {description} failed with exit code {result.returncode}")
    else:
        print(f"\n✅ {description} passed")
    return result.returncode


def main():
    exit_codes = []
    bandit_cmd = [
        "bandit",
        "-r",
        "-ll",
        "-s",
        "B104",
    ] + INCLUDE_DIRS
    exit_codes.append(run_command(bandit_cmd, "bandit security scan"))
    safety_cmd = [
        "safety",
        "check",
        "--full-report",
        "-r",
        "requirements.txt",
    ]
    exit_codes.append(run_command(safety_cmd, "safety dependency check"))

    print(f"\n{'-' * 80}")
    print("Security Audit Summary:")
    print(f"{'-' * 80}")

    if any(exit_codes):
        print("❌ Some security checks failed. Please review the issues and address them.")
        return 1
    else:
        print("✅ All security checks passed!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
