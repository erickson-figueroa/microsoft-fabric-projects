"""Pre-clean the weekly CSV and TXT extracts before they are uploaded to Fabric.

The source systems send full extracts with many columns the reports never use, duplicated rows and blank lines. Removing
them before the upload is the cheapest place to do it: less data stored in OneLake, less data copied by the pipeline and
less work for the SQL procedures. A column list per source (columns.json) says what to keep; the real lists are client
specific and not published.

Usage:
    python precleaner.py --input raw/RecargaPrepago --output clean/RecargaPrepago
        --columns columns.json --source RecargaPrepago
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import logging
from pathlib import Path

log = logging.getLogger("precleaner")
csv.field_size_limit(10_000_000)


def sniff(path: Path) -> str:
    with path.open(encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(64_000)
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;|\t").delimiter
    except csv.Error:
        return ","


def clean(path: Path, out_dir: Path, keep: list[str]) -> dict:
    delimiter = sniff(path)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{path.stem}.csv.gz"
    seen, read, written = set(), 0, 0
    with path.open(encoding="utf-8-sig", errors="replace", newline="") as src, \
            gzip.open(target, "wt", encoding="utf-8", newline="") as dst:
        reader = csv.DictReader(src, delimiter=delimiter)
        header = [c.strip() for c in reader.fieldnames or []]
        reader.fieldnames = header
        columns = [c for c in keep if c in header] or header
        missing = sorted(set(keep) - set(header))
        if missing:
            log.warning("%s: expected columns not found: %s", path.name, ", ".join(missing))
        writer = csv.writer(dst)
        writer.writerow(columns)
        for row in reader:
            read += 1
            values = tuple((row.get(c) or "").strip() for c in columns)
            if not any(values) or values in seen:
                continue
            seen.add(values)
            writer.writerow(values)
            written += 1
    saved = 1 - target.stat().st_size / max(path.stat().st_size, 1)
    return {"file": path.name, "rows_in": read, "rows_out": written, "size_saved": f"{saved:.0%}"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--columns", type=Path, required=True)
    ap.add_argument("--source", required=True)
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    keep = json.loads(a.columns.read_text(encoding="utf-8")).get(a.source, [])
    for f in sorted(p for p in a.input.iterdir() if p.suffix.lower() in {".csv", ".txt"}):
        log.info("%s", clean(f, a.output, keep))


if __name__ == "__main__":
    main()
