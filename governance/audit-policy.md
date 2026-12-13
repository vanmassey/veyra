# Audit and control policy

1. Validate all authoritative JSON before and after every state transition.
2. Reject negative treasury cash, impossible population values and non-finite economic indicators.
3. Record the previous-state hash, resulting-state hash, cycle number and timestamp in each report.
4. Keep the simulation engine deterministic: no unseeded randomness and no network-dependent state mutation.
5. Do not allow report-generation text to modify authoritative JSON.
6. All code changes are version-controlled; constitutional and financial rule changes require human review.
7. Failed validation must fail the workflow before committing state.
8. This project is a fictional simulation. Never connect it to real financial accounts, public services or operational infrastructure.
