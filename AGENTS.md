# P-Urban engineering handbook

## Project identity

Pristina Urban Intelligence is an independent project for the Pristina transit route review use case of the IEEE GenAI for Good Challenge: Cities Edition. Its prospective users are municipal mobility planners and authorised transit staff. The public GitHub repository is [nexvary/P-Urban](https://github.com/nexvary/P-Urban). Planners retain responsibility for operational decisions.

## Engineering principles

- **Completion before expansion.** Close evidence and submission gates before adding platform features.
- **Evidence before claims.** Cite rules, source versions, tests and exact Git revisions.
- **Reproducibility.** Pin dependencies, model revision and input digests. Record seeds, runtime and hardware.
- **Security and privacy by design.** Keep restricted datasets, credentials and private audit evidence out of Git. Review access, logs and release contents.
- **Responsible AI and human oversight.** Ground outputs in sources, disclose gaps and require planner judgement.
- **Open-source compliance and provenance.** Record licences and attribution per component and source. Confirm the publication window with the organisers before publishing entrant materials.

## Current project state

See [implementation status](docs/IMPLEMENTATION-STATUS.md), [acceptance](docs/ACCEPTANCE-MATRIX.md), and [handover](docs/HANDOVER.md). The first milestone bootstraps a public repository for project administration. GitHub determines the current remote SHA and CI for the current commit. Persist the most recent prior verified SHA and run in the handover after each cycle. The main SHA used for the standalone validator branch is `70c7906115dcf776e29f8609193694e9e212c947` with [successful CI](https://github.com/nexvary/P-Urban/actions/runs/47551285484). The Zindi roster has two accepted teammates and no pending invitations. Full eligibility and qualification remain pending.

## Master roadmap

[Master roadmap](docs/MASTER-ROADMAP.md) defines stages, dependencies, deliverables, exit tests and successors. Priorities run from eligibility and timelines (P0), to runnable evaluation (P1), correctness (P2), validation (P3), reproducibility (P4), proposal (P5), prototype (P6), and field deployment (P7).

## Task queue

| ID | Priority | Description and dependency | Acceptance and required verification | Evidence | Status | Next action |
| --- | --- | --- | --- | --- | --- | --- |
| BOOT-01 | P0 | Initialise public repository | Publish administration files and verify GitHub SHA and CI | Matching remote SHA and successful GitHub Actions run in handover | VERIFIED | Recheck after changes |
| RULE-01 | P0 | Read official competition material | Register public sources and unresolved items with impact | Public rules, official brief, organiser answers and live Zindi close tooltip | PARTIAL | Resolve authoring rights and confirm the exact team-freeze time |
| REUSE-01 | P0 | Review four named repositories with read access | Pin inspected revisions and record licence disposition | Public reuse summary and internal snapshot audit | VERIFIED | Carry forward independent implementation decisions |
| DATA-01 | P1 | Intake authorised competition files after RULE-01 | Produce inventory, hashes, data dictionary and schema/quality checks | Owner reports Windows PASS with 188 matched source files, nine Train cases and 600 ordered Test IDs. Existing receipt is on the participant device | PARTIAL | Open the receipt and compare actual files on the authorised Windows device |
| PROP-01 | P5 | Prepare Pristina narrative against the brief | English draft and Arabic review mapped to actual form, verified team facts and funding terms | Question List and English v2 verified. Private 37-field review and diagram prepared. Combined team CV verified locally within limit | PARTIAL | Confirm outstanding role allocation and writing guidance, then count exact field answers |
| FORMAT-01 | P1 | Check preflight structure on synthetic fixtures | Pass ID coverage, order, UTF-8 and Evidence checks on a 600-section fixture and reject invalid fixtures | The [standalone validator](docs/SUBMISSION-VALIDATOR.md) passed 13 synthetic tests and accepted 600 sections against the official sample on Windows. A modified Evidence heading failed validation | PARTIAL | Run the validator against the actual candidate |
| BASE-01 | P1 | Build runnable assessment after DATA-01 and rule clearance | Validate clean rerun, provenance, model budget and full delivery format | Starter notebook statically reviewed. Adapted private preflight passed nine synthetic tests | PARTIAL | Bind approved package files and manifests on Windows, qualify the run, then evaluate nine Train cases |

Supported statuses are NOT_STARTED, IN_PROGRESS, PARTIAL, IMPLEMENTED, VERIFIED, BLOCKED, FAILED and DEFERRED. VERIFIED requires observed acceptance evidence.

## Next action

Use Linux for the competition run. See [final submission execution](docs/FINAL-SUBMISSION-EXECUTION.md) for the recovered integration base, tests, evidence and current blockers. The validator passed all 13 tests on Linux. The official inputs, private Binder checkout and protected Pristina draft are unavailable in this Linux workspace. Resume from verified team-approved copies, validate the official sample, then run Train and freeze a baseline for the full Test batch. The prior Windows checks are historical evidence. No official questions have been processed in this Linux session.

## Session recovery protocol

1. Read AGENTS.md, the acceptance matrix and handover in full.
2. Inspect local status, history, current branch and remote refs. Compare local HEAD and GitHub's branch SHA.
3. Check the last test evidence and GitHub Actions run for the exact SHA.
4. Find open tasks and resume from Next Action. Reopen VERIFIED work only with a recorded reason.
5. Record changes to the engineering plan in the decision log.

## Update policy

After each milestone, record the state, tests, evidence, blockers and next task in this file and the acceptance matrix. Verify the remote ref and CI after push. A commit cannot record its own SHA. Keep a link to the current GitHub history and record the last verified SHA and CI result in the next update.

Owner approval is required for paid resources, an existing licence change, release of personal or confidential data, formal contest submission, legal or financial agreements, ownership changes, sensitive credentials and production infrastructure changes.
