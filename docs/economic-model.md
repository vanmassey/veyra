# Sectoral economic model

## Scope

Veyra uses a three-sector value-added model. Sector balances are fictional scenario data, not measured accounts for any actual country. The model is intentionally small enough to inspect and reproduce.

## Founding sector accounts

| Sector | Initial nominal value added | GDP share | Annual real growth | Employment share |
|---|---:|---:|---:|---:|
| Agriculture | VCR 3.36bn | 8% | 1.50% | 6% |
| Industry | VCR 11.76bn | 28% | 2.00% | 24% |
| Services | VCR 26.88bn | 64% | 1.75% | 70% |
| **Total** | **VCR 42.00bn** | **100%** | **1.80% weighted** | **100%** |

The accounts are defined as sectoral value added, not gross sales or gross output. This avoids counting intermediate inputs multiple times when the sectors are summed into GDP.

## Production and prices

Each sector has a fixed annual real-growth assumption. Daily nominal value added is updated by compounding that sector's real-growth factor and the common annual inflation factor over the actual calendar year. Nominal GDP is always the exact integer sum of the sector values. The aggregate real-growth statistic is the previous-period value-added-weighted mean of the sector growth assumptions; sector weights can therefore change over time.

The model uses one economy-wide inflation assumption. It does not yet have sector-specific prices, input-output tables, capital formation, inventories, productivity drivers, or expenditure/income-side GDP reconciliation.

## Labour market

Working-age population is derived from total population and the working-age share. The labour force is derived from working-age population and labour-force participation. Employment and unemployment are then derived from the declared unemployment-rate assumption.

Workers are allocated to sectors using fixed employment shares. Rounding is reconciled by assigning the residual workers to the final sector, so sector employment always sums to total employment.

This is an accounting distribution, not a jobs model. Sector growth does not yet create vacancies or unemployment changes. Labour participation, wages, hours, skills, migration, and occupational transitions are not modelled.

## Initial derived labour-market scale

Using the founding assumptions, Veyra has approximately 800,000 working-age residents, 576,000 people in the labour force, 538,560 employed people, and 37,440 unemployed people. These figures are derived from the fictional starting population and rates; they are not a survey or forecast.

## Validation rules

- Sector value added must be positive and sum exactly to nominal GDP.
- Sector real-growth assumptions must be finite and greater than -100%.
- Employment shares must each be between 0% and 100% and sum to 100% within floating-point tolerance.
- Sector employment counts in a daily report must sum exactly to total employment.
- Sector output and employment identities are covered by automated tests.

## Next development

The next economic stage should replace fixed employment shares and static unemployment with explicit labour demand, wages, household income and consumption, firm investment, and sector-specific productivity. Each mechanism should be added only with a documented causal rule and a testable accounting identity.
