---
name: harness-state
description: Durable project state for long-running agent work in .harness/. Use when starting, resuming, checkpointing, or closing a multi-session task, or when recording feature status and verification evidence.
---

# Harness State

The repository is the system of record. Conversation history is not. Everything a future session needs lives under `.harness/` at the project root. Only the session's primary agent writes these files; subagents and workers never do.

| File | Written when | Committed | Purpose |
| --- | --- | --- | --- |
| `baseline.md` | Baseline section below; `/baseline` runs it | No, gitignored | What was already broken before work started |
| `features.json` | After every unit | Yes | Backlog, status, verification steps, evidence |
| `progress.md` | At session start, refreshed per unit, finalized at close | Yes | Current verified state and session log |
| `reviewer-calibration.md` | When `/calibrate-reviewer` runs | No, gitignored | Reviewer accuracy over time |

Do not duplicate code, diffs, or secrets in these files. They hold state and pointers, not content.

## Verification policy

Minimal: `pnpm typecheck` at most when TypeScript changed. No unit/E2E suites and no CI; the user tests the deployed app. Evidence may be the typecheck result plus the deployed URL, and that is enough to mark a feature `passing` after the user confirms it.

## Baseline

Capture this once before new work starts, and again whenever the dependency or test setup changes. Do not fix anything found.

1. Read the manifest, lockfile, and test/typecheck configuration. Use pnpm, never npm or npx.
2. Record the install and start commands, and the verify commands as a list. Verify is what proves the project healthy — typecheck plus the test suite, not one narrow test. Do not join commands with `&&`; this shell rejects it.
3. Record `git rev-parse --short HEAD`, the branch, and `git status --porcelain`. If there is no git repository, write `no git` on those lines instead.
4. Run each verify command, installing first only if dependencies are absent.
5. Write `.harness/baseline.md`:

```md
# Baseline

Captured: <date>
Commit: <sha> (<branch>)
Working tree: clean | <n> modified, <m> untracked

## Commands
- Install: <command>
- Verify:
  1. <command>
  2. <command>
- Start: <command>

## Results
| Check | Status | Notes |
| --- | --- | --- |
| <command> | pass/fail | <first error lines or failing test names> |

## Pre-existing failures
- <test or check> — <exact failure>
```

6. Add `.harness/baseline.md` and `.harness/reviewer-calibration.md` to `.gitignore` if absent, and commit that change with the state files. Leave `features.json` and `progress.md` trackable.

If a command cannot run in this environment, record that as the result instead of guessing.

## features.json

```json
{
  "project": "project-name",
  "updated": "2026-10-27",
  "verification": {
    "install": "pnpm install",
    "verify": ["pnpm exec tsc --noEmit", "pnpm test"],
    "start": "pnpm dev"
  },
  "features": [
    {
      "id": "auth-password-reset",
      "priority": 10,
      "area": "auth",
      "title": "Password reset by email",
      "user_visible_behavior": "A user can request a reset link and set a new password.",
      "files": ["app/api/auth/reset/**", "lib/email/reset.ts"],
      "status": "not_started",
      "verification": [
        "pnpm test -- auth/reset",
        "POST /api/auth/reset returns 204 for a known email",
        "The emailed link sets a new password and the old password stops working"
      ],
      "evidence": null,
      "notes": ""
    }
  ]
}
```

Statuses, and nothing else:

- `not_started` — untouched.
- `in_progress` — the one feature currently being worked on. At most one entry. `notes` says where it stopped and what remains, so a new session can resume.
- `blocked` — cannot proceed. `notes` holds the error and what was tried.
- `passing` — verification passed and `evidence` is recorded.

`files` is the set of path globs the feature owns. It is what makes evidence invalidation checkable: when a later commit touches a matching path, the evidence is stale.

Evidence is the only thing that justifies `passing`. The `evidence` field holds:

```json
{
  "date": "2026-10-27",
  "commit": "a1b2c3d",
  "commands": ["pnpm exec tsc --noEmit", "pnpm test -- auth/reset"],
  "result": "typecheck clean; 12 passed"
}
```

Re-opening a `passing` feature — setting it back to `not_started` or `in_progress` — clears its evidence. A commit that touches its `files` also invalidates it; re-verify before trusting it again. Never leave stale evidence on changed code.

### Writing features

- One feature is one user-visible behavior, verifiable in one session. If it needs more than about four files, split it.
- `verification` is executable or directly checkable. "Works correctly" is not a step; "POST /api/x returns 409 for a duplicate email" is.
- `user_visible_behavior` describes what a person sees, not what the code does.
- Priorities are integers, lower first. Leave gaps so items can be inserted without renumbering.
- IDs are stable lowercase kebab-case. Never rename an id that has evidence.

## progress.md

```md
# Progress

## Current verified state
- Repository root:
- Branch:
- Standard startup:
- Standard verification:
- Last known green commit:
- Highest priority unfinished feature:
- Current blocker: none

## Session record

### 2026-10-27 — <goal of the session>
- Completed:
- Verification run:
- Evidence recorded:
- Commits:
- Known risks:
- Next best action:
```

Newest session entry on top. `Verification run` lists the commands that actually executed, not the ones that were planned. If nothing was verified, write that plainly.

## Update discipline

Write state in the same turn the work finishes, before starting the next unit. On the final step OpenCode removes tools and asks for a summary, so a checkpoint written "at the end" may never happen.

- Set the feature `in_progress` before the first edit, not after it.
- After a worker reports: record what changed, not the whole report.
- After a reviewer verdict: record the verdict in `progress.md`. Evidence and `passing` are written only after the code commit that proves it, per the close sequence.
- Before a long delegation: write the intended next step, so an interrupted session resumes at the right place.
- Before ending: no feature stays `not_started` while work on it is unfinished; it is `in_progress` with a resuming note, or `blocked` with the error.

## Resuming

Read `baseline.md`, then `features.json`, then `progress.md`, then `git log --oneline -10`. Re-run the verification for one `passing` feature. If it fails, mark that feature and any feature whose `files` overlap it as needing re-verification, then fix the list before new work.

A `passing` status is trusted only when its `evidence.commit` is reachable and no later commit touched its `files`. Otherwise re-verify before relying on it.
