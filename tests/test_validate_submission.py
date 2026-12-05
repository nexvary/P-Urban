import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "validate_submission.py"


def make_inputs(directory, count=600, *, bare=False):
    directory.mkdir(parents=True, exist_ok=True)
    paths = [directory / name for name in ("Test.csv", "SampleSubmission.md", "Submission.md")]
    identifiers = [f"T{index:04d}" for index in range(1, count + 1)]
    # Deliberately use a different CSV order to exercise the template's order.
    paths[0].write_bytes(
        ("\ufeffQuestion_ID,Prompt\r\n" + "".join(
            f'{identifier},"مثال, اصطناعي"\r\n' for identifier in reversed(identifiers)
        )).encode("utf-8")
    )
    template, submission = ["# Synthetic preflight\n"], ["# Synthetic preflight\n"]
    for identifier in identifiers:
        heading = f"## {identifier}" if bare else f"## Question ID: {identifier}"
        template.append(f"{heading}\n\n### Answer\n\n### Evidence\n")
        submission.append(f"{heading}\n\n### Answer\nRéponse اصطناعية.\n\n"
                          f"### Evidence\n- Synthetic source for {identifier}\n")
    paths[1].write_text("\n".join(template), encoding="utf-8")
    paths[2].write_bytes(("\ufeff" + "\n".join(submission)).replace("\n", "\r\n").encode("utf-8"))
    return paths


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="P-Urban validator ")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.test, self.template, self.submission = make_inputs(self.directory, 3)
        self.report = self.directory / "validation.json"

    def run_validator(self, *args):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--test", str(self.test),
             "--template", str(self.template), "--submission", str(self.submission),
             "--report", str(self.report), *args],
            capture_output=True, text=True, check=False,
        )
        self.assertTrue(self.report.exists(), completed.stderr)
        return completed.returncode, json.loads(self.report.read_text(encoding="utf-8"))

    def replace(self, path, old, new):
        text = path.read_text(encoding="utf-8-sig")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_valid_600_sections_with_bom_crlf_and_template_order(self):
        self.test, self.template, self.submission = make_inputs(self.directory)
        status, result = self.run_validator()
        self.assertEqual(status, 0)
        self.assertTrue(result["structurally_valid"])
        for key in ("expected_sections", "template_sections", "submission_sections"):
            self.assertEqual(result[key], 600)
        for key in ("structural_errors", "empty_answers", "empty_evidence"):
            self.assertEqual(result[key], [])

    def test_bare_ids_and_evidence_markers(self):
        self.test, self.template, self.submission = make_inputs(self.directory, 2, bare=True)
        for path in (self.template, self.submission):
            text = path.read_text(encoding="utf-8-sig")
            path.write_text(text.replace("### Evidence", "**Evidence:**"), encoding="utf-8")
        self.replace(self.submission, "**Evidence:**\n- Synthetic source for T0001",
                     "**Evidence:** Synthetic source for T0001")
        status, result = self.run_validator()
        self.assertEqual(status, 0)
        self.assertEqual(result["submission_sections"], 2)
        self.assertEqual(result["empty_evidence"], [])

    def test_missing_duplicate_and_extra_ids_with_locations(self):
        self.replace(self.submission, "## Question ID: T0002", "## Question ID: T0001")
        self.replace(self.submission, "## Question ID: T0003", "## Question ID: EXTRA-1")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual(result["submission_sections"], 3)
        errors = {item["code"]: item for item in result["structural_errors"]}
        self.assertEqual(set(errors), {"missing_id", "duplicate_id", "extra_id"})
        self.assertEqual(errors["duplicate_id"]["first_line"], 3)
        self.assertEqual(errors["duplicate_id"]["line"], 11)
        self.assertEqual(errors["extra_id"]["line"], 19)
        self.assertIsNone(errors["missing_id"]["line"])
        missing = {item["id"]: item["template_line"] for item in result["structural_errors"]
                   if item["code"] == "missing_id"}
        self.assertEqual(missing, {"T0002": 9, "T0003": 15})

    def test_out_of_order(self):
        self.replace(self.submission, "## Question ID: T0001", "## Question ID: SWAP")
        self.replace(self.submission, "## Question ID: T0002", "## Question ID: T0001")
        self.replace(self.submission, "## Question ID: SWAP", "## Question ID: T0002")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual([error["code"] for error in result["structural_errors"]], ["out_of_order"])
        self.assertEqual(result["structural_errors"][0]["line"], 11)

    def test_missing_duplicate_and_wrong_style_evidence(self):
        self.replace(self.submission, "### Evidence\n- Synthetic source for T0001",
                     "- Synthetic source for T0001")
        self.replace(self.submission, "### Evidence\n- Synthetic source for T0002",
                     "### Evidence\n- Synthetic source for T0002\n### Evidence")
        self.replace(self.submission, "### Evidence\n- Synthetic source for T0003",
                     "#### Evidence\n- Synthetic source for T0003")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual({error["code"] for error in result["structural_errors"]},
                         {"missing_evidence_heading", "duplicate_evidence_heading",
                          "unexpected_heading", "expected_heading"})

    def test_evidence_in_wrong_position(self):
        self.replace(self.submission, "### Answer\nRéponse اصطناعية.\n\n### Evidence",
                     "### Evidence\n\n### Answer\nRéponse اصطناعية.")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertTrue(result["structural_errors"])

    def test_empty_fields_are_reported_separately_with_exit_zero(self):
        self.replace(self.submission, "Réponse اصطناعية.", "   ")
        self.replace(self.submission, "- Synthetic source for T0002", "<!-- still empty -->\n\n---")
        status, result = self.run_validator()
        self.assertEqual(status, 0)
        self.assertEqual(result["structural_errors"], [])
        self.assertEqual([(item["id"], item["line"]) for item in result["empty_answers"]],
                         [("T0001", 5)])
        self.assertEqual([(item["id"], item["line"]) for item in result["empty_evidence"]],
                         [("T0002", 16)])

    def test_content_can_quote_headers_in_fences_or_comments(self):
        self.replace(self.submission, "Réponse اصطناعية.",
                     "```markdown\n## Question ID: T0002\n### Evidence\n```\n"
                     "<!--\n## Question ID: NOT-REAL\n### Evidence\n-->\n"
                     "> ### Evidence")
        status, result = self.run_validator()
        self.assertEqual(status, 0)
        self.assertEqual(result["submission_sections"], 3)

    def test_invalid_utf8_reports_line_and_byte_offset(self):
        self.submission.write_bytes(b"first line\r\nbad \xff\r\n")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        error = result["structural_errors"][0]
        self.assertEqual((error["code"], error["line"], error["byte_offset"]), ("invalid_utf8", 2, 16))
        self.assertIsNone(result["submission_sections"])

    def test_markdown_control_character_and_unclosed_fence(self):
        with self.submission.open("ab") as file:
            file.write(b"\n```text\nraw\x00\n")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual({error["code"] for error in result["structural_errors"]},
                         {"invalid_markdown_character", "unclosed_fence"})

    def test_invalid_reference_inputs(self):
        self.replace(self.template, "## Question ID: T0002", "## Question ID: T0001")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual({error["code"] for error in result["structural_errors"]},
                         {"duplicate_id", "missing_id"})
        self.assertIsNone(result["submission_sections"])

    def test_ambiguous_csv_column_can_be_selected(self):
        self.test.write_text("ID,Question_ID\nX,T0001\nY,T0002\nZ,T0003\n", encoding="utf-8")
        status, result = self.run_validator()
        self.assertEqual(status, 1)
        self.assertEqual(result["structural_errors"][0]["code"], "invalid_id_column")
        status, result = self.run_validator("--id-column", "Question_ID")
        self.assertEqual(status, 0)

    def test_report_cannot_overwrite_input(self):
        self.report = self.submission
        original = self.submission.read_bytes()
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--test", str(self.test), "--template", str(self.template),
             "--submission", str(self.submission), "--report", str(self.report)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(self.submission.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
