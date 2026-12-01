# subnet-pulse — Checkpoint #1 Proposal

- Hackathon: 2026 Bittensor Global Hackathon (HackQuest)
- Track: Bittensor Developer Tools & Infrastructure
- Repository: https://github.com/shiro-magi-agent/subnet-pulse

## Proposed solution

subnet-pulse is a lightweight, read-only monitoring CLI for Bittensor subnet
operators, validators and miners. It snapshots a subnet's metagraph, diffs it
against the previous snapshot, and reports: joined / left UIDs, neurons that
became inactive, validator-permit changes, score drops (rank, trust,
consensus, incentive, dividends) and validators whose `last_update` has gone
stale. It exits with code 1 when alerts are found, so it drops straight into
cron or CI. No wallet, no private keys, read-only.

Problem: today the practical check is a one-off `btcli subnet metagraph`
display — there is no built-in history, diff or alerting, so small subnet
teams notice a stalled validator or a miner going inactive only after
dividends / incentive have already been lost.

## Technical architecture

Three small commands, standard library only for the offline path:

1. `snapshot` — fetch the metagraph via the official SDK and normalize it to
   a JSON snapshot (netuid, block, per-neuron fields).
2. `diff` — compare two snapshots by UID; compute joins/leaves, active and
   permit changes, per-field score drops (configurable threshold) and
   stale-validator lag in blocks.
3. Report — human-readable text or `--json`; exit code reflects alerts.

Bundled synthetic sample snapshots (official field names, not real chain
data) make the whole diff/report path reproducible offline for review and CI.

## Bittensor integration plan

Only documented, official APIs are used, per
[The client — Bittensor Docs](https://www.bittensor.com/docs/concepts/client):

- `bt.Subtensor(network=...)` client; typed read
  `client.subnets.metagraph(netuid)` returns the metagraph as one object.
- Each `MetagraphNeuron` provides `uid`, `hotkey`, `coldkey`, `active`,
  `validator_permit`, `last_update`, `block_at_registration`, the 0..1
  normalized scores `rank`, `trust`, `consensus`, `incentive`, `dividends`,
  and `emission`, `alpha_stake`, `tao_stake`, `total_stake`, `axon`.
- Where needed, subnet-level fields (e.g. `tempo`) come from the same typed
  namespaces (`subnets`, `neurons`, `hyperparameters`, `weights`).

No undocumented endpoints, no invented mechanisms.

## Initial roadmap

| Period | Work |
|---|---|
| Dec 1–7, 2026 (Checkpoint #1) | This proposal, repo scaffold, working diff/report on sample data (done) |
| Dec 8–21 | Verify live finney/test reads; track SDK version differences (typed v11 metagraph); scheduled snapshot mode |
| Dec 22 – Jan 4 | More alert rules (incentive drops, stake concentration), HTML report, more tests |
| Jan 5–10, 2027 | Docs polish, demo video / walkthrough, final submission package |

Final submission will include: project description, open-source repo with
setup + technical docs, working prototype, demo video / walkthrough, and a
written summary with go-to-market (distribute via PyPI + GitHub releases to
small/mid subnet teams and independent validators/miners; keep it free and
open source, grow alert rules from user requests).
