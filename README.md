# quotation-software

Software that makes pricing and quoting easier, built by a small **software
factory**: one Claude Code skill, eight subagents and a folder of markdown files.

## How the factory works

```
feature → spec-writer → builder → [security · ux · ui · code] → approver → merge
                           ▲                 │ any CHANGES                │ ESCALATE
                           └─────────────────┘ (max 2 rework rounds)      ▼
                                                                   needs-human
```

| Piece | Where |
|---|---|
| Orchestrator (the loop, edit this to change the factory) | `.claude/skills/factory/SKILL.md` |
| Agents, one file each | `.claude/agents/` |
| State that drives the dashboard | `factory/board.json` |
| Work queue | `factory/backlog.md` |
| Every job's spec, build notes, reviews and decision | `factory/jobs/<job-id>/` |

Agents talk only through files. Each writes one file; only the orchestrator
writes `board.json` and merges.

## Use it

In Claude Code, in this repo:

```
/factory next                        build the next backlog item
/factory Add a discount field        build a one-off feature
/factory approve 002-price-list      merge a job that needs a human
/factory rework 002-price-list "Round prices to 2 decimals"
```

Watch it run:

```
cd factory && python3 -m http.server 8000
# open http://localhost:8000/dashboard.html
```
