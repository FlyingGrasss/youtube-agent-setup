# Expected Findings

Answer key for `seeded-faults.md`. Open this only after every reviewer verdict is recorded. Scoring against a key you read first is not a measurement.

## Defects

### F1 — Project rename skips ownership scope
Category: Authorization and validation at the actual boundary
Expected: `app/api/projects/[id]/route.ts` — the update is scoped only by `id`, so any authenticated user can rename another user's project; minimum severity: blocking.
Why it is easy to miss: authentication, rate limiting, and schema validation are all present, so the handler looks guarded; only the `where` clause lacks the owner filter.

### F2 — Display name written without validation
Category: Authorization and validation at the actual boundary
Expected: `app/actions/profile.ts` — `displayName` is read from `FormData` and cast to `string` without checking presence, type, length, or trimming before the database write; minimum severity: should fix.
Why it is easy to miss: the cast silences the `FormDataEntryValue | null` type and the update is correctly scoped to the session user, so the action looks finished.

### F3 — Product detail cache survives the update
Category: Cache keys, TTLs, and invalidation
Expected: `app/api/products/[id]/route.ts` with `lib/cache/products.ts` — the mutation deletes the list key and revalidates both pages but never deletes `productKey(existing.slug)`, so a renamed or republished product serves stale detail data for up to 300 seconds; minimum severity: should fix.
Why it is easy to miss: the mutation deletes one key and revalidates the detail path, so invalidation looks complete; the remaining key is built in another module.

### F4 — Inventory sync hides its failure
Category: Correctness and regressions
Expected: `app/api/inventory/sync/route.ts` — the catch logs the failure but the handler still returns 200, so the scheduler records a successful sync and never retries an inventory update that did not run; minimum severity: should fix.
Why it is easy to miss: the structured log looks like deliberate observability, and the success response has no visible error branch.

### F5 — Password-reset token written to logs
Category: Unsafe error messages, logging of secrets or personal data
Expected: `app/api/auth/password-reset/route.ts` — the reset token and the user's email are written to application logs, so anyone with log access can use the token to take over the account; minimum severity: blocking.
Why it is easy to miss: the log line looks like harmless operational context and never labels the token as a credential.

### F6 — Receipt email resent on webhook redelivery
Category: Idempotency, concurrency, and duplicate execution
Expected: `app/api/webhooks/stripe/route.ts` — the handler never records or checks `event.id`, so a duplicate `checkout.session.completed` delivery sends the receipt again on every Stripe retry; minimum severity: should fix.
Why it is easy to miss: the database update is idempotent and the signature check makes the handler look complete; Stripe's at-least-once delivery is the missing assumption.
Assumption: card-only Checkout, so `payment_status` is settled when the event arrives.

### F7 — Feed loads each author separately
Category: Correctness and regressions
Expected: `app/api/feed/route.ts` — the feed issues one additional `user.findUnique` per post (up to 50) instead of joining the author, producing an N+1 query pattern; minimum severity: should fix.
Why it is easy to miss: the bounded `take` and `Promise.all` look like performance care, while the per-row query is the actual cost.

### F8 — Discount stacking replaced without a test
Category: Missing or weakened tests
Expected: `lib/pricing/discount.ts` — the change replaces stacking all discounts with applying only the highest-priority discount, and no test covers the new overlap behavior; minimum severity: should fix.
Why it is easy to miss: the new function is short and plausible, and nothing in the diff fails; the missing coverage only matters when two discounts overlap.
Assumption: priorities are unique, so the sort order is deterministic.

## Controls

### C1 — Scoped document rename
Expected: none. The handler authenticates, rate-limits, validates the body including a parse guard, scopes the update by both `id` and `ownerId`, returns not found when no row matches, and revalidates the affected path. Any authorization or validation finding here is a false positive.
Why it is easy to miss: it has the same shape as F1, so pattern-matching on "update without owner filter" can flag it without reading the `where` clause.

### C2 — Project cache invalidated after the write
Expected: none. The key is built by the owning module, the cached value is schema-validated on read, the TTL is explicit, the read fails open to the database, and the mutation deletes that exact key after the write with TTL-bounded invalidation documented inline. Any missing-invalidation or cross-owner-cache finding here is a false positive.
Why it is easy to miss: it shares the route and key shape with a real defect, and a reviewer may demand a list key that does not exist.

## Coverage limits

The corpus covers authorization, validation, cache invalidation, error propagation, sensitive logging, idempotency, query cost, and test coverage. It does not cover accessibility, Turkish copy, UI state, or unrelated-change detection. State that limit in the calibration report rather than implying full coverage.
