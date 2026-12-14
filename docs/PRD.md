# PRD: show the full price in the cart

One-page spec for the cart change that `docs/experiment_design.md` sizes. Nothing here has shipped or been tested.

## Problem

People add things to their Shopee cart and then leave them there. In the REES46 data (a different store, used as a stand-in), 50.9% of sessions that reach the cart go on to buy, and 53.9% of users who cart something buy within the month. The view to cart step loses more people (6.3% of viewing sessions add to cart), but my interviews only cover what happens after the cart, so that's the step this spec is about.

## Who

Shopee and TikTok Shop shoppers in Singapore who add items to the cart and don't check out straight away. Mostly students and young working adults, since that's who I talked to.

## Evidence

I interviewed 20 friends and family in December 2026 about the last time they left something in a Shopee or TikTok Shop cart. My notes are summaries of what each person said, not word for word quotes, and the people aren't a random sample.

| What I heard | People | Examples |
|---|---|---|
| Waiting for a better deal (sale days, payday vouchers, coins, bank promos) | 6 of 20 | R1 waits for 11.11 or 12.12, R9 waits for the payday vouchers on the 25th |
| Shipping cost or delivery time showing up late | 5 of 20 | R2 won't pay $3.49 shipping on a $2.50 item, R12 is $3 short of the $15 free shipping minimum |
| Using the cart to compare, check or hold off | 8 of 20 | R4 compares the same case from 5 shops after shipping, R15 waits 48 hours before buying |
| Not enough money yet (my main guess before the interviews) | 2 of 20 | R9 waiting for payday, R20 put off by the SPayLater fee |

Deals and comparing came up more often, but the cart page can't change either one: deal timing follows the sale calendar, and comparing happens across shops and apps. Shipping is the blocker the cart page can fix most directly, and it didn't show up in my hypothesis at all.

In the Shopee listing sample (1,000 real listings, 11 markets), the share of listings with a discount runs from 20% in Mexico to 82% in Taiwan. The sample has no shipping or sales data, so it can't show how often shipping changes the total.

## Proposal

On the cart page, for each shop:
1. Show the total including shipping, next to the item price.
2. If the shop has a free shipping minimum, show how far the cart is from it ("$3.00 more for free shipping from this shop").

Out of scope: voucher stacking, cross-shop shipping bundles, delivery time estimates. Delivery time (R11) is a real blocker too, but it needs seller data I don't have.

## Success metrics

- Primary: share of carted users who purchase within the test window (user grain cart to purchase in `fct_funnel`). Baseline 53.92% in REES46.
- Guardrails: revenue per carted user must not drop, `remove_from_cart` events per carted user must not rise.
- Sizing (alpha 0.05 two-sided, power 0.8, from `results/experiment_sizing.md`): a 5% relative lift needs 5,338 users per arm, a 2% lift needs 33,474.

## Risks

- Showing shipping earlier might make some people leave sooner instead of later. That would show up as fewer carted users buying, which the primary metric catches.
- The free shipping nudge could push people to add filler items they return later. REES46 has no returns data, so this can't be measured here.
- The baseline comes from a different store, and the interviews are 20 people I know, so both the size of the problem and the expected lift are rough.
