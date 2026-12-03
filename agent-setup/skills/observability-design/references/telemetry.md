# Analytics, Observability, and Audit

These concerns answer different questions and must not be merged into one generic tracking layer.

| Concern | Question | Default destination |
| --- | --- | --- |
| Web analytics | Which pages and channels are used? | Optional Vercel Analytics |
| Product analytics | Which workflows succeed? | Typed provider interface; PostHog opt-in |
| Performance | Is the user experience fast? | Optional Speed Insights/tracing |
| Observability | Why is the system failing or slow? | Structured stdout plus the project's existing logging |
| Audit history | Who changed a sensitive resource? | Application database/outbox |

## Defaults

The provider-neutral foundation is enabled by default:

- one-line JSON server logs
- request/support IDs
- stable error codes
- route-template normalization
- source-side field allowlisting/redaction
- typed product event definitions
- a development event sink
- no third-party transmission when configuration is missing

## Optional providers

- Vercel Analytics and Speed Insights: recommended for Vercel deployments after URL and consent review.
- PostHog: opt-in for funnels, retention, experiments, and feature usage. Autocapture, person profiles, and replay are not defaults.
- No error/trace provider is assumed; use the project's existing logging and error handling.

## Privacy

Do not send raw URLs with sensitive path/query values, request bodies, cookies, authorization headers, names, emails, phones, government/payment/health identifiers, free-form content, uploaded filenames, raw errors, or AI prompts by default.

Analytics and observability failure must not break successful product operations. Audit write behavior is application-specific and may need to fail closed for high-risk actions.
