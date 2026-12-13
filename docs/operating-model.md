# Operating model — founding release

## Clock and authority

One successful national-cycle workflow advances the simulation by exactly one day. The GitHub schedule is a trigger, not the authoritative clock. \`state/national.json\` is authoritative. Each cycle validates the state, computes one transition, writes one immutable daily report, and commits the new state and report.

## Founding macroeconomic assumptions

All values below are fictional scenario inputs, not real-world data or forecasts.

| Variable | Initial value |
|---|---:|
| Population | 1,250,000 |
| Nominal GDP | VCR 42.0bn |
| Annual real growth assumption | 1.8% |
| Annual inflation assumption | 2.4% |
| Annual natural population growth assumption | 0.6% |
| Unemployment | 6.5% |
| Annual revenue | VCR 8.4bn |
| Annual spending | VCR 8.9bn |
| Public debt | VCR 12.6bn |
| Treasury cash | VCR 4.2bn |

## Economic and fiscal mechanics

The engine compounds nominal GDP using the declared real-growth and inflation assumptions. Population changes only through the declared natural-growth assumption. Migration, labour-market transitions, production sectors, household demand, and firm investment are not yet represented.

The budget is itemised into revenue and expenditure categories. Daily category accruals use the actual 365- or 366-day calendar year and cumulative integer allocation, so category totals reconcile exactly over a complete year. Every report publishes an itemised daily Treasury ledger.

Deficits draw on Treasury cash first; only an uncovered deficit creates new borrowing. Surpluses repay debt first; only the residual increases cash. The identity \`net budget balance = change in Treasury cash - change in public debt\` is checked on every cycle.

The initial annual interest allocation is part of the expenditure budget. It is not yet calculated from debt stock, bond yields, or maturities. The base interest-rate assumption is therefore informational until debt-service mechanics are implemented.

## Model governance

- Deterministic state transitions: identical input state produces identical next state and ledger, excluding the report-generation timestamp.
- State validation: population, rates, budgets, balances, and category totals are checked before and after each cycle.
- Auditability: each daily report records previous and resulting state hashes and an itemised finance ledger.
- Scope discipline: approval, productivity, and confidence remain unchanged until explicit mechanisms are implemented. The model does not invent political reactions to fiscal data.
- AI separation: AI may later provide clearly labelled advice, but it must not directly write authoritative state values or accounting entries.

## Current limitations

The simulation remains a macro-level prototype. It does not yet include a complete System of National Accounts, tax bases and tax rates, a debt maturity schedule, bond issuance, public-sector balance sheets, monetary transmission, subnational budgets, regional inequality, migration, elections, parties, agent-level citizens, or causal public-service outcomes. Annual budget allocations are assumptions rather than costed departmental plans.

## Development sequence

1. Fiscal ledger and reconciliation rules. **Implemented in this release.**
2. Sectoral production, labour-market flows, and household/firm accounts.
3. Cabinet portfolios, bills, parliamentary votes, and judicial review.
4. Regions, local government, infrastructure and service delivery.
5. External states, trade flows, treaties and diplomatic events.
6. Elections, political parties, voter preferences, and public opinion.
7. Independent audit reports, stress tests, and scenario comparison.
