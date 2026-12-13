# Operating model — founding release

## Clock and authority

One successful national-cycle workflow advances the simulation by exactly one day. The GitHub schedule is a trigger, not the authoritative clock. \`state/national.json\` is authoritative. Each cycle validates the state, computes one transition, writes one immutable daily report, and commits the new state and report.

## Founding macroeconomic assumptions

All values below are fictional scenario inputs, not real-world data or forecasts.

| Variable | Initial value |
|---|---:|
| Population | 1,250,000 |
| Nominal GDP | VCR 42.0bn |
| Aggregate real growth (initial weighted rate) | 1.8% |
| Annual inflation assumption | 2.4% |
| Annual natural population growth assumption | 0.6% |
| Unemployment | 6.5% |
| Annual revenue | VCR 8.4bn |
| Annual spending | VCR 8.9bn |
| Public debt | VCR 12.6bn |
| Treasury cash | VCR 4.2bn |

## Economic and fiscal mechanics

Nominal GDP is the sum of value added in agriculture, industry, and services. Each sector has a declared real-growth assumption and a fixed employment share; the common inflation assumption converts real sector growth into nominal value added. The aggregate real-growth rate is calculated from sector value-added weights. Labour-force and employment counts are derived from population, working-age share, participation, and the fixed unemployment assumption. Population changes only through the declared natural-growth assumption. Migration, dynamic hiring and firing, household demand, and firm investment are not yet represented. See the [sectoral economic model](economic-model.md).

The budget is itemised into revenue and expenditure categories. Daily category accruals use the actual 365- or 366-day calendar year and cumulative integer allocation, so category totals reconcile exactly over a complete year. Every report publishes an itemised daily Treasury ledger.

Deficits draw on Treasury cash first; only an uncovered deficit creates new borrowing. Surpluses repay debt first; only the residual increases cash. The identity \`net budget balance = change in Treasury cash - change in public debt\` is checked on every cycle.

The initial annual interest allocation is part of the expenditure budget. It is not yet calculated from debt stock, bond yields, or maturities. The base interest-rate assumption is therefore informational until debt-service mechanics are implemented.

## Constitutional institutions

The founding institutional register defines eight proposed ministerial portfolios, a unicameral National Assembly with a 120-seat design target, two proposed courts, and independent audit, election and statistics offices. They are explicitly marked unappointed or not constituted. The proposed Assembly has no elected members because no electoral law or election has yet been enacted.

Legislation uses an evidence-gated lifecycle: draft, introduced, committee review, committee report, floor vote, presidential assent and commencement. Introduction requires full bill text, a sponsor and a fiscal assessment. A floor vote requires a dated attendance and vote tally that reaches quorum; a passed bill must then receive presidential assent and a commencement date. The register begins with zero bills. See [institutions and legislative procedure](institutions-and-legislation.md).

## Federal and regional accounts

The federal design currently contains six proposed units. Regional population shares sum to 100%; each national sector's value added and employment are allocated across the six units using published configuration shares. The national report includes regional population, sector accounts, employment, nominal GDP and GDP per capita. Integer allocation residuals are assigned to the final unit, so regional sums exactly match national totals. These are scenario distributions, not measured regional statistics. No regional capitals, boundaries, governments, regional budgets, migration or commuting flows are modelled yet. See [federal structure](federal-structure.md).

## Model governance

- Deterministic state transitions: identical input state produces identical next state and ledger, excluding the report-generation timestamp.
- State validation: population, rates, budgets, balances, and category totals are checked before and after each cycle.
- Auditability: each daily report records previous and resulting state hashes and an itemised finance ledger.
- Scope discipline: approval, productivity, and confidence remain unchanged until explicit mechanisms are implemented. The model does not invent political reactions to fiscal data.
- AI separation: AI may later provide clearly labelled advice, but it must not directly write authoritative state values or accounting entries.

## Current limitations

The simulation remains a macro-level prototype. It does not yet include a complete System of National Accounts, tax bases and tax rates, a debt maturity schedule, bond issuance, public-sector balance sheets, monetary transmission, subnational budgets, regional inequality, migration, dynamic employment transitions, elections, parties, agent-level citizens, or causal public-service outcomes. Annual budget allocations are assumptions rather than costed departmental plans.

## Development sequence

1. Fiscal ledger and reconciliation rules. **Implemented in this release.**
2. Three-sector value-added and labour-market aggregates. **Implemented in this release.**
3. Labour demand, wages, household and firm accounts, and productivity drivers.
4. Cabinet portfolios, bills, parliamentary votes, and judicial review.
5. Regions, local government, infrastructure and service delivery.
6. External states, trade flows, treaties and diplomatic events.
7. Elections, political parties, voter preferences, and public opinion.
8. Independent audit reports, stress tests, and scenario comparison.
