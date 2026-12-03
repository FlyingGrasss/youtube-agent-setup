---
name: observability-design
description: Design or implement structured logs, correlation IDs, error reporting, tracing, and redaction for Next.js applications. Use when adding diagnostics, production monitoring, performance traces, alerts, or operational telemetry.
---

# Observability Design Workflow

Read `references/telemetry.md` for privacy and the audit-trail boundary.

Observability explains why a system is failing or slow. Keep it separate from product analytics and durable audit history.

## 1. Start Provider-Neutral

Establish:

- one-line structured JSON server logs
- opaque request/support IDs
- optional trace/span correlation
- stable route templates instead of concrete sensitive URLs
- error classes and public error codes
- duration/timing helpers
- centralized field allowlisting and redaction

Telemetry failures must never break ordinary domain behavior.

## 2. Minimize at the Source

Do not collect arbitrary objects and hope a denylist catches everything. Exclude credentials, cookies, authorization headers, connection strings, request/response bodies, query values, personal data, payment/health/government identifiers, free-form content, AI prompts, and uploaded filenames by default.

Redaction must be recursive, non-mutating, cycle-safe, depth/size bounded, and applied before data reaches a provider. Provider-side scrubbing is defense in depth.

## 3. Correlate Without Adding a Provider

Use opaque request/support IDs and stable route templates. If the project already has a tracing layer, keep one trace owner and avoid competing global tracer providers. Do not add a tracing or error-monitoring provider for this task; structured logs and stable error codes are enough.

## 4. Keep Audit Records Separate

Sensitive administrative mutations may require an append-only application database record written in the same transaction or through an outbox. Stdout, analytics, and traces are not the only copy of an audit trail.

## 5. Verify

Test one valid JSON line per log, route-template normalization, recursive secret/PII removal, bounded cyclic input, request ID trust policy, error normalization, client/server secret separation, and failure isolation for any existing telemetry.
