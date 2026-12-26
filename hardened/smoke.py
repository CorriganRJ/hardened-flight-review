"""Exercise a fresh local instance with a pinned public test fixture."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

SAMPLE = "81952e6059bc095717e7911c010e07f85749d6b04d332a5ffc51575a3fd0a558"
port = int(sys.argv[1])
base = f"http://localhost:{port}"
fixture = Path(sys.argv[2]).resolve()


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def get(path):
    with urlopen(base + path, timeout=120) as response:
        check(response.url.startswith(base + "/"), "unexpected redirect")
        return response.read()


check(hashlib.sha256(fixture.read_bytes()).hexdigest() == SAMPLE, "wrong fixture")
for route, expected in [("/", b"Upload a Log File"), ("/browse", b"Browse public Log Files"),
                        ("/stats", b"Bokeh.embed")]:
    check(expected in get(route), route)
result = subprocess.check_output([
    "curl", "--fail", "--silent", "--show-error", "--max-time", "120",
    "-F", f"filearg=@{fixture}", "-F", "description=Smoke test",
    "-F", "source=CI", "-F", "email=", "-F", "redirect=false", base + "/upload"
])
plot = json.loads(result)["url"]
check(re.fullmatch(r"/plot_app\?log=[0-9a-f-]{36}", plot), "bad plot link")
check(b"Bokeh.embed" in get(plot), "plot embed")
check(get(plot.replace("/plot_app", "/download")) == fixture.read_bytes(), "round trip")
print("PASS", base + plot)
