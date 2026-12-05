# P-Urban submission validator

Run from the repository root with Python 3.10 or later. The script uses the Python standard library and reads local files.

```powershell
python validate_submission.py --test Test.csv --template SampleSubmission.md --submission Submission.md --report validation.json
```

Relative paths resolve from the current directory. In PowerShell, wrap absolute paths with spaces in quotes, for example `--test "C:\P-Urban data\Test.csv"`. The report directory must already exist. The output path must differ from every input path.

The CSV determines the ID set and expected section count. The Markdown sample determines section order and heading layout. The script recognizes CSV headers such as `ID`, `Question_ID`, `TestID`, `UniqueID` and `QID`, ignoring case and punctuation in header matching. It also accepts a single-column CSV. Use `--id-column "Exact header"` to select another header or resolve ambiguity. IDs are case-sensitive tokens.

The template should use top-level, unindented hash headings with a consistent level and ID wrapper, such as `## T0001` or `## Question ID: T0001`. The script derives the level and wrapper from template headings containing CSV IDs. Within each section, it checks the template's heading sequence. Evidence can be a hash heading such as `### Evidence` or a template label such as `**Evidence:**` or `Evidence:`. An Answer heading or label is optional and follows the same rules. The scanner treats headings in fenced code and block comments as content. UTF-8 with or without a BOM and Windows CRLF line endings are supported. This is a validator for the supported template layout. Test it against the authorized sample on Windows to confirm that layout.

The UTF-8 JSON report gives the expected, template and submission section counts. A count is `null` when the relevant input could not be evaluated. `structural_errors` lists errors with input paths and one-based lines where available. A missing section has a reference line in the CSV and, where available, in the template. `empty_answers` and `empty_evidence` list the ID and heading line of each empty block. The completeness check treats whitespace, comments, thematic breaks and empty list markers as empty. The report covers structure and completeness. Response correctness and evidence sufficiency require separate review.

| Exit code | Meaning |
| --- | --- |
| 0 | The structure passed. Review both lists of empty blocks. |
| 1 | The report contains structural errors. |
| 2 | Command-line usage or report output failed. |

## Synthetic verification

```powershell
python -m unittest discover -s tests -v
```

The tests generate their own CSV, template and submissions, including a 600-ID fixture with the CSV in reverse template order. They exercise the command through temporary paths containing spaces. The suite verifies a complete submission, ID coverage and order, Evidence heading placement, reporting of empty blocks, UTF-8 failures, and input-file protection.

A Python 3.12 run passed all 13 tests. Two direct invocations of the documented command produced these results on synthetic data.

| Fixture | Expected sections | Found sections | Structural errors | Empty answers | Empty evidence | Exit code |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete | 600 | 600 | 0 | 0 | 0 | 0 |
| Altered | 600 | 600 | 5 | 1 | 1 | 1 |

The altered file had a duplicate ID on line 11, an extra ID on line 19, two missing IDs, and a missing Evidence heading in the section on line 27. The report listed the empty answer on line 5 and empty Evidence block on line 39 separately.
