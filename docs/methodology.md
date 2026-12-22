# Methodology

## Input

Every finalised payment of a municipality is a Diavgeia decision of type **Β.2.2 (Οριστικοποίηση πληρωμής)**.
Its structured part names the supplier's tax id (ΑΦΜ) and the amount. Elenchos turns each decision into one
*money line* per supplier. Revoked decisions are kept for reference but count for nothing.

Payments are grouped by **issue date**, not publication date, so a December payment published in January still
counts in December.

## Indicators (per municipality and year)

| Indicator | Definition |
|---|---|
| Total paid | Sum of all money lines |
| Suppliers | Distinct supplier tax ids |
| Top supplier share | Largest supplier's total ÷ total paid |
| Top 5 share | Five largest suppliers' total ÷ total paid |
| HHI | Σ (supplier share)², over suppliers with a tax id. 0 = spread out, 1 = a single supplier |
| December share | December total ÷ total paid. An even year gives 1/12 ≈ 8.3% |
| Unidentified payees | Money with no valid tax id ÷ total paid |

## Flags

| Flag | Raised when |
|---|---|
| Dominant supplier | top supplier share ≥ 25% |
| Concentrated spending | HHI ≥ 0.15 |
| December spike | December share ≥ 20% and at least 10 months have payments |
| Unidentified payees | unidentified payees ≥ 30% |

The 10-month condition avoids flagging a year that is only partly downloaded.

## Health score

Start at 100 and subtract four penalties. Each penalty rises linearly from 0 at a "fine" level to its full weight
at a "clearly a problem" level:

| Penalty | Weight | 0 at | Full at |
|---|---|---|---|
| Top supplier share | 35 | 10% | 40% |
| HHI | 25 | 0.05 | 0.25 |
| December share | 25 | 8.3% | 25% |
| Unidentified payees | 15 | 5% | 50% |

Example: a top supplier share of 25% costs 35 × (25 − 10) / 30 = 17.5 points.

## Contract awards

Awards (Diavgeia type **Δ.1**) are aggregated separately from payments: number of awards, total awarded and,
per contractor, how much and how often. `award_top1_share` is the largest contractor's share of the year's
awarded amount.

Awards are **not part of the health score** yet. An award is a promise to pay, often spread over years, and
large framework contracts naturally go to one contractor, so the figure needs context before it is weighted.
It is shown on the municipality page for that reason.

## What the score is not

- Not a credit rating, and not an audit finding.
- Utilities, social benefits, loan repayments and a single large public works contract can raise concentration
  for legitimate reasons.
- Spending published under other decision types (for example by municipal legal entities with their own Diavgeia
  account) is not included.
