# Broken access control / IDOR (BOLA)

Class: authorization
Severity: High to Critical (another user's data read, modified, or deleted)
Tags: idor, bola, access-control, authorization, object-reference

## Root cause

An endpoint identifies the object to act on from a client-supplied
ID (path, query, or body) and never checks that the caller owns
that object, or checks ownership in one code path and not another.
The server authenticates the caller ("who are you") but never
authorizes the action ("may you touch this object"). The classic
shape is `GET /api/orders/{id}` returning any order by ID, or
`PUT /api/users/{id}` updating any profile. A second shape is an
ID hidden in the body or a nested object (`{"invoice": {"id": ...}}`)
that the authorization check never sees.

## Detection

- Grep: every endpoint that takes an ID; trace whether an
  ownership check runs before the read/write, and whether it
  covers IDs in the body and nested objects, not just the path.
- Manual: with two test accounts A and B, replay A's request with
  B's object ID in every position (path, query, body, header).
  Also try sequential IDs, UUIDs of B's objects, and IDs from
  list responses B was never meant to see.
- Check: is the check on the object, or on the parent? (Checking
  "may A see this project" does not cover "may A see this file
  inside the project".) Do list endpoints filter by owner, or
  return everything and rely on the UI to hide it?

## PoC sketch

```text
1. Account A creates object 100; account B creates object 200.
2. As A: GET /api/objects/200  -> 200 OK with B's data (should be 403/404).
3. As A: PUT /api/objects/200 {"title": "pwned"} -> 200 OK (should be 403).
4. Assert B's object was actually changed (read it back as B).
```

Control: the same requests with A's own object succeed, and with
a nonexistent ID return 404 — proving the difference is the
authorization check, not a broken endpoint.

## Fix

Authorize on the server for every object access: load the object,
check `object.owner == caller` (or the caller's role grants it),
and only then act. Enforce it in one place (middleware or a
per-object policy helper) so a new endpoint cannot silently skip
it. Never trust an ID from the client as proof of ownership.
Return 404 instead of 403 for objects that do not belong to the
caller, so IDs cannot be enumerated through status codes.

## Audit checklist

1. Every ID parameter (path, query, body, nested) tested with a
   second account's object?
2. Ownership checked on the object itself, not just a parent?
3. List endpoints filtered server-side by owner?
4. Admin-only endpoints tested with a low-privilege role?
5. Mass-assignment fields (`ownerId`, `role`) tested?
6. 403 vs 404 behavior checked for ID enumeration?

## References

- OWASP API Security Top 10 (API1 Broken Object Level
  Authorization); OWASP Top 10 (Broken Access Control).
