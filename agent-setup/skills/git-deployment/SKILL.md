---
name: git-deployment
description: "Git and Vercel deployment rules for project repositories: inspect changes, commit and push safely, deploy through GitHub, and handle repo/project setup."
---

# Git and Deployment

These rules apply to the target project repository, never to `~/.config/opencode` or another configuration directory.

## Before committing

- Inspect `git status` and the diff. Stage only the intended files; do not sweep unrelated changes into the commit with `git add -A`.
- Do not commit secrets, `.env` files, credentials, `node_modules`, build output, or generated artifacts the project does not track.
- Never mark an environment variable as sensitive/secret in Vercel or any deployment platform. Always store it as a plain config variable (`vercel env add NAME ENV --no-sensitive`, or `--type config`) so the value stays visible and editable. Never use `--sensitive`.
- If a hook or check fails, fix the cause. Do not bypass it with `--no-verify` unless the user explicitly asks.
- Do not force-push a shared branch.

## Commit and push

- Usually commit and push changes unless they are breaking or the user should test before production.
- Use a concise, human commit message written like a list of things added. Sacrifice grammar; avoid full sentences.
- Push to the current branch. Do not rewrite shared history.
- After pushing, verify the remote branch points at the new commit.

## Vercel

- Vercel deploys on push. GitHub is the deployment middleman.
- Never run `vercel --prod` directly.
- After a push, confirm a deployment was created and finished without errors. If no deployment appears, inspect the GitHub integration/webhook before retrying.
- If a GitHub repo or Vercel project does not exist and the user asks to push and deploy, create both through the CLI.

## Clean state after the push

- Confirm `git status --porcelain` is empty: no uncommitted edits, no untracked leftovers, no stray build output.
- Confirm local HEAD matches the remote tracking branch (`git rev-parse HEAD` vs `git rev-parse "@{u}"`, when an upstream exists) and the working branch is the intended one.
- Re-run the project's verification commands after committing; the post-commit run is the gate.
- If `.harness/features.json` exists, confirm no feature is left `in_progress` without a resuming note and every `passing` entry has recorded evidence.
- Do not edit `.harness/features.json` to satisfy this gate; report the violation.
- If `.harness/progress.md` exists, confirm the session record for this session was prepended.
- Confirm the Vercel deployment finished without a build error, per the Vercel section.
- If any check fails, do not rewrite history or force-push to hide it; report exactly which check failed and leave the tree as-is.
- A session that stopped mid-feature may leave a dirty tree by design; report that outcome instead of forcing a pass.

## Configuration directory

- Never initialize, commit, or push inside `~/.config/opencode`.
