# Endpoint Map — <target>

Fill one row per endpoint before testing. Hidden routes from JS
bundles, source maps, and JSON configs go here too.

| Method + path | Auth | Parameters (path / query / body / headers) | State read / written | ID surface | URL surface |
|---|---|---|---|---|---|
| `GET /api/orders/{id}` | token | `id` (path) | reads order | `id` | — |
| `POST /api/checkout` | token | `price`, `qty` (body) | creates order, charges | — | — |
| | | | | | |

## Notes

- Endpoints with no auth row: is the endpoint public by design,
  or did it miss the auth middleware?
- ID surface: every ID that selects an object — test with a
  second account's object.
- URL surface: every URL/host/callback parameter — test SSRF.
