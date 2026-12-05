"""Validate a P-Urban submission against a local CSV and Markdown template."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from difflib import SequenceMatcher
import io
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


ATX = re.compile(r"^(#{1,6})(?:[ \t]+(.*)|$)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
LABEL = re.compile(
    r"^(?:(\*\*|__)(Answer|Evidence)(:?)\1(:?)|(Answer|Evidence):)(?:[ \t]+(.*)|$)",
    re.IGNORECASE,
)
IDENTIFIER = r"[\w][\w./:-]*"
EMPTY_MARKDOWN_LINE = re.compile(r"\s*(?:(?:-\s*){3,}|(?:\*\s*){3,}|(?:_\s*){3,}|[-*+]|\d+[.)])?\s*")
ID_COLUMNS = {"id", "questionid", "testid", "uniqueid", "qid"}


@dataclass(frozen=True)
class Heading:
    line: int
    style: str
    title: str
    inline_content: str = ""

    @property
    def signature(self):
        return self.style, self.title

    @property
    def label(self):
        return self.title.rstrip(":").casefold()


@dataclass
class Section:
    identifier: str
    heading: Heading
    end: int
    headings: list[Heading]


class Report:
    def __init__(self, test, template, submission):
        self.data = {
            "inputs": {"test": str(test), "template": str(template), "submission": str(submission)},
            "expected_sections": None,
            "template_sections": None,
            "submission_sections": None,
            "structural_errors": [],
            "empty_answers": [],
            "empty_evidence": [],
        }

    def error(self, code, path, line, message, **context):
        self.data["structural_errors"].append({
            "code": code, "file": str(path), "line": line, "message": message, **context
        })

    def empty(self, field, path, line, identifier):
        self.data[field].append({"file": str(path), "line": line, "id": identifier})


def read_utf8(path, report):
    try:
        raw = path.read_bytes()
    except OSError as exc:
        report.error("read_error", path, None, str(exc))
        return None
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        line = len(re.findall(rb"\r\n|\r|\n", raw[:exc.start])) + 1
        last_break = max(raw.rfind(b"\r", 0, exc.start), raw.rfind(b"\n", 0, exc.start))
        report.error("invalid_utf8", path, line, "Invalid UTF-8 byte sequence.",
                     byte_offset=exc.start, byte_column=exc.start - last_break)
        return None
    return text.replace("\r\n", "\n").replace("\r", "\n")


def read_ids(path, text, report, column_name):
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    ids = {}
    try:
        header = next(reader, None)
        if not header:
            report.error("missing_csv_header", path, 1, "Expected a CSV header with an ID column.")
            return ids
        if column_name is None:
            columns = [index for index, name in enumerate(header)
                       if re.sub(r"[^a-z0-9]", "", name.lower()) in ID_COLUMNS]
            if not columns and len(header) == 1:
                columns = [0]
        else:
            columns = [index for index, name in enumerate(header) if name == column_name]
        if len(columns) != 1:
            report.error("invalid_id_column", path, 1, "Select one unique ID column with --id-column.",
                         columns=header)
            return ids
        column = columns[0]
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                report.error("invalid_csv_row", path, reader.line_num, "Row width differs from the header.")
                continue
            identifier = row[column]
            if not re.fullmatch(IDENTIFIER, identifier):
                report.error("invalid_test_id", path, reader.line_num,
                             "Expected a nonempty ID without whitespace.", id=identifier)
            elif identifier in ids:
                report.error("duplicate_test_id", path, reader.line_num, "ID is repeated in Test.csv.",
                             id=identifier, first_line=ids[identifier])
            else:
                ids[identifier] = reader.line_num
    except csv.Error as exc:
        report.error("invalid_csv", path, max(reader.line_num, 1), str(exc))
    if not ids:
        report.error("empty_test", path, 1, "Test.csv contains no usable IDs.")
    return ids


def markdown_headings(lines, path, report):
    """Read structural headings and labels outside fenced code and HTML comments."""
    headings = []
    fence = None
    comment = None
    for index, line in enumerate(lines):
        number = index + 1
        control = re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", line)
        if control:
            report.error("invalid_markdown_character", path, number,
                         "Unexpected control character in Markdown.", column=control.start() + 1)
        if fence:
            marker, width, _ = fence
            if re.fullmatch(rf" {{0,3}}{re.escape(marker)}{{{width},}}[ \t]*", line):
                fence = None
            continue
        if comment:
            if "-->" in line:
                comment = None
            continue
        if line.lstrip(" ").startswith("<!--") and len(line) - len(line.lstrip(" ")) < 4:
            if "-->" not in line:
                comment = number
            continue
        opening = FENCE.match(line)
        if opening and (opening[1][0] == "~" or "`" not in opening[2]):
            fence = (opening[1][0], len(opening[1]), number)
            continue
        match = ATX.match(line)
        if match:
            title = re.sub(r"(?:^|[ \t]+)#+[ \t]*$", "", match[2] or "").strip()
            headings.append(Heading(number, match[1], title))
            continue
        label = LABEL.match(line)
        if label:
            style = (label[1] or "plain") + ("inside" if label[3] else "") + (
                "colon" if label[4] or label[5] else ""
            )
            headings.append(Heading(number, style, label[2] or label[5], label[6] or ""))
    if fence:
        report.error("unclosed_fence", path, fence[2], "Close the Markdown code fence.")
    if comment:
        report.error("unclosed_comment", path, comment, "Close the Markdown HTML comment.")
    return headings


def template_format(headings, ids, path, report):
    # Match a whole ID because strings such as Q1 and Q10 can share a prefix.
    alternatives = "|".join(re.escape(identifier) for identifier in sorted(ids, key=len, reverse=True))
    known_id = re.compile(rf"(?<![\w./-])(?:{alternatives})(?![\w./-])")
    candidates = []
    for heading in headings:
        if heading.style.startswith("#"):
            matches = list(known_id.finditer(heading.title))
            if len(matches) == 1:
                match = matches[0]
                candidates.append((heading.style, heading.title[:match.start()], heading.title[match.end():]))
    if not candidates:
        report.error("unrecognized_template", path, 1,
                     "Expected a top-level Markdown heading containing a Test.csv ID.")
        return None
    level, prefix, suffix = Counter(candidates).most_common(1)[0][0]
    return level, re.compile(rf"{re.escape(prefix)}(?P<id>{IDENTIFIER}){re.escape(suffix)}")


def find_sections(headings, lines, section_format, ids, preamble=()):
    level, pattern = section_format
    starts = []
    preamble_headings = Counter(heading.signature for heading in preamble)
    for index, heading in enumerate(headings):
        if not starts and preamble_headings[heading.signature]:
            preamble_headings[heading.signature] -= 1
            continue
        match = pattern.fullmatch(heading.title)
        if (heading.style.startswith("#") and match
                and (heading.style == level or match["id"] in ids)
                and heading.label not in {"answer", "evidence"}):
            starts.append((index, heading, match["id"]))
    sections = []
    for offset, (index, heading, identifier) in enumerate(starts):
        if offset + 1 < len(starts):
            next_index, next_heading, _ = starts[offset + 1]
            end = next_heading.line - 1
        else:
            next_index, end = len(headings), len(lines)
        sections.append(Section(identifier, heading, end, headings[index + 1:next_index]))
    return sections


def check_ids(sections, ids, path, report, template_sections=None):
    expected = ids if template_sections is None else {
        section.identifier: section.heading.line for section in template_sections
    }
    seen = {}
    order = {identifier: index for index, identifier in enumerate(expected, 1)}
    previous = None
    for section in sections:
        identifier, line = section.identifier, section.heading.line
        if identifier not in ids:
            report.error("extra_id", path, line, "Section ID is absent from Test.csv.", id=identifier)
        if identifier in seen:
            report.error("duplicate_id", path, line, "Section ID is repeated.",
                         id=identifier, first_line=seen[identifier])
        elif template_sections is not None and identifier in order:
            if previous is not None and order[identifier] < order[previous]:
                report.error("out_of_order", path, line, "Section appears after a later template ID.",
                             id=identifier, previous_id=previous, template_line=expected[identifier])
            else:
                previous = identifier
        seen.setdefault(identifier, line)
    for identifier in ids:
        if identifier in seen:
            continue
        # Missing sections have a location in the reference input, rather than in this file.
        location = {"test_line": ids[identifier]}
        if template_sections is not None:
            location["template_line"] = expected[identifier]
        report.error("missing_id", path, None, "Expected section is missing.", id=identifier, **location)


def section_evidence(section, path, report):
    entries = [heading for heading in section.headings if heading.label == "evidence"]
    if not entries:
        report.error("missing_evidence_heading", path, section.heading.line,
                     "Section needs an Evidence heading.", id=section.identifier)
        return None
    for heading in entries[1:]:
        report.error("duplicate_evidence_heading", path, heading.line,
                     "Section has more than one Evidence heading.", id=section.identifier,
                     first_line=entries[0].line)
    return entries[0]


def check_headings(section, expected, level, path, report):
    if section.heading.style != level:
        report.error("section_heading_level", path, section.heading.line,
                     f"Expected a {level} section heading.", id=section.identifier,
                     template_line=expected.heading.line if expected else section.heading.line)
    evidence = section_evidence(section, path, report)
    if expected is None:
        return evidence
    reference = [heading.signature for heading in expected.headings]
    actual = [heading.signature for heading in section.headings]
    matches = SequenceMatcher(a=reference, b=actual, autojunk=False)
    for change, first, last, start, stop in matches.get_opcodes():
        if change == "equal":
            continue
        for heading in section.headings[start:stop]:
            if heading.label == "evidence" and heading != evidence:
                continue  # The duplicate has already been reported.
            report.error("unexpected_heading", path, heading.line,
                         f"Unexpected {heading.style} {heading.title!r} at this position.",
                         id=section.identifier)
        for heading in expected.headings[first:last]:
            if heading.label == "evidence" and evidence is None:
                continue  # The missing marker has already been reported.
            report.error("expected_heading", path, section.heading.line,
                         f"Expected {heading.style} {heading.title!r} in template order.",
                         id=section.identifier, template_line=heading.line)
    return evidence


def has_content(lines):
    text = re.sub(r"<!--.*?-->", "", "\n".join(lines), flags=re.DOTALL)
    return any(not EMPTY_MARKDOWN_LINE.fullmatch(line) for line in text.split("\n"))


def check_empty(section, evidence, lines, path, report):
    answer_end = evidence.line - 1 if evidence else section.end
    answer = next((heading for heading in section.headings
                   if heading.label == "answer" and heading.line <= answer_end), section.heading)
    if not has_content([answer.inline_content, *lines[answer.line:answer_end]]):
        report.empty("empty_answers", path, answer.line, section.identifier)
    if evidence is None:
        return
    following = next((heading for heading in section.headings if heading.line > evidence.line), None)
    evidence_end = following.line - 1 if following else section.end
    if not has_content([evidence.inline_content, *lines[evidence.line:evidence_end]]):
        report.empty("empty_evidence", path, evidence.line, section.identifier)


def validate(test, template, submission, id_column):
    report = Report(test, template, submission)
    csv_text = read_utf8(test, report)
    ids = read_ids(test, csv_text, report, id_column) if csv_text is not None else {}
    if ids:
        report.data["expected_sections"] = len(ids)
    csv_valid = not report.data["structural_errors"]

    documents = {}
    for path in (template, submission):
        text = read_utf8(path, report)
        if text is not None:
            lines = text.split("\n")
            documents[path] = (lines, markdown_headings(lines, path, report))
    if not csv_valid or template not in documents:
        return report.data
    template_lines, template_headings = documents[template]
    before = len(report.data["structural_errors"])
    shape = template_format(template_headings, ids, template, report)
    if shape is None:
        return report.data
    level, _ = shape
    reference = find_sections(template_headings, template_lines, shape, ids)
    report.data["template_sections"] = len(reference)
    check_ids(reference, ids, template, report)
    for section in reference:
        check_headings(section, None, level, template, report)
    if len(report.data["structural_errors"]) != before or submission not in documents:
        return report.data

    preamble = template_lines[:reference[0].heading.line - 1]
    lines, headings = documents[submission]
    preamble_headings = [heading for heading in template_headings if heading.line <= len(preamble)]
    sections = find_sections(headings, lines, shape, ids, preamble_headings)
    report.data["submission_sections"] = len(sections)
    end = sections[0].heading.line - 1 if sections else len(lines)
    actual_preamble = lines[:end]
    if [line.strip() for line in preamble if line.strip()] != [
        line.strip() for line in actual_preamble if line.strip()
    ]:
        report.error("preamble_mismatch", submission, 1, "Text before the first section differs from the template.")
    check_ids(sections, ids, submission, report, reference)
    by_id = {section.identifier: section for section in reference}
    for section in sections:
        evidence = check_headings(section, by_id.get(section.identifier), level, submission, report)
        check_empty(section, evidence, lines, submission, report)
    return report.data


def write_report(path, data):
    temporary_path = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                dir=path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            json.dump(data, temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", type=Path, required=True, help="CSV defining the expected IDs.")
    parser.add_argument("--template", type=Path, required=True, help="SampleSubmission.md.")
    parser.add_argument("--submission", type=Path, required=True, help="Markdown document to check.")
    parser.add_argument("--report", type=Path, required=True, help="Output JSON path.")
    parser.add_argument("--id-column", help="Exact CSV ID column name when automatic selection is ambiguous.")
    args = parser.parse_args()
    try:
        for source in (args.test, args.template, args.submission):
            if args.report.resolve() == source.resolve() or (
                args.report.exists() and source.exists() and args.report.samefile(source)
            ):
                parser.error("--report must not overwrite an input file.")
        report = validate(args.test, args.template, args.submission, args.id_column)
        errors = len(report["structural_errors"])
        report["structurally_valid"] = errors == 0
        write_report(args.report, report)
    except OSError as exc:
        print(f"Could not complete validation: {exc}", file=sys.stderr)
        return 2
    print(f"Sections: {report['submission_sections']}/{report['expected_sections']}; "
          f"structural errors: {errors}; empty answers: {len(report['empty_answers'])}; "
          f"empty evidence: {len(report['empty_evidence'])}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
