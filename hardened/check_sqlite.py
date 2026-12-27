"""Run inside the final image with python -B - to verify the shipped library."""
from pathlib import Path
import sqlite3
import tempfile

SOURCE = "c63252be05c68d554991a6c822b67595ea358916c16f2c27d1c611000e56a985"
VERSION = "3.55.0-1+flightreview2"


def require(value, expected):
    if value != expected:
        raise RuntimeError(f"expected {expected!r}, got {value!r}")


status = Path("/var/lib/dpkg/status").read_text().split("\n\n")
records = [entry for entry in status if entry.startswith("Package: libsqlite3-0\n")]
require(len(records), 1)
for entry in (records[0], Path("/var/lib/dpkg/status.d/libsqlite3-0").read_text()):
    require(f"Version: {VERSION}" in entry.splitlines(), True)
require(sqlite3.sqlite_version, "3.55.0")
with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "check.sqlite"
    first = sqlite3.connect(db)
    require(first.execute("SELECT sqlite_source_id()").fetchone()[0].split()[-1], SOURCE)
    require(first.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
    require(first.execute("SELECT sqlite_compileoption_used('ENABLE_FTS5')").fetchone(), (0,))
    require(first.execute("SELECT name FROM pragma_module_list WHERE name='fts5'").fetchall(), [])
    try:
        first.execute("CREATE VIRTUAL TABLE probe USING fts5(description)")
    except sqlite3.OperationalError as exc:
        require(str(exc), "no such module: fts5")
    else:
        raise RuntimeError("FTS5 should be absent")
    first.execute("CREATE TABLE logs(description TEXT)")
    first.execute("INSERT INTO logs VALUES (?)", ("PX4 quadrotor",))
    first.commit()
    second = sqlite3.connect(db)
    require(second.execute("SELECT count(*) FROM logs WHERE description LIKE '%quadrotor%'").fetchone(), (1,))
    require(second.execute("PRAGMA integrity_check").fetchone(), ("ok",))
    second.close()
    first.close()
print("PASS", sqlite3.sqlite_version, SOURCE, "package metadata, WAL, no FTS5, integrity")
