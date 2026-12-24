"""Rehearse one release. Pass a new directory to keep a copy for inspection."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from hour import Pipeline, read, snapshot, summarize


def run(root):
    p = Pipeline(root)
    try:
        p.load("first", read())
        print("Hold", p.gaps(), p.totals())
        patch = read("fix.jsonl")
        p.load("fix", patch)
        print("Retry", p.load("fix", patch))
        path = p.publish()
        rows = snapshot(path)
        if rows != p.rebuild() or summarize(rows) != (48, 4950):
            raise ValueError("release check failed")
        for meter in "AB":
            print(meter, summarize([r for r in rows if r[0] == meter]))
        print("Release", summarize(rows))
    finally:
        p.db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep", type=Path, help="A new directory for this run")
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir(parents=True, exist_ok=False)
        run(args.keep)
    else:
        with TemporaryDirectory() as folder:
            run(folder)
