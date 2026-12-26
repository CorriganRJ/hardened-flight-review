"""Initialize private storage, then replace PID 1 with Flight Review."""
import os
import re
import subprocess
import sys

os.umask(0o077)
origin = os.environ.get("DOMAIN", "localhost:5006")
if not re.fullmatch(r"[A-Za-z0-9.-]+(:[0-9]{1,5})?", origin):
    sys.exit("DOMAIN must be a hostname with optional port")
protocol = os.environ.setdefault("FLIGHT_REVIEW_PROTOCOL", "http")
if protocol not in ("http", "https"):
    sys.exit("FLIGHT_REVIEW_PROTOCOL must be http or https")
os.environ["FLIGHT_REVIEW_DOMAIN"] = origin
os.environ.setdefault("FLIGHT_REVIEW_LOG_TIMEOUT", "60")
subprocess.run([sys.executable, "setup_db.py"], check=True)
os.execl(sys.executable, sys.executable, "serve.py", "--address=0.0.0.0",
         "--port=5006", "--allow-websocket-origin=" + origin)
