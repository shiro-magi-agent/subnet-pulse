"""subnet-pulse CLI: snapshot / diff / report (read-only, no keys)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import diff_snapshots, fetch_snapshot, load_snapshot


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="subnet-pulse")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("snapshot", help="fetch a live metagraph snapshot (official SDK)")
    s.add_argument("--netuid", type=int, required=True)
    s.add_argument("--network", default="finney")
    s.add_argument("--out", required=True)

    d = sub.add_parser("diff", help="diff two snapshot JSON files")
    d.add_argument("old")
    d.add_argument("new")
    d.add_argument("--score-drop", type=float, default=0.05)
    d.add_argument("--stale-blocks", type=int, default=360)
    d.add_argument("--json", action="store_true", help="emit JSON instead of text")

    args = p.parse_args(argv)

    if args.cmd == "snapshot":
        snap = fetch_snapshot(args.netuid, args.network)
        Path(args.out).write_text(json.dumps(snap, indent=2), encoding="utf-8")
        print(f"saved netuid={snap['netuid']} block={snap['block']} "
              f"neurons={len(snap['neurons'])} -> {args.out}")
        return 0

    if args.cmd == "diff":
        rep = diff_snapshots(load_snapshot(args.old), load_snapshot(args.new),
                             score_drop=args.score_drop, stale_blocks=args.stale_blocks)
        if args.json:
            print(json.dumps(rep.to_dict(), indent=2))
        else:
            print(f"netuid {rep.netuid}: block {rep.block_from} -> {rep.block_to}")
            print(f"joined={rep.joined} left={rep.left}")
            print(f"became_inactive={rep.became_inactive} permit_changes={rep.permit_changes}")
            print(f"score_drops={rep.score_drops}")
            print(f"stale_validators={rep.stale}")
            print("ALERTS" if rep.has_alerts else "OK")
        return 1 if rep.has_alerts else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
