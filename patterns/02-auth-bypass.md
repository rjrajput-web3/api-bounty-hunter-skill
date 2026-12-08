# Authentication bypass

Class: authentication
Severity: High to Critical (unauthenticated access to protected functionality or data)
Tags: auth, authentication, session, token, jwt, bypass

## Root cause

A protected endpoint trusts something the caller controls as proof
of authentication: a token that is never validated, a session ID
that is predictable or accepted without a server-side lookup, a
JWT whose signature is not verified (or verified with `none`),
a role claim read from the request body, or an internal header
(`X-User-Id`, `X-Admin`) the server trusts from any client. A
second shape is an endpoint that simply forgot the auth check —
a new route, a debug route, or a mobile/API variant of a web page
that enforces auth only in the browser flow.

## Detection

- Grep: auth middleware registration per route; any route without
  it, any route where the check is conditional on a header or a
  query flag, any place a user ID or role is read from the request
  instead of the session/token.
- Manual: call every protected endpoint with no token, an expired
  token, a token from another app, a JWT with the signature
  stripped or algorithm changed to `none`, and with forged
  identity headers. Compare responses with the authenticated call.
- Check: does the token validation happen before the handler, or
  inside it after some data is already returned? Are there
  alternate entry points (API version, GraphQL field, webhook
  handler) for the same action with weaker checks?

## PoC sketch

```text
1. As an unauthenticated caller: GET /api/admin/users -> 200 OK
   with user data (should be 401).
2. As a low-privilege account: repeat a privileged action with
   the role claim changed in the request body, or with
   X-User-Id set to an admin's ID -> action succeeds.
3. Assert the data returned / action performed is real (read it
   back through a legitimate channel).
```

Control: the same request with a valid token for the right role
succeeds, and a random token fails — proving the bypass is the
missing or broken check, not a public endpoint.

## Fix

Validate every token server-side on every protected route: verify
the signature against the server's key, check expiry and audience,
and look the session up server-side instead of trusting a client
claim. Put auth in middleware that applies by default to all
routes, with an explicit allowlist for public ones — never the
reverse. Never read identity or role from a client-supplied
header or body field. Reject `alg: none` and tokens signed with
the wrong key.

## Audit checklist

1. Every route covered by auth middleware (or explicitly public)?
2. Token signature, expiry, and audience verified server-side?
3. Identity/role read from the validated token, not the request?
4. Forged headers (`X-User-Id`, `X-Admin`) tested?
5. Alternate entry points (API versions, GraphQL, webhooks) checked?
6. Unauthenticated call returns 401, not data or a redirect that
   leaks it?

## References

- OWASP API Security Top 10 (API2 Broken Authentication); JWT
  `alg: none` and key-confusion findings in disclosed reports.
