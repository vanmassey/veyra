# Operating model — initial release

## Clock

One successful national-cycle workflow advances the simulation by exactly one day. The GitHub schedule is a trigger, not the authoritative clock. The authoritative clock is `state/national.json`.

## Initial macroeconomic assumptions

The founding state is seeded with fictional baseline values. They are illustrative parameters, not forecasts or claims about a real country.

| Variable | Initial value |
|---|---:|
| Population | 1,250,000 |
| Nominal GDP | VCR 42.0bn |
| Annual real growth assumption | 1.8% |
| Annual inflation assumption | 2.4% |
| Unemployment | 6.5% |
| Annual revenue | VCR 8.4bn |
| Annual spending | VCR 8.9bn |
| Public debt | VCR 12.6bn |
| Treasury cash | VCR 4.2bn |

## Current limitations

This is the foundation, not yet a full macroeconomic model. The first engine accrues annual revenue and spending evenly across 365 days and applies simplified growth assumptions. It does not yet model sectoral production, household consumption, monetary transmission, regional inequality, migration, election behaviour or agent-level citizens.

## Planned model extensions

1. Accounting ledger with revenue and expenditure categories.
2. Sectoral national accounts and labour market.
3. Households, firms and regional population cohorts.
4. Cabinet portfolios, bills, parliamentary votes and judicial review.
5. External states, trade flows, treaties and diplomatic events.
6. Elections and political parties with reproducible voter preferences.
7. Independent audits, scenario tests and public statistics.
