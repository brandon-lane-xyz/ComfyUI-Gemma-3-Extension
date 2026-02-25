import os
import subprocess
import sys

def install_requirements():
    req_file = os.path.join(os.path.dirname(__file__), "requirements.txt")
    if os.path.exists(req_file):
        print(f"Installing requirements from {req_file}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
            print("Successfully installed requirements.")
        except subprocess.CalledProcessError as e:
            print(f"Failed to install requirements: {e}")

if __name__ == "__main__":
    install_requirements()
