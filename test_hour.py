import csv
from pathlib import Path
import random
import subprocess
import sys

import pytest

from hour import (DAY, NEXT, Pipeline, audit, grid, header, lab,
                  parse, read, reason, record, snapshot, summarize)

ROOT = Path(__file__).parent
with (ROOT / "index.csv").open(newline="", encoding="utf8") as f:
    cases = list(csv.DictReader(f))


@pytest.mark.parametrize("row", cases, ids=lambda x: x["example"])
@pytest.mark.parametrize("script,key", [("example","expected"), ("solution","answer")])
def test_transcript(row, script, key):
    module = row[script][:-3].replace("/", ".")
    out = subprocess.check_output([sys.executable, "-m", module], cwd=ROOT,
                                  text=True, timeout=40)
    assert out.strip() == row[key]


def test_delivery():
    assert len(cases) == 48
    assert [int(x["page"]) for x in cases] == [n for n in range(9,73) if n%4]
    rows = read()
    assert rows[8] == rows[47] and rows[0]["site"] == "007"
    assert sum(int(r["wh"]) for r in rows) == 4800
    with lab("first") as p:
        assert p.gaps() == [("B", 17)]
        assert p.totals() == (47, 4700)
        with pytest.raises(ValueError, match="incomplete"):
            p.publish()
        assert p.active() is None
        a, b = read("fix.jsonl")
        p.load("late", [a])
        assert p.totals() == (48, 4850)
        p.load("correction", [b])
        assert p.totals() == (48, 4950)
        for m, t, w, rev in snapshot(p.publish()):
            expected = {("B",17):(150,1), ("A",8):(200,2)}
            assert (w, rev) == expected.get((m,t.hour),(100,1))


@pytest.mark.parametrize("field,value", [
    ("wh",None), ("wh",""), ("wh",True), ("wh",1.2), ("wh",-1),
    ("wh",2147483648), ("rev",0), ("rev","a"), ("unit","kWh"),
    ("meter","C"), ("stamp","2026-04-31T08:00:00Z"),
    ("stamp","2026-04-01T08:01:00Z"), ("stamp","2026-04-01T08:00:00"),
    ("stamp","2026-04-01T24:00:00Z")])
def test_invalid(field,value):
    assert reason(dict(record(), **{field:value})) != "valid"


def test_contract():
    assert parse(record(wh=0))[2] == 0
    assert set(grid()).isdisjoint(grid(NEXT))
    header(reversed(record()))
    for bad in [list(record())+["wh"], ["wh"], list(record())+["new"]]:
        with pytest.raises(ValueError):
            header(bad)


def test_refuse_partial():
    with lab("first") as p:
        batch = read("fix.jsonl")
        del batch[1]["unit"]
        with pytest.raises(ValueError,match="row 2"):
            p.load("fix", batch)
        assert p.totals() == (47,4700)
        assert p.query("SELECT count(*) FROM ledger") == [(1,)]


def test_invalid_replay():
    with lab("fixed") as p:
        assert p.load("first",read()) == "replay"
        with pytest.raises(ValueError, match="changed delivery"):
            p.load("first",read()[::-1])
        with pytest.raises(ValueError, match="revision conflict"):
            p.load("bad",[record(wh=80)])
        assert p.query("SELECT count(*) FROM history") == [(50,)]
        assert p.totals() == (48,4950)


@pytest.mark.parametrize("seed", range(6))
def test_order(seed):
    batch = read() + read("fix.jsonl")
    random.Random(seed).shuffle(batch)
    with lab("fixed") as ref, lab() as fresh:
        fresh.load("all",batch)
        assert fresh.rows() == ref.rows()


@pytest.mark.parametrize("stage", ["ledger","commit","export"])
def test_restart(tmp_path,stage):
    p = Pipeline(tmp_path)
    p.load("first",read())
    with pytest.raises(RuntimeError):
        p.load("fix",read("fix.jsonl"),stage)
    p.db.close()
    q = Pipeline(tmp_path)
    try:
        committed = stage == "export"
        assert q.totals() == ((48,4950) if committed else (47,4700))
        assert q.query("SELECT count(*) FROM ledger") == [(1+int(committed),)]
        assert q.active() is None
        assert q.load("fix",read("fix.jsonl")) == ("replay" if committed else "accepted")
        assert summarize(snapshot(q.publish())) == (48,4950)
    finally:
        q.db.close()


@pytest.mark.parametrize("stage", ["switch","after"])
def test_visibility(stage):
    with lab("fixed") as p:
        old = p.publish()
        p.load("revision",[record(wh=250,rev=3)])
        with pytest.raises(RuntimeError):
            p.publish(stop=stage)
        assert (p.active()==old) == (stage=="switch")
        assert summarize(snapshot(old)) == (48,4950)
        path = p.publish()
        assert path == p.publish()
        assert summarize(snapshot(path)) == (48,5000)


def test_backfill():
    with lab("both") as p:
        neighbor = p.publish(NEXT)
        original = neighbor.read_bytes()
        p.load("new",[record(wh=250,rev=3)])
        assert p.rebuild() == p.rebuild() == snapshot(p.publish())
        assert p.active(NEXT)==neighbor and original == neighbor.read_bytes()
        assert snapshot(neighbor)==p.rebuild(NEXT)


def test_false_pass():
    with lab("fixed") as p:
        rows = p.rows()
        rows[1] = rows[0]
        assert audit(rows)==(1,0,1) and summarize(rows)==p.totals()
        rows = p.rows()
        for i,delta in enumerate([10,-10]):
            m,t,w,r=rows[i]
            rows[i]=(m,t,w+delta,r)
        assert audit(rows)==(0,0,0) and summarize(rows)==p.totals()
        assert rows != p.rows()


def test_wrong_schema(tmp_path):
    with lab("fixed") as p:
        bad = tmp_path/"wrong.parquet"
        p.db.sql("SELECT meter,stamp,wh::VARCHAR AS wh,rev FROM latest").write_parquet(str(bad))
        with pytest.raises(ValueError, match="schema mismatch"):
            snapshot(bad)


def test_demo(tmp_path):
    command=[sys.executable,"demo.py","--keep",str(tmp_path/"run")]
    assert "Release (48, 4950)" in subprocess.check_output(command,cwd=ROOT,text=True)
    assert subprocess.run(command,cwd=ROOT,capture_output=True).returncode!=0
