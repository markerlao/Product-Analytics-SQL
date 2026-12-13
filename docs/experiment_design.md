# Experiment design: show the full price in the cart

This is a pre-registered design. The test has not been run.

## Why this test

I interviewed 20 people about the last time they left something in a Shopee or TikTok Shop cart (guide in `research/interview_guide.md`). The full notes are in a private notes repo, so this is my summary of them. The two biggest blockers were:

- Waiting for a better deal: 6 of 20.
- Shipping cost or delivery time showing up at checkout: 5 of 20 (counting R12).

I picked shipping because the cart page can show the full cost straight away, while deal timing depends on the sale calendar.

## Hypothesis

Showing the full price including shipping in the cart, plus how far the shopper is from the free-shipping minimum, raises cart-to-purchase conversion, because shipping surprises at checkout are a top reason people back out.

## Unit and split

The unit is the user, not the session. Users are split 50/50 by hashing user_id, so one person sees the same version in every session.

## Primary metric

The share of users with a cart event who purchase within the test window. This matches the user grain cart to purchase step in `fct_funnel`.

## Guardrails

- Revenue per carted user must not drop.
- `remove_from_cart` events per carted user must not rise.
- Returns and refunds would be a good guardrail too, but REES46 has no refund or return data, so that one can't be measured here.

## MDE and sample size

The MDE (minimum detectable effect) is the smallest change I want the test to be able to see. A test sized for a 10% relative lift will usually miss a 2% lift, so I pick the MDE first and then work out how many users that needs. Halving the MDE roughly quadruples the users needed.

I use alpha 0.05 (two-sided) and power 0.8. To regenerate the sizing table:

```bash
python scripts/size_experiment.py
```

The real table lands in `results/experiment_sizing.md` after the real-data workflow runs. I don't put numbers in this doc until then.

## Duration and stopping rule

- Run for full weeks, so every weekday is covered the same number of times.
- Fixed sample size, decided before the test starts.
- No peeking and no stopping early because a p-value looks good. Check once, at the end.

## What would change the plan

If the real data shows view to cart is the biggest drop instead, the cart test still stands, because the interviews only cover the cart to purchase step. I would note it as a limitation and look at a product-page test next.

## Limits

- REES46 is a different store, so its baseline rates are only a stand-in for Shopee.
- The 20 interviews were friends and family, so they aren't a random sample of shoppers.
