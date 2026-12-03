---
name: delivery-report
description: "Screenshot and release-report rules for a finished change: which surfaces to capture, where to store the images, and what the delivery answer must list. Use when the user asks for screenshots, a visual handoff, or a release report."
---

# Delivery report and screenshots

When the user asks for screenshots, a visual handoff, or a release report:

- Browser automation is allowed only because the user explicitly asked for it; the project's default no-automation rule applies otherwise.
- Default to 1–4 screenshots covering only the surfaces changed in the current commit.
- Add desktop and mobile variants only when the change is responsive or the user asks for them.
- Capture a full-page shot only when the user explicitly asks for one.
- Store them under `screenshots/<package.json version>/` with descriptive names such as `festival-desktop-payment.png` or `application-mobile-receipt.png`.
- Keep the screenshots uncommitted. Add `screenshots/` to `.gitignore` when the project does not already ignore it.
- If the user asks for a versioned set, bump `package.json` version and use that version in the directory name.
- In the final answer, list the actual screenshot paths and what each shows. Never claim a screenshot exists unless the file was written.
- Do not add extra product behavior just to make a screenshot; capture what was requested and already implemented.
