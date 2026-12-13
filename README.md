# Republic of Veyra

**A continuously operated, auditable digital-state simulation.**

Veyra is a fictional federal parliamentary republic. Its institutions, population, economy and external relations evolve through deterministic simulation cycles executed by GitHub Actions.

> **Simulation notice:** Veyra, its institutions, citizens, currency and events are fictional. All figures are model outputs or explicitly declared scenario assumptions, not real-world economic data.

## Current state

- State: Founding phase
- Government: Federal parliamentary republic
- Economic system: Mixed-market economy
- Currency: Veyran Crown (VCR)
- Simulation clock: One national day per successful cycle
- Fiscal system: Itemised revenue and expenditure categories with a daily Treasury ledger
- Economic model: Three-sector value-added accounts and labour-market aggregates
- Institutions: Provisional cabinet design, legislature blueprint, independent offices and evidence-gated legislation
- Federation: Six proposed federal units with reconciling regional population, output and employment accounts

## Run locally

Requires Python 3.11+; no third-party packages are needed.

\`\`\`bash
python -m simulation.engine
python -m unittest discover -s tests -v
\`\`\`

## Automation

The \`National cycle\` workflow runs daily and can also be started manually. It validates the state, advances one simulated day, writes a daily report and commits the resulting state and report. The workflow is a scheduled job, not a continuously running server; GitHub may delay scheduled runs or disable schedules under repository inactivity policies. The authoritative clock is the recorded simulation day, not wall-clock time.

The \`Deploy national portal\` workflow publishes the static site in \`website/\` through GitHub Pages. One initial repository setting is required; see [portal deployment](docs/portal-deployment.md).

## Fiscal integrity

- Revenue and expenditure are itemised and reconcile to their annual totals.
- Daily accruals account for leap years and have no annual rounding drift.
- Deficits use Treasury cash before new borrowing; surpluses repay debt before cash accumulates.
- Every daily report records opening and closing balances, daily categories, financing flows and state hashes.
- The Treasury ledger checks its financing identity each cycle.

## Governance and integrity

- The institutional register distinguishes proposed offices from constituted institutions; no ministers, MPs or judges are presented as appointed.
- Bills cannot skip stages: introduction requires full text and a fiscal assessment; passage requires a quorate recorded vote; commencement requires presidential assent and a date.
- The founding legislative register contains no bills and confers no legal effect on drafts.

- The engine is deterministic for a given state and cycle, apart from the report timestamp.
- State transitions and assumptions are documented and tested.
- AI-generated figures are not accepted as accounting data or authoritative state changes.
- Constitutional and engine changes remain reviewable code changes.

See [the constitution](government/constitution.md), [institutions and legislative procedure](docs/institutions-and-legislation.md), [federal structure](docs/federal-structure.md), [operating model](docs/operating-model.md), [economic model](docs/economic-model.md), [fiscal framework](docs/fiscal-framework.md) and [audit policy](governance/audit-policy.md).
