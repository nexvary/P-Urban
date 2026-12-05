# Test plan

| Gate | Required checks and evidence | Current evidence |
| --- | --- | --- |
| Repository bootstrap | Match the remote SHA to local HEAD. Check tracked docs, whitespace and run a redacted secret scan | Continuous workflow on each push |
| Public competition review | Cross-check official rules, organiser clarifications and the three live phase deadlines. Check relative links | Eight competition docs and deadline evidence in [source register](competition/SOURCE-REGISTER.md) |
| Private intake preflight | Hash the downloads, inspect ZIP members without extraction, report missing required files and reject malformed or ambiguous input | Six synthetic tests passed on 5 Dec 2026. Official package pending |
| Official data intake | Verify licence, exact schema, counts, hashes, missing records and provenance for official files. Preserve Train/Test boundaries | Pending authorised files |
| Baseline | Run with pinned local model in a clean environment. Verify complete IDs, answer and evidence syntax, citation locators and per-question budgets. Check missing evidence and unsupported assertions | Pending official inputs and rules clarification |
| Evaluation | Validate on permitted material. Measure retrieval, supported claims, numerical units and tolerances, inference time and memory. Record model revision and source digests | Pending reproducible baseline |
| Later municipal prototype | Test Albanian, Serbian and English. Check access controls, numerical consistency, link validity and planner review. Record baseline and consent for user evaluation | Deferred to authorised prototype phase |
