import sys
import subprocess

if __name__ == "__main__":
    print("Executing pytest test suite...")
    # Run pytest command-line utility
    result = subprocess.run(["pytest", "-v"])
    sys.exit(result.returncode)
