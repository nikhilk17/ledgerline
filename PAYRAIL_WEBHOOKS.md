# PayRail webhooks: integration notes (excerpt)

*PayRail is a fictional provider for this exercise. Treat this page as its real docs.*

## Delivery

- PayRail sends events with `POST` to your endpoint, with a JSON body:
  ```json
  {"id": "evt_8f2c1a...", "type": "payment.succeeded", "data": {"topup_id": "tp_..."}}
  ```
- Every event has a unique `id`. **The same event may be delivered more than once**,
  including concurrently from different PayRail workers.
- **Events may arrive out of order.**
- Any response other than `2xx` within 10 seconds counts as a failure. PayRail retries
  failed deliveries with backoff for up to 72 hours.

## Event types

| type | `data` |
| --- | --- |
| `payment.succeeded` | `{topup_id}` |
| `payment.failed` | `{topup_id}` |
| `refund.succeeded` | `{topup_id, amount_cents}`. Partial refunds are allowed; a top-up may get several. |

## Signatures

Each request carries a header:

```
PayRail-Signature: t=1734567890,v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd
```

`v1` is the hex HMAC-SHA256 of `"{t}.{raw_request_body}"` using your webhook secret.

You must:
1. Compute the expected signature over the **raw** body bytes.
2. Compare using a constant-time comparison.
3. **Reject the request if `t` is more than 300 seconds from your current time**, to
   prevent replay attacks.
