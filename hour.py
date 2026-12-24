"""The Missing Hour. One local writer, immutable inputs, daily releases."""
import csv
import json
import os
import re
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import duckdb

DAY = "2026-04-01"
NEXT = "2026-04-02"
FIELDS = ("meter", "stamp", "wh", "rev", "unit")
DATA = Path(__file__).parent / "inputs"
SCHEMA = [("meter", "VARCHAR"), ("stamp", "TIMESTAMP"),
          ("wh", "INTEGER"), ("rev", "INTEGER")]


def record(meter="A", hour=8, wh=100, rev=1, day=DAY):
    return dict(meter=meter, stamp=f"{day}T{hour:02}:00:00Z",
                wh=wh, rev=rev, unit="Wh")


def header(names):
    names = list(names)
    if len(set(names)) != len(names):
        raise ValueError("duplicate header")
    for field in FIELDS:
        if field not in names:
            raise ValueError("missing " + field)
    if set(names) - set(FIELDS) - {"site"}:
        raise ValueError("unknown field")


def read(name="first.csv"):
    path = DATA / name
    with path.open(encoding="utf8", newline="") as f:
        if path.suffix == ".csv":
            reader = csv.DictReader(f)
            header(reader.fieldnames or [])
            return list(reader)
        if path.suffix != ".jsonl":
            raise ValueError("unknown format")
        return [json.loads(line) for line in f]


