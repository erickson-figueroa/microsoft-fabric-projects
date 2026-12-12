"""Clean the point of sale activation event files before they reach Fabric.

The internal sales system writes one text file per batch of SIM card activations. Each event is a block of lines with
a header, key/value pairs and a closing marker, mixed with noise (empty lines, repeated headers, debug lines). This
script turns those files into one flat CSV per input file, with one row per activation and validated coordinates, so
the pipeline can load it into staging and join it to sales by seller and point of sale.

The field names used here are generic. The real file layout belongs to the client and is not published.

Usage:
    python activation_events_cleaner.py --input samples/ --output out/
"""
from __future__ import annotations

import argparse
import csv
import logging
import re
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path

log = logging.getLogger("activation_events")

START = re.compile(r"^#{3}\s*EVENT\s+(?P<event_id>\w+)\s*#{3}$")
END = re.compile(r"^#{3}\s*END\s*#{3}$")
PAIR = re.compile(r"^\s*(?P<key>[A-Z_]+)\s*[:=]\s*(?P<value>.*?)\s*$")

# Bounding box of the country where the points of sale operate (rough, inclusive). Anything outside is rejected.
LAT_RANGE = (17.3, 20.1)
LON_RANGE = (-72.1, -68.2)
DATE_FORMATS = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%Y%m%d%H%M%S")


@dataclass
class Activation:
    event_id: str
    activated_at: str
    seller_id: str
    point_of_sale_id: str
    sim_serial: str
    activation_type: str
    latitude: float | None
    longitude: float | None
    source_file: str


def parse_date(value: str) -> str | None:
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    return None


def parse_coordinate(value: str, low: float, high: float) -> float | None:
    try:
        number = float(value.replace(",", ".").strip())
    except ValueError:
        return None
    return round(number, 6) if low <= number <= high else None


def blocks(lines):
    """Yield (event_id, {key: value}) for every complete event block. Broken blocks are skipped."""
    current_id, values = None, {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if m := START.match(line):
            if current_id:
                log.warning("event %s has no END marker, skipped", current_id)
            current_id, values = m["event_id"], {}
        elif END.match(line):
            if current_id:
                yield current_id, values
            current_id, values = None, {}
        elif current_id and (m := PAIR.match(line)):
            values[m["key"]] = m["value"]


def to_activation(event_id: str, v: dict, source_file: str) -> Activation | None:
    activated_at = parse_date(v.get("ACT_DATE", ""))
    seller, pos, sim = v.get("SELLER", "").strip(), v.get("POS_CODE", "").strip(), v.get("SIM", "").strip()
    if not (activated_at and seller and pos and sim):
        return None
    return Activation(
        event_id=event_id,
        activated_at=activated_at,
        seller_id=seller,
        point_of_sale_id=pos.zfill(6),
        sim_serial=re.sub(r"\D", "", sim),
        activation_type=v.get("TYPE", "UNKNOWN").strip().upper() or "UNKNOWN",
        latitude=parse_coordinate(v.get("LAT", ""), *LAT_RANGE),
        longitude=parse_coordinate(v.get("LON", ""), *LON_RANGE),
        source_file=source_file,
    )


def clean_file(path: Path, output_dir: Path) -> dict:
    seen, rows, rejected = set(), [], 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        for event_id, values in blocks(fh):
            act = to_activation(event_id, values, path.name)
            if act is None:
                rejected += 1
                continue
            key = (act.sim_serial, act.activated_at)
            if key in seen:
                continue
            seen.add(key)
            rows.append(act)
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / f"{path.stem}.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([f.name for f in fields(Activation)])
        for r in rows:
            writer.writerow([getattr(r, f.name) if getattr(r, f.name) is not None else "" for f in fields(Activation)])
    no_coords = sum(1 for r in rows if r.latitude is None or r.longitude is None)
    return {"file": path.name, "rows": len(rows), "rejected": rejected, "without_coordinates": no_coords}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    files = sorted(a.input.glob("*.txt")) if a.input.is_dir() else [a.input]
    for f in files:
        log.info("%s", clean_file(f, a.output))


if __name__ == "__main__":
    main()
