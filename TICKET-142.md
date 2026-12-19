# TICKET-142: Customer got $50 credited twice

**Priority:** P1 · **Reporter:** Support (Ana) · **Component:** ledgerline

> Customer cus_7731 topped up $50 once and their wallet shows $100. Finance confirms
> PayRail only charged them once. This is the third report this month. All three
> happened around the time the push-notification service was having an outage.

**From PayRail's delivery log for `evt_3b91d0`:**

```
2026-12-02T09:14:07Z  POST /webhooks/payrail  -> 500  (attempt 1)
2026-12-02T09:14:39Z  POST /webhooks/payrail  -> 200  (attempt 2)
```

Finance wants this fixed in a way that can't come back.