def parse(row):
    if not isinstance(row, dict):
        raise ValueError("object required")
    header(row)
    if row["unit"] != "Wh":
        raise ValueError("unit")
    if row["meter"] not in ("A", "B"):
        raise ValueError("meter")
    stamp = row["stamp"]
    if not isinstance(stamp, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z", stamp):
        raise ValueError("timestamp")
    try:
        when = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValueError("timestamp") from None
    for key in ("wh", "rev"):
        value = row[key]
        if not re.fullmatch("[0-9]{1,10}", str(value)) or int(value) > 2147483647:
            raise ValueError(key)
    if int(row["rev"]) == 0:
        raise ValueError("rev")
    return row["meter"], when, int(row["wh"]), int(row["rev"])


def reason(row):
    try:
        parse(row)
        return "valid"
    except ValueError as error:
        return str(error)


def grid(day=DAY):
    start = datetime.fromisoformat(date.fromisoformat(day).isoformat())
    return [(m, start + timedelta(hours=h)) for m in "AB" for h in range(24)]


def audit(rows, day=DAY):
    wanted = set(grid(day))
    keys = [r[:2] for r in rows]
    return (len(wanted - set(keys)), len(set(keys) - wanted),
            len(keys) - len(set(keys)))


def summarize(rows):
    return len(rows), sum(row[2] for row in rows)


def snapshot(path):
    with duckdb.connect(config={"threads": 1}) as c:
        rel = c.read_parquet(str(path))
        if list(zip(rel.columns, map(str, rel.types))) != SCHEMA:
            raise ValueError("schema mismatch")
        return rel.order("meter, stamp").fetchall()


class Pipeline:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(exist_ok=True, parents=True)
        self.db = duckdb.connect(str(self.root / "meter.duckdb"), config={"threads": 1})
        self.sql = self.db.execute
        self.sql("""CREATE TABLE IF NOT EXISTS history(
            meter VARCHAR, stamp TIMESTAMP, wh INTEGER, rev INTEGER,
            delivery VARCHAR, line_no INTEGER, PRIMARY KEY(delivery,line_no))""")
        self.sql("CREATE TABLE IF NOT EXISTS ledger(delivery VARCHAR PRIMARY KEY, payload VARCHAR)")
        self.sql("CREATE TABLE IF NOT EXISTS attempts(delivery VARCHAR, outcome VARCHAR)")
        self.sql("""CREATE VIEW IF NOT EXISTS latest AS
            SELECT meter, stamp, wh, rev FROM history
            QUALIFY row_number() OVER (PARTITION BY meter, stamp
              ORDER BY rev DESC, delivery, line_no) = 1""")

    def query(self, sql, params=()):
        return self.sql(sql, params).fetchall()

    def load(self, delivery, rows, stop=None):
        rows = list(rows)
        if not delivery or not rows:
            raise ValueError("empty delivery")
        payload = json.dumps(rows, sort_keys=True, allow_nan=False)
        self.sql("INSERT INTO attempts VALUES (?, 'start')", [delivery])
        self.sql("BEGIN")
        try:
            old = self.query("SELECT payload FROM ledger WHERE delivery=?", [delivery])
            if old and old[0][0] != payload:
                raise ValueError("changed delivery")
            if not old:
                values = []
                for number, row in enumerate(rows, 1):
                    try:
                        values.append((*parse(row), delivery, number))
                    except ValueError as error:
                        raise ValueError(f"{delivery} row {number}: {error}") from error
                self.db.executemany("INSERT INTO history VALUES (?,?,?,?,?,?)", values)
                conflicts = self.query("""SELECT meter, stamp, rev FROM history
                    GROUP BY meter, stamp, rev HAVING min(wh) <> max(wh)
                    ORDER BY 1,2,3""")
                if conflicts:
                    raise ValueError("revision conflict " + str(conflicts[0]))
                if stop == "ledger":
                    raise RuntimeError("before ledger")
                self.sql("INSERT INTO ledger VALUES (?,?)", [delivery, payload])
            if stop == "commit":
                raise RuntimeError("before commit")
            self.sql("COMMIT")
        except Exception:
            self.sql("ROLLBACK")
            self.sql("INSERT INTO attempts VALUES (?, 'failed')", [delivery])
            raise
        result = "replay" if old else "accepted"
        self.sql("INSERT INTO attempts VALUES (?,?)", [delivery, result])
        if stop == "export":
            raise RuntimeError("after commit")
        return result

    def rows(self, day=DAY):
        return self.query("""SELECT * FROM latest WHERE CAST(stamp AS DATE)=?
                             ORDER BY meter, stamp""", [date.fromisoformat(day)])

    def totals(self, day=DAY):
        return summarize(self.rows(day))

    def gaps(self, day=DAY):
        self.sql("CREATE OR REPLACE TEMP TABLE expected(meter VARCHAR, stamp TIMESTAMP)")
        self.db.executemany("INSERT INTO expected VALUES (?,?)", grid(day))
        return self.query("""SELECT meter, hour(stamp) FROM expected
            ANTI JOIN latest USING(meter, stamp) ORDER BY 1,2""")

    def stage(self, day=DAY):
        expected = self.rows(day)
        if audit(expected, day) != (0, 0, 0):
            raise ValueError("incomplete day")
        folder = self.root / date.fromisoformat(day).isoformat() / uuid4().hex
        folder.mkdir(parents=True)
        path = folder / "facts.parquet"
        self.db.sql("""SELECT * FROM latest WHERE CAST(stamp AS DATE)=?
                    ORDER BY meter, stamp""", params=[date.fromisoformat(day)]).write_parquet(str(path))
        if snapshot(path) != expected:
            raise ValueError("round trip")
        return path

    def active(self, day=DAY):
        pointer = self.root / date.fromisoformat(day).isoformat() / "active.json"
        if not pointer.exists():
            return None
        version = json.loads(pointer.read_text())["version"]
        if not re.fullmatch("[0-9a-f]{32}", version):
            raise ValueError("version")
        return pointer.parent / version / "facts.parquet"

    def publish(self, day=DAY, stop=None):
        current = self.active(day)
        if current and snapshot(current) == self.rows(day) and not any(audit(self.rows(day), day)):
            return current
        path = self.stage(day)
        if stop == "switch":
            raise RuntimeError("before switch")
        pointer = path.parent.parent / "active.json"
        pending = pointer.with_suffix(".tmp")
        pending.write_text(json.dumps({"version": path.parent.name}))
        os.replace(pending, pointer)
        if stop == "after":
            raise RuntimeError("after switch")
        return path

    def rebuild(self, day=DAY):
        with lab() as other:
            for name, body in self.query("SELECT * FROM ledger ORDER BY delivery"):
                rows = [r for r in json.loads(body) if r["stamp"][:10] == day]
                if rows:
                    other.load(name, rows)
            return other.rows(day)


@contextmanager
def lab(stage="empty"):
    with TemporaryDirectory() as tmp:
        p = Pipeline(tmp)
        try:
            if stage not in ("empty", "first", "fixed", "both"):
                raise ValueError(stage)
            if stage != "empty":
                p.load("first", read())
            if stage in ("fixed", "both"):
                p.load("fix", read("fix.jsonl"))
            if stage == "both":
                p.load("next", [record(m, h, day=NEXT) for m in "AB" for h in range(24)])
            yield p
        finally:
            p.db.close()
