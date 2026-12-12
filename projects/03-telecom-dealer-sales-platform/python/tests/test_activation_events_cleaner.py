import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from activation_events_cleaner import clean_file  # noqa: E402

SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "activations_sample.txt"


def test_sample(tmp_path):
    stats = clean_file(SAMPLE, tmp_path)
    rows = list(csv.DictReader((tmp_path / "activations_sample.csv").open(encoding="utf-8")))
    # A1001, A1002 and A1003 are valid; the repeated A1002 is a duplicate; A1004 has a bad date; A1005 has no END.
    assert stats == {"file": SAMPLE.name, "rows": 3, "rejected": 1, "without_coordinates": 1}
    assert [r["event_id"] for r in rows] == ["A1001", "A1002", "A1003"]
    assert rows[0]["point_of_sale_id"] == "004512" and rows[0]["sim_serial"] == "8918000011112222"
    assert rows[1]["activated_at"] == "2025-04-07 09:40:11" and rows[1]["latitude"] == "18.4859"
    assert rows[2]["latitude"] == "" and rows[2]["activation_type"] == "UNKNOWN"
