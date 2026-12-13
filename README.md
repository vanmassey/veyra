# Republic of Veyra

**A continuously operated, auditable digital-state simulation.**

Veyra is a fictional federal parliamentary republic. Its government, population, economy and external relations evolve through deterministic simulation cycles executed by GitHub Actions.

> **Simulation notice:** Veyra, its institutions, citizens, currency and events are fictional. All figures are model outputs, not real-world economic data.

## Current state

- State: Founding phase
- Government: Federal parliamentary republic
- Economic model: Mixed-market economy
- Currency: Veyran Crown (VCR)
- Simulation clock: One national day per successful cycle

## Run locally

Requires Python 3.11+; no third-party packages are needed.

```bash
python -m simulation.engine
python -m unittest discover -s tests -v
```

## Automation

The `National cycle` workflow runs daily and can also be started manually. It validates the state, advances one simulated day, writes a daily report and commits the resulting state.

GitHub Actions is a scheduled job runner, not a continuously running server. Scheduled execution may be delayed or disabled by GitHub inactivity policies. The simulation therefore advances by recorded cycles, not wall-clock time.

## Governance and integrity

- The simulation engine is deterministic for a given state and cycle.
- Every cycle records its inputs, outputs and resulting state.
- Treasury arithmetic is explicit; no AI-generated figures are accepted as accounting data.
- AI may later advise institutions, but it must not directly alter authoritative state.
- Changes to constitutional rules and engine logic are reviewed as code.

See [the constitution](government/constitution.md), [operating model](docs/operating-model.md) and [audit policy](governance/audit-policy.md).
