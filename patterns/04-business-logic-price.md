# Business logic: client-controlled price / amount

Class: business-logic
Severity: High to Critical (pay less than the real price, mint or redeem more than paid for)
Tags: business-logic, price, amount, tampering, checkout, payment

## Root cause

The server computes a charge, a credit, or a reward from a price,
quantity, discount, or fee the client sent — and never re-validates
it against its own catalog. The client says "this item costs 1",
the server charges 1 and fulfils the order for the 100 item. The
same shape appears in quantity (order -1 items and get a refund),
discount codes applied twice, currency switched after the price
was fixed, and reward amounts taken from the request instead of
from the server's own accounting.

## Detection

- Grep: checkout, order, payment, and reward handlers for price /
  amount / discount fields read from the request body; check
  whether the server re-loads the price from its own database
  before charging.
- Manual: intercept a real checkout request and change the price,
  quantity (including 0 and negative), currency, and discount
  fields one at a time; complete the flow with a test payment and
  see what the server records. Test the same tampering on refund,
  coupon, and reward endpoints.
- Check: is the price validated at payment time, or only displayed
  in the UI? Does a second step (confirm, webhook, fulfilment)
  re-check the amount, or trust the first step's record?

## PoC sketch

```text
1. Create a test order for an item priced 100 (test payment method).
2. Replay the checkout request with price changed to 1.
3. Assert the server records a paid order for 1 and fulfils it
   (or the payment actually charged is 1, not 100).
4. Read the order back through the legitimate API to confirm the
   recorded amount.
```

Control: the same flow with the real price charges 100; with the
fix, the tampered request is rejected or re-priced to 100 before
any charge or fulfilment.

## Fix

Never trust a price, amount, or discount from the client. The
server loads the price from its own catalog, computes the total
itself, and charges that total; the client's numbers are at most a
hint to compare against. Re-validate the amount at every step
(checkout, payment confirmation, webhook, fulfilment). Reject
non-positive quantities and validate discount codes server-side,
once, with single-use enforcement.

## Audit checklist

1. Price/amount/discount re-loaded server-side at charge time?
2. Quantity 0 / negative tested on order and refund?
3. Currency switch after price fix tested?
4. Discount applied twice / stacked tested?
5. Payment webhook re-validates the amount?
6. Fulfilment step re-checks, or trusts the order record?

## References

- OWASP API Security Top 10 (API3 Broken Object Property Level
  Authorization / mass assignment); price-tampering write-ups in
  disclosed e-commerce reports.
