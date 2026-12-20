"""Extract only the course, campus and registered class size from OSF version 1."""

import argparse
import csv
import io
import json
from pathlib import Path

from .prepare import COURSE, DATA, SITE, download, rows, verify_bytes

SIZE = "Class_Size"
DEST = DATA / "sizes.csv"


def extract(blob):
    info = json.loads((DATA / "source.json").read_text())["inputs"]["classes"]
    source = verify_bytes(blob, info["sha256"], "OSF course metadata")
    records = sorted(
        (int(r[SITE]), int(r[COURSE]), int(r[SIZE]))
        for r in rows(source, [SITE, COURSE, SIZE])
    )
    if len({c for _, c, _ in records}) != 38 or len(records) != 38:
        raise ValueError("invalid roster")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["site", "course", "class_size"])
    writer.writerows(records)
    return out.getvalue()


def size_map(classes, path=DEST):
    with path.open(newline="") as stream:
        data = list(csv.DictReader(stream))
    sizes = {(int(r["site"]), int(r["course"])): int(r["class_size"]) for r in data}
    if len(sizes) != len(data) or sizes.keys() != {(c.site, c.course) for c in classes}:
        raise ValueError("course mismatch")
    if any(sizes[c.site, c.course] < c.n for c in classes):
        raise ValueError("class smaller than participant count")
    return sizes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    info = json.loads((DATA / "source.json").read_text())["inputs"]["classes"]
    csv_text = extract(args.local.read_bytes() if args.local else download(info))
    if args.write:
        DEST.write_text(csv_text)
    elif DEST.read_text() != csv_text:
        raise SystemExit("unexpected class-size data")
    print("Verified 38 class sizes against OSF course metadata.")


if __name__ == "__main__":
    main()
