# Missing rate limiting / enumeration

Class: rate-limiting
Severity: Medium to High (account takeover via brute force, mass data harvest via enumeration)
Tags: rate-limit, enumeration, brute-force, otp, reset-token

## Root cause

A sensitive endpoint has no rate limit, or a limit that is trivial
to bypass (per-IP only, reset by a header change, not applied to
one code path). Login, OTP verification, password reset, and
token-validation endpoints can then be brute-forced; list and
lookup endpoints can be enumerated at full speed, harvesting user
data or valid IDs. The common shape is a limit on the web form
but not on the API route that does the same work, or a limit
counted per IP while the attacker rotates IPs or adds a header
(`X-Forwarded-For`) the limiter trusts.

## Detection

- Grep: rate-limit middleware registration per route, especially
  login, OTP, reset, and lookup endpoints; check whether the
  limiter keys on IP, account, or both, and whether it reads a
  client-supplied header as the key.
- Manual: send a burst of failing logins / wrong OTPs / reset
  requests and watch for a 429 or a lockout. Try the same burst
  with a rotated `X-Forwarded-For` and from a second IP. Enumerate
  a small range of IDs or usernames and measure how many succeed
  per minute.
- Check: is there a per-account lockout as well as a per-IP limit?
  Does the API route share the web form's limit, or bypass it?
  Do error responses distinguish "user exists" from "user does
  not exist" (account enumeration)?

## PoC sketch

```text
1. Send 100 wrong OTP codes for a test account in one minute.
   Assert no 429 / lockout appears and the 101st (correct) code
   still works.
2. Enumerate 50 sequential user IDs through a lookup endpoint;
   assert the server answers each one with no throttling.
3. Record the timing and the exact response codes.
```

Control: with a limit in place, the same burst returns 429 (or a
lockout) after a small number of attempts, and enumeration slows
to the configured rate.

## Fix

Rate-limit sensitive endpoints per account AND per IP, with a
lockout after a small number of failures; never key the limiter
on a client-supplied header. Apply the same limit to the API
route as to the web form. Return identical responses for existing
and non-existing accounts on login/reset paths, and require a
CAPTCHA or a proof-of-work after repeated failures. Log and alert
on bursts.

## Audit checklist

1. Login / OTP / reset endpoints limited per account and per IP?
2. Limit bypassed by header rotation or a second IP?
3. API route limited, or only the web form?
4. User-enumeration via response differences tested?
5. List/lookup endpoints enumerable at full speed?
6. Lockout tested with a test account (and recovered cleanly)?

## References

- OWASP API Security Top 10 (API4 Unrestricted Resource
  Consumption; API7 Security Misconfiguration); credential
  stuffing and OTP brute-force write-ups.
