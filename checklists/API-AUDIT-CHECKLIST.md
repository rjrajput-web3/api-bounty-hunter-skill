# API Audit Checklist (run before any draft is called ready)

## Scope and rules

- [ ] Program scope, out-of-scope list, and rules read (rate limits,
      forbidden test types, automated scanning allowed?).
- [ ] Known issues, audit reports, and disclosed findings checked
      for this target.
- [ ] Only in-scope endpoints tested, with test accounts I own.
- [ ] No real users' data accessed, no real funds touched, no
      destructive or high-volume testing.

## Endpoint map

- [ ] Every endpoint mapped in `templates/ENDPOINT-MAP.md` (method,
      auth, parameters, state read/written).
- [ ] JS bundles / source maps / configs checked for hidden routes.
- [ ] Every ID parameter and every URL parameter listed as a test
      surface.

## Per-finding checks

- [ ] Reproduced with plain HTTP requests against test accounts;
      exact requests and responses recorded.
- [ ] Impact stated in facts (whose data, how much, which accounts)
      — or the finding dropped as unproven.
- [ ] Mitigation hunt done: full flow traced, no other layer stops
      the attack.
- [ ] Duplicate check done: disclosed reports, advisories, known
      issues for this endpoint and behavior.
- [ ] Second test account used where the finding needs one (IDOR,
      authz, enumeration).
- [ ] Control run done: the same flow with valid input behaves as
      expected, proving the difference is the bug.

## Report

- [ ] Report written from `templates/REPORT-TEMPLATE.md` — one bug
      per report, short simple English, no personal information.
- [ ] Every claim in the report matches a recorded request/response.
- [ ] No severity grade written in the body (the program assigns it).
