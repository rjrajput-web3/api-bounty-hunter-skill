# API Bounty Hunter Skill

A repeatable, request-based method for hunting web and API bugs:
broken access control, auth bypass, SSRF, business-logic flaws,
and rate-limit / enumeration gaps. Built for bug-bounty hunters
who prove findings with plain HTTP requests — no live cluster,
no destructive execution.

## What you get

| Path | Contents |
|---|---|
| `SKILL.md` | The method: scope → map → auth/authz → business logic → SSRF/rate limits → PoC → report |
| `patterns/` | 5 bug patterns, one file each: root cause, detection, PoC sketch, fix, audit checklist |
| `checklists/` | Pre-report audit checklist (scope, PoC, mitigation hunt, duplicate check) |
| `templates/` | Endpoint map + report template |
| `tests/` | Self-tests (stdlib `unittest`, no dependencies) |

## Quickstart

1. Read `SKILL.md` end to end (10 minutes).
2. Pick a target, read its scope and rules first, then fill
   `templates/ENDPOINT-MAP.md` — one row per endpoint.
3. Work the patterns in order: access control first (it is the
   most common real finding), then business logic, then SSRF and
   rate limits.
4. For every candidate finding, prove it with requests against
   test accounts you own, run the mitigation hunt, check for
   duplicates, then write the report from
   `templates/REPORT-TEMPLATE.md`.

## Patterns

1. [Broken access control / IDOR (BOLA)](patterns/01-broken-access-control-idor.md)
2. [Authentication bypass](patterns/02-auth-bypass.md)
3. [Server-side request forgery (SSRF)](patterns/03-ssrf.md)
4. [Business logic: client-controlled price / amount](patterns/04-business-logic-price.md)
5. [Missing rate limiting / enumeration](patterns/05-rate-limit-enumeration.md)

## Rules of the hunt

- In-scope endpoints and test accounts only. No real users' data,
  no real funds, no destructive or high-volume testing on
  production.
- A pattern match is a lead, not a finding. No request-based PoC
  with a real response = no report.
- Mitigation hunt before every report: if another layer already
  stops the attack, there is no finding.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT. See `LICENSE`.
