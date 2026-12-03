# Administration Authentication Recipes

The repository provides two mutually exclusive administration modes.

## Full Auth.js and Prisma

Choose `admin-authjs-prisma` when administrators need individual accounts, attribution, roles, provider login, recovery, or independent revocation.

The recipe is a reference architecture, not a frozen drop-in. Auth.js remains version-sensitive, and its Prisma models and Next.js integration must be compared with the exact installed packages before use.

Required invariants:

- current active/banned/deleted status is checked at protected boundaries
- database sessions are preferred when prompt revocation matters
- disabling an account revokes its sessions
- provider profile data never grants administrative role
- layouts and `proxy.ts` improve navigation but do not secure direct mutations
- resource scope is enforced in database queries
- session projections exclude provider tokens and unnecessary personal data
- no default administrator or project-specific role is included

## Password-Only Administrator

Choose `admin-password` only for a constrained single-operator surface.

It deliberately has:

- no user table
- no username
- no per-person attribution
- no account recovery
- no MFA
- no individual session revocation in its stateless baseline

It uses a versioned `scrypt` hash, shared atomic rate limiting, a short-lived signed host cookie, exact-origin checks, CSRF protection, POST logout, and global session-version rotation.

Move to full authentication when more than one human needs access, accountability matters, or recovery/MFA/granular revocation is required.

## Shared UI, Different Security Boundary

Both modes may use the same `LoginCard` and `AdminShell` visual primitives. Sharing presentation must not merge their session implementations or routes. A target project selects one mode and removes the other.
