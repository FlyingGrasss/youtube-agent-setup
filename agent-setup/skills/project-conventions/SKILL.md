---
name: project-conventions
description: "Core rules for code changes: inspect the installed stack, use pnpm, and route to the focused skill for the task."
---

# Project Conventions

## Response style

- Answer only what was asked. No long preamble, recap, or unrequested checklist.
- Status/fix replies should be 1-3 short paragraphs, roughly under 150 words.
- Implementation reports: changed files, verification run, remaining risk. Nothing else.
- Do not paste large tables or step-by-step guides unless the user asks for them.

## Instruction priority

Follow the target repository's more specific instructions. When rules conflict, prefer the instruction closest to the code being changed and state the tradeoff.

## Stack and package manager

Before changing framework-dependent code, inspect `package.json` and the lockfile, read the relevant guide under `node_modules/next/dist/docs/`, and match existing project patterns. Do not rely on remembered Next.js APIs.

Use `pnpm` only: `pnpm install`, `pnpm <script>`, `pnpm add [-D]`, `pnpm exec`, and `pnpm dlx` for one-off CLIs. Never use `npm`, `yarn`, `npx`, or their lockfiles. Read the package manifest and the focused skill for exact commands.

## Verification

Minimal by policy: no unit or E2E suites, no GitHub CI. Run `pnpm typecheck` only when TypeScript changed, then ship; the user verifies the deployed app. Never add test tooling or browser-test files.

## Route the details

Load every focused skill that matches the work. These own the detailed rules:

| Task | Skill |
| --- | --- |
| Planning, unclear scope, high risk | `delivery-planning` |
| Next.js route, layout, action, handler, metadata | `nextjs-feature` |
| UI, forms, navigation, dialogs, Turkish copy | `ui-feature` |
| Page builder, CMS, autosave, publishing | `content-editor` |
| Prisma or Supabase | `prisma-supabase` |
| Client, Next.js, or Redis cache | `cache-design` |
| Public API, mutation, webhook | `api-hardening` |
| Admin login or authorization | `auth-admin` |
| Product analytics | `analytics-design` |
| Logs, errors, tracing, observability | `observability-design` |
| Framework examples, design system, recipes | `web-framework` |
| Git, commit, push, Vercel deploy | `git-deployment` |
| Multi-session state, `.harness/` files, resume/checkpoint | `harness-state` |
| Reviewer accuracy, calibration, prompt regression | `reviewer-calibration` |
