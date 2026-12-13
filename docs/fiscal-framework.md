# Fiscal framework and daily treasury ledger

## Status and scope

This is the first itemised fiscal-accounting layer for the fictional Republic of Veyra. Its baseline amounts are invented simulation inputs, not audited accounts, forecasts, or real-world economic statistics. All monetary amounts are integer VCR units (whole crowns); the model does not yet represent sub-crown cents.

## Founding annual budget envelope

### Revenue

| Revenue source | Annual VCR |
|---|---:|
| Personal income tax | 3,200,000,000 |
| Consumption tax | 2,800,000,000 |
| Corporate tax | 1,600,000,000 |
| Other revenue | 800,000,000 |
| **Total revenue** | **8,400,000,000** |

### Expenditure

| Spending function | Annual VCR |
|---|---:|
| Social protection | 2,600,000,000 |
| Healthcare | 1,800,000,000 |
| Education | 1,200,000,000 |
| Infrastructure | 1,300,000,000 |
| Defence and security | 800,000,000 |
| Public administration | 700,000,000 |
| Debt interest | 500,000,000 |
| **Total expenditure** | **8,900,000,000** |

The founding annual budget therefore has a planned deficit of VCR 500 million. These allocations are initial scenario assumptions; no tax base, eligibility population, procurement schedule, or departmental costing model exists yet.

## Daily accrual and reconciliation

Annual category amounts are distributed across the actual calendar year (365 or 366 days). The engine uses cumulative integer allocation, so daily rounding does not create an annual discrepancy: each category accrues to its exact annual amount over a complete calendar year.

Each daily report contains a ledger with opening balances, itemised daily revenue and expenditure, the net budget balance, financing flows, and closing balances. The accounting identity is:

\`net budget balance = change in Treasury cash - change in public debt\`

A daily deficit first draws down Treasury cash. Only the portion that cannot be covered by available cash is financed by new borrowing. A daily surplus first repays outstanding public debt; any remainder increases Treasury cash. This avoids counting the same deficit as both a cash reduction and new debt.

## Interest treatment

The founding budget includes VCR 500 million in annual debt-interest expenditure. It is a fixed budget allocation at this stage. The engine does not yet calculate interest from the debt stock, maturity profile, or market yields. The base interest rate is therefore a published assumption awaiting a proper debt-service model; it does not independently alter balances.

## Deliberate limitations

- No real data is used. All state values are fictional.
- Tax categories are budget envelopes, not rates applied to simulated household or firm income.
- Expenditure categories are allocations, not service-delivery outputs.
- The model has one consolidated Treasury; it does not yet include regional or municipal finances, sovereign funds, contingent liabilities, or public corporations.
- Debt maturity, issuance costs, bond auctions, refinancing risk, and monetary financing are not represented.
- GDP compounds declared annual real-growth and inflation assumptions; it is not yet derived from production, income, or expenditure accounts.
- Population changes by a declared natural-growth assumption. Migration and demographic cohorts are not modelled.
- Political approval, productivity, and confidence are intentionally held constant until explicit causal mechanisms are implemented.

These constraints should remain visible in public reporting. A more elaborate output is not automatically a more accurate one.
