---
name: web-framework
description: Reference the user's maintained web-framework repository for the design system, UI examples, presets, and admin/auth recipes. Use for new projects, UI foundations, or when a focused skill needs a concrete example.
---

# Web Framework Reference

The maintained foundation lives at:

- GitHub: https://github.com/FlyingGrasss/web-framework

Start with `GUIDE.md`. Read only the files relevant to the task; do not dump the repository.

## When to use it

- Starting a new Next.js project or applying the full-stack preset.
- Choosing or extending the minimal-white design system.
- Looking for a maintained component, page composition, or UI pattern.
- Integrating an admin authentication recipe.
- A focused skill needs a concrete example that the global skill does not contain.

For routine changes, use the focused skill first; this is a reference, not a required step.

## Read-only rule

Do not edit `web-framework` unless the user is explicitly developing the framework itself. Adapt examples to the target project; do not copy them wholesale.

## Map

| Need | Read |
| --- | --- |
| Entrypoint and workflow | `GUIDE.md` |
| Design contract | `docs/design-system.md` |
| UI patterns | `docs/ui-patterns.md` |
| Components | `packages/ui/src/`, `registry/registry.json` |
| Runnable examples | `apps/showcase/` |
| Preset rules | `presets/nextjs-fullstack/AGENTS.md` |
| Metadata/SEO | `docs/metadata-seo.md` |
| Browser persistence | `docs/browser-persistence.md` |
| Auth recipes | `recipes/admin-authjs-prisma/`, `recipes/admin-password/`, `docs/authentication-recipes.md` |
| Telemetry | `docs/telemetry.md` |
| Original skills | `.agents/skills/` |

## Recipes and providers

- Read a recipe's `recipe.json` and `README.md` before copying anything. Check dependencies, conflicts, environment names, and limitations.
- Add environment placeholders, never values.
- The framework lists optional providers. Do not add any provider that the target project does not already use unless the user explicitly asks.
