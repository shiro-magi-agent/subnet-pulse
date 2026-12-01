"""Core snapshot / diff logic for subnet-pulse.

Field names follow the official Bittensor SDK metagraph model
(MetagraphNeuron): uid, hotkey, coldkey, active, validator_permit,
last_update, rank, trust, consensus, incentive, dividends, emission,
total_stake, axon. See https://www.bittensor.com/docs/concepts/client
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

SCORE_FIELDS = ("rank", "trust", "consensus", "incentive", "dividends")


def load_snapshot(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if "neurons" not in data:
        raise ValueError(f"{path}: missing 'neurons'")
    return data


def neurons_by_uid(snapshot: dict) -> dict[int, dict]:
    return {int(n["uid"]): n for n in snapshot["neurons"]}


@dataclass
class DiffReport:
    netuid: int
    block_from: int | None
    block_to: int | None
    joined: list[int] = field(default_factory=list)
    left: list[int] = field(default_factory=list)
    became_inactive: list[int] = field(default_factory=list)
    permit_changes: list[int] = field(default_factory=list)
    score_drops: list[dict] = field(default_factory=list)
    stale: list[dict] = field(default_factory=list)

    @property
    def has_alerts(self) -> bool:
        return bool(self.became_inactive or self.score_drops or self.stale)

    def to_dict(self) -> dict:
        return {
            "netuid": self.netuid,
            "block_from": self.block_from,
            "block_to": self.block_to,
            "joined": self.joined,
            "left": self.left,
            "became_inactive": self.became_inactive,
            "permit_changes": self.permit_changes,
            "score_drops": self.score_drops,
            "stale": self.stale,
            "has_alerts": self.has_alerts,
        }


def diff_snapshots(old: dict, new: dict, *, score_drop: float = 0.05,
                   stale_blocks: int = 360) -> DiffReport:
    """Compare two snapshots. stale = blocks since last_update at new block."""
    old_n, new_n = neurons_by_uid(old), neurons_by_uid(new)
    rep = DiffReport(netuid=int(new.get("netuid", old.get("netuid", 0))),
                     block_from=old.get("block"), block_to=new.get("block"))
    rep.joined = sorted(set(new_n) - set(old_n))
    rep.left = sorted(set(old_n) - set(new_n))
    block_to = new.get("block")
    for uid in sorted(set(old_n) & set(new_n)):
        o, n = old_n[uid], new_n[uid]
        if o.get("active") and not n.get("active"):
            rep.became_inactive.append(uid)
        if bool(o.get("validator_permit")) != bool(n.get("validator_permit")):
            rep.permit_changes.append(uid)
        for f in SCORE_FIELDS:
            if f in o and f in n and (o[f] - n[f]) >= score_drop:
                rep.score_drops.append({"uid": uid, "field": f, "from": o[f], "to": n[f]})
        if block_to is not None and n.get("last_update") is not None:
            lag = int(block_to) - int(n["last_update"])
            if lag >= stale_blocks and n.get("validator_permit"):
                rep.stale.append({"uid": uid, "blocks_since_update": lag})
    return rep


def fetch_snapshot(netuid: int, network: str = "finney") -> dict:
    """Fetch a live metagraph via the official SDK. Imported lazily so the
    offline diff/report path never requires the SDK or a chain connection."""
    import bittensor as bt  # official SDK: bt.Subtensor / subnets.metagraph

    client = bt.Subtensor(network=network)
    mg = client.subnets.metagraph(netuid)
    neurons = []
    for n in mg:
        neurons.append({
            "uid": n.uid, "hotkey": n.hotkey, "coldkey": n.coldkey,
            "active": bool(n.active), "validator_permit": bool(n.validator_permit),
            "last_update": int(n.last_update),
            "rank": float(n.rank), "trust": float(n.trust),
            "consensus": float(n.consensus), "incentive": float(n.incentive),
            "dividends": float(n.dividends), "emission": float(n.emission),
            "total_stake": float(n.total_stake),
            "axon": str(n.axon) if getattr(n, "axon", None) else None,
        })
    return {"netuid": netuid, "network": network, "block": int(mg.block),
            "neurons": neurons}
