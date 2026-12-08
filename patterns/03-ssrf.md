# Server-side request forgery (SSRF)

Class: server-side-request-forgery
Severity: High to Critical (internal service access, cloud metadata, internal network reach)
Tags: ssrf, server-side, url-fetch, webhook, metadata

## Root cause

The server fetches a URL (or connects to a host) supplied by the
caller — a webhook URL, an image/avatar URL, a link preview, an
import-from-URL, an OAuth redirect, or a PDF/render service —
without validating where that URL points. The attacker supplies an
internal address (`http://169.254.169.254/`, `http://localhost:…`,
an internal service name) and the server, which sits inside the
trusted network, makes the request and returns (or acts on) the
response: cloud instance metadata with credentials, internal admin
endpoints, or internal service data.

## Detection

- Grep: every parameter that is a URL, host, or callback; every
  server-side fetch (`fetch`, `requests.get`, `http.Get`,
  curl calls) and what input feeds its target.
- Manual: point the parameter at a server you control and confirm
  the target fetches it (DNS log / request log). Then test
  internal targets the server must never reach: link-local
  metadata (`169.254.169.254`), localhost ports, internal hostnames.
  Note whether the response is returned to you, stored, or used
  (blind SSRF still counts if you can prove the request happened).
- Check: is there a URL allowlist, and does it validate after
  redirects? Are DNS rebinding and redirect-to-internal handled?
  Is the response filtered, or returned verbatim?

## PoC sketch

```text
1. POST /api/preview {"url": "https://attacker.example/ping"}
   -> confirm the target fetched it (your server logs the hit).
2. POST /api/preview {"url": "http://169.254.169.254/latest/meta-data/"}
   -> response contains instance metadata, or the request is
   provably made (timing / error difference / stored result).
3. Assert the internal response is reachable only through the
   server (not directly from your machine).
```

Control: the same parameter with a public URL works, and with a
blocked internal URL the fixed server rejects it before fetching.

## Fix

Allowlist the hosts and schemes the feature genuinely needs, and
validate the final URL after DNS resolution and after following
redirects — resolve the hostname yourself and reject private,
loopback, and link-local ranges. Fetch through an egress proxy
with no route to internal networks. Never return the fetched
response verbatim when only a status or a thumbnail is needed,
and never pass user input as a URL to an internal service.

## Audit checklist

1. Every URL/host/callback parameter mapped?
2. Fetch confirmed against an attacker-controlled server?
3. Metadata / localhost / internal hostnames tested?
4. Redirects followed to an internal target tested?
5. DNS rebinding / redirect bypass considered?
6. Response returned, stored, or acted on — which one proves impact?

## References

- OWASP API Security Top 10 (API10 Unsafe Consumption of APIs);
  cloud metadata SSRF write-ups (169.254.169.254).
