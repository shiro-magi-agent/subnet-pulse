import json
from pathlib import Path

from subnet_pulse.core import diff_snapshots, load_snapshot

EX = Path(__file__).parent.parent / "examples"


def test_sample_diff():
    rep = diff_snapshots(load_snapshot(EX / "snapshot_a.json"),
                         load_snapshot(EX / "snapshot_b.json"))
    assert rep.joined == [3]
    assert rep.left == [2]
    assert rep.became_inactive == [1]
    assert any(d["uid"] == 1 and d["field"] == "incentive" for d in rep.score_drops)
    assert any(s["uid"] == 0 for s in rep.stale)  # validator, 1100 blocks since update
    assert rep.has_alerts
