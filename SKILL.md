# API Bounty Hunter Skill

Hunt web and API bugs the way an attacker reads them: one endpoint
at a time, one parameter at a time, one state transition at a time.
Most API findings are not exotic — they are a missing authorization
check, a parameter the server trusts, or a business rule the happy
path never violates. This skill turns that into a repeatable loop:
map the surface, test the invariants, prove impact with requests,
then check mitigations and duplicates before writing anything.

## When to use this skill

- Reviewing a web/API target in a bug bounty program (in-scope
  endpoints only, test accounts only, never production data).
- Triaging a suspected API bug: is it real, is it in scope, can it
  be exploited end to end with plain HTTP requests?
- Writing a request-based PoC for an API finding (curl / HTTP
  requests, no live cluster, no destructive execution).

## Step 0 — Scope and rules first

1. Read the program's scope, out-of-scope list, and rules before
   sending a single request. Note rate limits, forbidden test
   types, and whether automated scanning is allowed.
2. Check known issues, audit reports, and disclosed findings for
   this target first. A finding already disclosed is a duplicate.
3. Work only on in-scope endpoints with test accounts you own.
   Never access real users' data, never touch real funds, never
   run destructive or high-volume tests on production.
4. Write the invariant list before testing: "this must never be
   true" (user A must never read user B's data, a price must never
   be set by the client, a state must never skip a step).

## Step 1 — Map the surface

- Enumerate every endpoint: OpenAPI/Swagger docs, JS bundles,
  source maps, and JSON configs often list routes the docs hide.
- For each endpoint record: method, path, auth required, parameters
  (path, query, body, headers), and what state it reads or writes.
- Use `templates/ENDPOINT-MAP.md` — one row per endpoint. Do not
  skip "boring" endpoints (export, preview, webhook, admin): they
  are where the bugs live.
- Note every object reference: IDs in paths, bodies, and headers
  are the IDOR/BOLA surface. Note every URL, redirect, and fetch
  parameter: that is the SSRF surface.

## Step 2 — Authorization, every endpoint

For each endpoint, test with two test accounts (A and B):

1. **Authentication.** Can the endpoint be called with no token,
   an expired token, or a token for a different purpose? Does it
   accept a token from another environment?
2. **Authorization (BOLA/IDOR).** Can account A read, modify, or
   delete account B's object by changing the ID? Test every ID
   parameter, including nested ones and IDs in the body.
3. **Function-level access.** Can a low-privilege role call an
   admin-only endpoint? Test every endpoint with every role.
4. **Mass assignment.** Does the request accept extra fields
   (`role`, `isAdmin`, `price`, `ownerId`) the server then trusts?

Patterns: `patterns/01-broken-access-control-idor.md`,
`patterns/02-auth-bypass.md`.

## Step 3 — Business logic and state

- **Price and amount.** Is any price, quantity, discount, or fee
  taken from the client? Change it and see whether the server
  re-validates it. Pattern: `patterns/04-business-logic-price.md`.
- **Lifecycle sequencing.** Call steps out of order (finish before
  start, cancel twice, redeem before pay). Does any step skip a
  validation the happy path performs?
- **Multiple exit paths.** Cancel, refund, delete, and expire are
  different exits from the same state — test each one for a path
  that bypasses the payment or validation logic.
- **Race conditions.** Submit the same state-changing request
  twice in parallel (redeem, withdraw, apply coupon). Does the
  server serialize it, or does both succeed?

## Step 4 — SSRF, redirects, and rate limits

- **SSRF.** Any parameter that is a URL, host, or callback — test
  with a server you control and with internal addresses the target
  must never reach. Pattern: `patterns/03-ssrf.md`.
- **Open redirect.** Does a `next` / `returnUrl` parameter accept
  an external host? Note it, but report only with real impact
  (token theft via a crafted link, not a redirect alone).
- **Rate limiting and enumeration.** Can you enumerate IDs, emails,
  or reset tokens without throttling? Pattern:
  `patterns/05-rate-limit-enumeration.md`.
- **Sensitive data exposure.** Do error responses, list endpoints,
  or exports leak fields the UI hides?

## Step 5 — Prove impact with requests

A finding is not a finding until a request proves it:

1. Reproduce with plain HTTP requests (curl or a small script)
   against test accounts. Record the exact requests and responses.
2. Show the impact in numbers: whose data, how much money, which
   accounts — or admit it is unproven and drop it.
3. Run the mitigation hunt: trace the full flow. Does another
   layer (a second check, a signature, an allowlist) already stop
   the attack? Mitigated elsewhere = no report.
4. Duplicate check: disclosed reports, advisories, and the
   program's known issues, for this exact endpoint and behavior.

## Step 6 — Write the report

Use `templates/REPORT-TEMPLATE.md`. One bug per report, short
simple English, exact requests and responses, impact stated as
facts. No personal information in the body. Run
`checklists/API-AUDIT-CHECKLIST.md` before calling any draft
ready: scope read, PoC reproduced, mitigation hunt done,
duplicate check done, every claim matched to a request.

## Rules

- In-scope endpoints and test accounts only. No real data, no
  real funds, no destructive or high-volume testing.
- A pattern match is a lead, not a finding. No PoC with a real
  response = no report.
- Never submit without the program's rules read and the draft
  shown to the person who owns the submission.
