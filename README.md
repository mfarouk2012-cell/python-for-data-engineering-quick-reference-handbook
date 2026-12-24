# Python for Data Engineering Quick Reference Handbook

*Illustrated Examples for Building and Testing Data Pipelines with DuckDB and Parquet*

Python Quick Reference Series · Volume 07 · Mohamed Farouk · Code Simplified Press

## The Missing Hour

Two meters. One UTC day. You receive 48 rows and still have a gap. Start with [the CSV](inputs/first.csv), [find the absent key](ch07/ex_07_02.py) and [apply a revision](ch10/ex_10_02.py). Then [interrupt publication](ch13/ex_13_02.py) and inspect what the next reader sees.

[Download the ZIP](https://github.com/mfarouk2012-cell/python-for-data-engineering-quick-reference-handbook/archive/refs/heads/main.zip) · [Page index and expected results](index.csv) · [Project code](hour.py) · [Tests](test_hour.py) · [License](LICENSE.md)

## Run from the extracted folder

Use CPython 3.12. Run commands from the folder containing hour.py. On Windows Command Prompt use py -3.12 for the first command and .venv\Scripts\activate.bat for the second. The reference environment is Linux, Python 3.12.16, DuckDB 2.0.1 and pytest 9.2.0. Installation requires access to the package index. Exercises use only local synthetic files.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m ch07.ex_07_02
python -m ch07.solve_07_02
python demo.py
python -m pytest -q
```

Read each path in index.csv as a module. Remove the .py suffix and change / to a dot. Try the exercise before opening its solve file. Multiline output is quoted in the CSV. Use a CSV reader. The test suite starts each of the 96 scripts in its own process.

| Part | Chapters | Follow the evidence |
|---|---|---|
| Define | [01](ch01) · [02](ch02) · [03](ch03) · [04](ch04) | File size, interval key, provenance and schema |
| Check | [05](ch05) · [06](ch06) · [07](ch07) · [08](ch08) | Zero, revision, anti join and fan-out |
| Load | [09](ch09) · [10](ch10) · [11](ch11) · [12](ch12) | Replay, late arrival, transaction and Parquet |
| Release | [13](ch13) · [14](ch14) · [15](ch15) · [16](ch16) | Active file, backfill, counterexamples and restart |

## Inspect a durable copy

Run python demo.py --keep run01 with a new directory name. An existing destination is refused. The default run uses a fresh temporary directory. The CSV has an exact duplicate of A at 08:00 and no B at 17:00. The two JSON lines add 150 Wh for B and revise A from 100 to 200 Wh. These are hourly increments. The released sum is 4,950 Wh across 48 slots. This independent reader works from the project root after the retained run.

```python
import json
from pathlib import Path
from hour import snapshot, summarize

day = Path("run01/2026-04-01")
version = json.loads((day / "active.json").read_text())["version"]
print(summarize(snapshot(day / version / "facts.parquet")))
```

## Boundaries

One trusted local writer manages synthetic files. A source record number excludes the header. Parsed rows are retained as canonical JSON in the ledger, with their order and types preserved. Store raw inputs separately. The input contract accepts whole nonnegative Wh and exact UTC hours with a Z suffix. Stored timestamps use UTC by convention. Reject conflicting equal revisions and investigate failed deliveries before releasing data. No automatic business approval is implied by passing a key check.

The local version switch assumes ordinary same-filesystem replacement semantics. A database transaction cannot roll back a file. The project retains old versions and abandoned candidates for inspection. It does not model device loss, simultaneous publishers, object storage or an external scheduler. The failure switches raise controlled exceptions. To rehearse recovery use python -m pytest -q -k "restart or visibility".

Copyright © 2026 Mohamed Farouk. For corrections, include the chapter, filename and minimal fictional input in a message to info@codesimplified.com.
