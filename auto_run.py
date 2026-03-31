import subprocess
import sys

script = sys.argv[1]

while True:
    try:
        subprocess.check_call(["python", script])
        break
    except ModuleNotFoundError as e:
        module = str(e).split("'")[1]
        print(f"Installing missing module: {module}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", module])
