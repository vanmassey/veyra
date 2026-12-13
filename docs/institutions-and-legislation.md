# Institutions and legislative procedure

## Founding status

Veyra is a fictional federal parliamentary republic in its founding phase. The institutional directory is a constitutional design, not a claim that the organs are already operating. The Presidency and prime minister's office are shown as unfilled/caretaker placeholders; eight ministerial portfolios are specified but unappointed. The National Assembly has a design target of 120 seats, but has no members and no enacted electoral law. Courts, the Electoral Commission, Auditor-General and Statistics Office are not yet constituted or operational.

This distinction matters: a directory of proposed institutions is not evidence of a functioning state. The national portal and daily economic model label this status plainly.

## Executive

The provisional cabinet design has eight portfolios: Finance and the Treasury; Economy, Industry and Trade; Interior and Federal Affairs; Health and Social Protection; Education and Skills; Infrastructure and Transport; Defence and National Security; and Foreign Affairs. Their responsibilities are declared in `config/institutions.json`. No individual ministers are invented or treated as appointed.

## Legislature

The proposed National Assembly is unicameral with a design target of 120 seats. Its electoral law, membership, party system and committee operations remain unestablished. Five standing committees are proposed in the institutional configuration. The ordinary-bill rule is a majority of votes for versus against, with a quorum of at least 61 members present. Abstentions count towards presence but not as votes for or against. Constitutional amendments require at least two-thirds of the full authorised membership, subject to constitutional review.

These are fictional design parameters. They are not yet operational rules because the Assembly is not constituted.

## Bill lifecycle

The software supports the following evidence-gated states:

`draft -> introduced -> committee_review -> reported -> passed/rejected -> assented -> in_force`

A bill may be withdrawn before passage. An introduced bill requires a sponsor, full text, a fiscal assessment and an introduction date. Committee review requires a committee assignment and referral date. A published committee report is mandatory before a floor vote. Passage or rejection requires a dated recorded vote, attendance tally and quorum. A passed bill then requires recorded presidential assent and a commencement date before it can enter into force.

The governance module rejects skipped stages, missing evidence, invalid tally arithmetic, a non-quorate vote, a vote inconsistent with the claimed outcome, assent before the vote, and commencement before assent. These controls do not themselves create laws: the register currently contains zero bills. State-changing legislative events must be recorded as evidence-backed transitions.

## Separation of powers and audit

The judiciary is separately modelled and independent by constitutional requirement. The Auditor-General and Electoral Commission are listed as independent offices, but are unfilled/unconstituted. The executive cannot silently alter a bill's parliamentary vote or judicial status. Future judicial review should be implemented as a separate process, not a flag controlled by the sponsoring ministry.

## Next steps

1. Enact an electoral law and define registration, districts, ballot structure and seat allocation.
2. Establish an independent Electoral Commission and a reproducible election procedure.
3. Constitute the Assembly and record members and party affiliation from election results.
4. Appoint the President, Prime Minister and ministers through documented constitutional procedures.
5. Establish judicial appointments, court jurisdiction and review procedure.
6. Connect enacted appropriations to the Treasury's budget ledger, with ex ante spending authority checks.
