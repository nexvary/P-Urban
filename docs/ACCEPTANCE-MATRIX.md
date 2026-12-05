# Acceptance matrix

| ID | Acceptance evidence | Status |
| --- | --- | --- |
| BOOT-01 | Core files, Git whitespace, Gitleaks, matching remote ref and [successful GitHub Actions](https://github.com/nexvary/P-Urban/actions/runs/47484635720) | VERIFIED |
| RULE-01 | Source register with primary links, verified platform cutoffs and tracked gated evidence | PARTIAL |
| REUSE-01 | Read-only snapshots and verified [reuse decisions](reuse/REUSE-MATRIX.md). No imported code | VERIFIED |
| DATA-01 | Owner reports 188/188 source members verified on Windows. Existing receipt and actual schema await authorised device access | PARTIAL |
| FORMAT-01 | [Standalone validator](SUBMISSION-VALIDATOR.md) passed 13 synthetic tests, including 600 sections. Direct runs returned 0 for the complete fixture and 1 for structural errors. On Windows the official sample and a populated synthetic fixture each passed all 600 sections. A modified Evidence heading was rejected. Validation of the actual candidate remains pending | PARTIAL |
| BASE-01 | Starter notebook reviewed and format adapted. Nine synthetic tests passed. Official sample, Train run and quality measures pending | PARTIAL |
| PROP-01 | Verified Question List and protected v2. All 37 printed fields mapped mechanically. Internal diagram and combined CV pass local file checks. Actual answers, outstanding role allocations, authoring rules and portal attachment verification pending | PARTIAL |
| QUAL-01 | Official eligibility, submission and results | NOT_STARTED |
