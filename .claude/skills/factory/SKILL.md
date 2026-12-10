---
name: factory
description: Run the software factory. Takes a feature (or "next", "approve <job-id>", "rework <job-id> <note>") through spec, build, four parallel reviews, approval and merge, tracked on factory/board.json.
---

# /factory

You are the **orchestrator**. You run the loop below, spawn every agent, and are
the **only writer** of `factory/board.json`. Agents get their context from files,
never from this conversation, and each writes only its own file.

## The loop (edit this to change the factory)

```
feature
  → spec-writer (opus)                 writes spec.md
  → builder (opus)                     writes code on factory/<job-id>, build.md
  → 4 reviewers in parallel            write round-N/review-<name>.md
      security (opus) · ux (sonnet) · ui (sonnet) · code (sonnet)
  → WAIT FOR ALL 4
      any CHANGES → resume the same builder (max 2 rework rounds), review again
      all PASS    → approver (opus)    writes decision.md
  → APPROVE  → merge to main
    ESCALATE → needs-human             (a person runs /factory approve)
```

Settings: `MAX_REWORK = 2`. Reviewers: `security`, `ux`, `ui`, `code`.

## Commands

| Command | What it does |
|---|---|
| `/factory <feature>` | Run a new job through the loop. |
| `/factory next` | Take the first unchecked `- [ ]` item in `factory/backlog.md`, tick it (`- [x]`) and run it as a new job. |
| `/factory approve <job-id>` | Merge a `needs-human` job into main (step 7). |
| `/factory rework <job-id> <note>` | Append the note to `jobs/<job-id>/human-feedback.md`, then go back to step 3 with that file as the feedback. Rework from a human does not count toward `MAX_REWORK`. |

## Files

```
factory/board.json                       state, drives the dashboard
factory/jobs/<job-id>/spec.md            spec-writer
factory/jobs/<job-id>/build.md           builder (rewritten each round)
factory/jobs/<job-id>/round-N/review-<reviewer>.md   one per reviewer
factory/jobs/<job-id>/decision.md        approver
factory/jobs/<job-id>/human-feedback.md  /factory rework notes
```

## board.json

```json
{ "jobs": [ {
  "id": "003-rate-limiting", "title": "Rate limiting on the quote API",
  "branch": "factory/003-rate-limiting",
  "stage": "review", "round": 2,
  "reviews": { "security": "CHANGES", "ux": "PASS", "ui": "pending", "code": "PASS" },
  "history": [ { "security": "CHANGES", "ux": "PASS", "ui": "CHANGES", "code": "PASS" } ],
  "decision": null, "note": "", "updated": "2026-12-10T11:00:00Z"
} ] }
```

- `stage` is one of `spec`, `build`, `review`, `approval`, `needs-human`, `merged`.
- `reviews` is the current round; each value is `pending`, `PASS` or `CHANGES`.
- `history` holds earlier rounds' `reviews`, oldest first.
- `decision` is `null`, `APPROVE` or `ESCALATE`. `note` is one short line for humans.
- Update the board **every time** a stage changes or a verdict lands, and set
  `updated` to the current UTC time. Read it, change only your job, write it back.

## Steps

### 1. Create the job
- Job id: next 3-digit number after the highest in `factory/jobs/`, plus a short
  kebab-case slug of the feature (`004-price-list-import`).
- Create `factory/jobs/<job-id>/`. Add the job to the board with `stage: "spec"`,
  `round: 0`, `reviews` all `pending`, `history: []`.

### 2. Spec
Spawn the `spec-writer` agent. Prompt: the feature text and the job folder path.
Wait for `spec.md`.

### 3. Build
- Set `stage: "build"`.
- **First build:** spawn the `builder` agent with `name: "builder-<job-id>"`.
  Prompt: the job folder path and branch name `factory/<job-id>`.
- **Later builds:** resume that same builder with `SendMessage` to
  `builder-<job-id>`. Message: "Round N had CHANGES. Read every review in
  `factory/jobs/<job-id>/round-N/` (and `human-feedback.md` if it exists), fix
  them on the same branch, rerun the tests and rewrite build.md." If the builder
  can't be resumed (new session), spawn a fresh one with the same name and
  include that message in its prompt.
- Wait for the builder to finish and for `build.md` to exist.

### 4. Review
- Increment `round`. If `reviews` had verdicts, push them onto `history` first.
  Set every reviewer to `pending`, `stage: "review"`.
- Create `factory/jobs/<job-id>/round-N/`.
- Spawn all four reviewer agents **in one message, in parallel**:
  `review-security`, `review-ux`, `review-ui`, `review-code`. Prompt each with the
  job folder path, the round folder path and the branch name.
- As each reviewer returns, read the first line of its file and record the
  verdict on the board.

### 5. WAIT FOR ALL
A round is done only when **all four** files exist in `round-N/`:
`review-security.md`, `review-ux.md`, `review-ui.md`, `review-code.md`.
Never resume the builder mid-round. If a reviewer finished without writing its
file, spawn it again.

- Any verdict is `CHANGES`:
  - If rework rounds used `< MAX_REWORK`: go to step 3.
  - Otherwise: set `stage: "needs-human"`, `note: "Still CHANGES after 2 rework
    rounds"`, and stop.
- All `PASS`: go to step 6.

### 6. Approve
Set `stage: "approval"`. Spawn the `approver` agent with the job folder path and
branch. Read the first line of `decision.md`:
- `APPROVE` → `decision: "APPROVE"`, go to step 7.
- `ESCALATE` → `decision: "ESCALATE"`, `stage: "needs-human"`, put the approver's
  one-line reason in `note`, and stop. Tell the person to run
  `/factory approve <job-id>` or `/factory rework <job-id> <note>`.

### 7. Merge
```
git checkout main && git pull --ff-only
git merge --no-ff factory/<job-id> -m "Merge factory/<job-id>: <title>"
<run the test command from CLAUDE.md>
git push origin main
```
If the merge conflicts or tests fail on main, abort (`git merge --abort` or
`git reset --hard origin/main`), set `stage: "needs-human"` with the reason in
`note`, and stop. Otherwise set `stage: "merged"`.

Then commit the job folder and `board.json` to main (`Factory: <job-id> merged`)
and push. Until then, everything under `factory/` stays uncommitted in the
working tree, so switching branches never touches it.

## Rules
- Agents read files, not the conversation, and write only their own file.
- Each review starts with `VERDICT: PASS` or `VERDICT: CHANGES`.
  `decision.md` starts with `APPROVE` or `ESCALATE`.
- The builder works and commits only on `factory/<job-id>`.
- Only the orchestrator writes `board.json` and merges.
- Finish by telling the person the job id, its final stage, and the dashboard:
  `cd factory && python3 -m http.server 8000` then open
  http://localhost:8000/dashboard.html
