# subnet-pulse

Read-only monitoring CLI for Bittensor subnets: snapshot a subnet's metagraph,
diff it against the previous snapshot, and surface what changed — joined/left
UIDs, neurons that went inactive, validator-permit changes, score drops
(rank / trust / consensus / incentive / dividends), and validators whose
`last_update` has gone stale. Exits with code 1 when alerts are found, so it
drops straight into cron or CI. **No wallet, no keys, read-only.**

Built for the **2026 Bittensor Global Hackathon** (HackQuest),
*Developer Tools & Infrastructure* track. Full proposal: see `PROPOSAL.md`
in the project workspace / hackathon submission.

## How it works (official APIs only)

Data comes from the official Bittensor Python SDK, as documented in
[The client — Bittensor Docs](https://www.bittensor.com/docs/concepts/client):

- `bt.Subtensor(network=...)` and the typed read `client.subnets.metagraph(netuid)`
  return the whole subnet metagraph as one object.
- Each `MetagraphNeuron` carries `uid`, `hotkey`, `coldkey`, `active`,
  `validator_permit`, `last_update`, `block_at_registration`, the 0..1-normalized
  scores `rank`, `trust`, `consensus`, `incentive`, `dividends`, plus
  `emission`, `alpha_stake`, `tao_stake`, `total_stake`, and `axon`.

`subnet-pulse` normalizes that into a JSON snapshot, then diffs snapshots
by UID. No undocumented endpoints are used.

## Setup

```bash
pip install -e .            # offline diff/report only
pip install -e ".[live]"    # + official bittensor SDK for live snapshots
```

## Usage

```bash
# Live snapshot (requires the SDK and chain access)
subnet-pulse snapshot --netuid 1 --network finney --out snap1.json

# Offline demo / CI: diff the bundled synthetic sample snapshots
PYTHONPATH=src python -m subnet_pulse.cli diff examples/snapshot_a.json examples/snapshot_b.json
# -> joined=[3] left=[2], uid 1 became inactive, uid 1 incentive 0.3 -> 0.1,
#    validator uid 0 stale (1100 blocks since last_update); exit code 1 (ALERTS)

subnet-pulse diff snap1.json snap2.json --json   # machine-readable report
pytest                                            # run tests
```

The sample snapshots in `examples/` are **synthetic data** using the official
field names — they are not real chain data.

## Roadmap to final submission (Jan 11–13, 2027)

Live-chain verification across SDK versions, scheduled snapshot mode,
stake-concentration alerts, HTML report, demo video / walkthrough.

## License

MIT
