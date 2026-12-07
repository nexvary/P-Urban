# Final submission execution

## Linux recovery and qualification, 8 December 2026 (Cairo)

| Item | Observed state |
| --- | --- |
| Integration recovery base | `fc3a9687cd396db8a5308174c26d15c117d74740`, [passing CI](https://github.com/nexvary/P-Urban/actions/runs/47579783738) |
| Default branch at recovery | `70c7906115dcf776e29f8609193694e9e212c947`, [passing CI](https://github.com/nexvary/P-Urban/actions/runs/47551285484) |
| Submission validator | [validate_submission.py](../validate_submission.py) with its [test suite](../tests/test_validate_submission.py). Python 3.12.16 on Linux passed all 13 tests, including a synthetic 600-section file |
| Binder and artifacts | No Binder checkout, named evaluation file, model weights, runnable checkpoint or protected proposal v2 was recovered in the accessible Linux workspace or saved project files. Neither `ed5ec51` nor `885920a` resolved in the available repository history |
| Official inputs | The Zindi Data page was signed out. No authorised local copies were available for hashing or inspection. The earlier reported 9 Train questions, 600 Test IDs and 188 source members remain unverified in this Linux session |
| Official Train run | 0 processed in this Linux session |
| Official Test run | 0 of 600 processed (0%). Candidate, validation receipt, model usage and Zindi score are unverified |
| IEEE narrative | The latest protected draft and form copy are required for field review. Keep CVs and applicant details in team-approved storage |

## Rules that affect the run

- Use one openly available generative model with at most 3 billion parameters. Record the pinned revision and weight digest. Cap each question at 15 calls and 12,000 generated tokens, including retries, thinking and self-checks. Log any shared generative preprocessing against each question that uses it. Use authorised sources and keep Test inference-only. [Zindi rules](https://zindi.world/competitions/GenAI-for-Good-Challenge) and [staff clarification](https://zindi.world/competitions/GenAI-for-Good-Challenge/discussions/35998).
- Run with locally available inputs, weights and open-source dependencies. Keep competition inputs, generated responses, audit logs and participant files private. The specific scope of AI-assisted authoring and the permitted publication window remain unresolved. Confirm these separately before entrant publication or final narrative sign-off. [IEEE Official Rules](https://ieeeht.org/wp-content/uploads/2026/10/GenAI-for-Good-Challenge_-Cities-Edition-2026-Official-Rules.pdf) and [Zindi rules](https://zindi.world/competitions/GenAI-for-Good-Challenge).
- Keep 12 December as the internal target. On 14 December in Cairo, the recorded Zindi upload cutoff is 06:29 and the selection cutoff is 06:59. The IEEE rules independently confirm 06:59 for the narrative. The recorded Zindi times come from the 5 December live tooltip check. [Cutoff evidence](competition/DEADLINES.md).

## Resume in Linux

The next dependency is access to the team-approved Linux copy of the Binder checkout, official Zindi downloads and protected IEEE working files. Check the existing private inventory receipt if provided. Verify the six small official files and source archive against the official download and manifest before running. Zindi staff confirmed the 437.5 MB file listed as `SRC_535ab8cab643__3dbag_page_a.json` is the source ZIP. Verify its format and contents before assigning it the local name `SourceMaterials.zip`. Stream SHA-256 checks and compare member hashes with the manifest. [Zindi Data](https://zindi.world/competitions/GenAI-for-Good-Challenge/data) and [staff archive clarification](https://zindi.world/competitions/GenAI-for-Good-Challenge/discussions/36608).

Once the inputs and Binder are available, verify the authorised sample first and run all available Train examples. Record accuracy and evidence failures. Freeze the first reproducible model and pipeline revision, then process Test with durable per-question checkpoints. Record each approved source, evidence locator, execution status and model usage. Preserve the identified Test order, verify the 600 sections, and review explicit abstentions for insufficient evidence. The validator emits a separate list of empty fields even on a structurally valid file.

```bash
python3 -m unittest discover -s tests -v
python3 validate_submission.py --test /path/to/Test.csv \
  --template /path/to/SampleSubmission.md \
  --submission /path/to/Submission.md --report /path/to/validation.json
```

The public branch contains the validator and administrative documentation. Preserve the submission Markdown, private narrative and its attachments, eligible source code, environment and model pins, evidence and model-budget logs, exception list, reproduction commands and `SHA256SUMS` in team-approved storage. For Zindi, the team lead uploads the single UTF-8 Markdown file, verifies processing and selects up to the two qualifying entries within the published rules. The team reviews and submits its narrative via the IEEE Funding Portal. [Zindi submission instructions](https://zindi.world/competitions/GenAI-for-Good-Challenge/discussions/35943) and [IEEE FAQ](https://ieeeht.org/wp-content/uploads/2026/11/FAQ-_-GenAI-for-Good-Challenge_-Cities-Edition.pdf#page=5).
