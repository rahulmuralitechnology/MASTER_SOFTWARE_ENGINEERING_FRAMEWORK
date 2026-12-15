#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Requirements traceability gate (framework Section 27.3). Standard library only.

Links requirements to two kinds of evidence and checks them:

1. Tests, from JUnit XML (any test runner). A testcase is linked to requirement IDs
   found in its name (for example "[FR-001] ...") or in a JUnit property named
   "requirements" (for example written by pytest @pytest.mark.req via conftest.py).

2. Gate reports, passed as --evidence ID=KIND:PATH[:PARAM]. The report is PARSED and
   the gate passes only if the content meets the rule for its kind:

   cobertura:PATH[:MIN]   Cobertura XML (coverage.py, many tools). Line rate >= MIN % (default 90)
   lcov:PATH[:MIN]        LCOV (Node, many tools). Lines hit / lines found >= MIN % (default 90)
   jacoco:PATH[:MIN]      JaCoCo XML (Java). Report-level LINE counter >= MIN % (default 90)
   bandit:PATH[:LEVEL]    Bandit JSON. No finding at or above LEVEL (LOW|MEDIUM|HIGH, default MEDIUM)
   pip-audit:PATH         pip-audit JSON. No dependency with a known vulnerability
   npm-audit:PATH[:LEVEL] npm audit JSON. No vulnerability at or above LEVEL
                          (low|moderate|high|critical, default high)
   sarif:PATH[:LEVEL]     SARIF 2.1 (Grype, Semgrep, Gitleaks, CodeQL...). No result at or
                          above LEVEL (note|warning|error, default error)
   file:PATH              Existence only. Produces EVIDENCE LINKED, never GATE-VERIFIED.

A report that is missing or cannot be parsed makes its gate FAIL. It never passes.

Each requirement gets exactly one outcome:

   FAILED          any linked test failed or errored, or any linked gate failed
   GATE-VERIFIED   no failures, and at least one passing test or passing parsed gate
   EVIDENCE LINKED no failures and no passing gate, but at least one file: evidence
   NO EVIDENCE     nothing linked (skipped tests do not count)

GATE-VERIFIED means "the linked automated checks passed for this run". It is evidence,
not proof that the requirement is correctly implemented; reviewers still judge whether
the linked tests and gates actually exercise the requirement.

--strict fails on FAILED, NO EVIDENCE or IDs referenced but not defined.
--require-gate additionally fails on EVIDENCE LINKED.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

# Bandit: reads XML produced by the project's own CI tools, not user input.
import xml.etree.ElementTree as ET  # nosec B405
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ID_PATTERN = re.compile(r"\b(?:BR|FR|NFR|SEC|AI|DEF)-\d{3,}\b")

GATE_VERIFIED = "GATE-VERIFIED"
EVIDENCE_LINKED = "EVIDENCE LINKED"
FAILED = "FAILED"
NO_EVIDENCE = "NO EVIDENCE"
OUTCOMES = (GATE_VERIFIED, EVIDENCE_LINKED, FAILED, NO_EVIDENCE)

BANDIT_LEVELS = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
NPM_LEVELS = {"info": 0, "low": 1, "moderate": 2, "high": 3, "critical": 4}
SARIF_LEVELS = {"none": 0, "note": 1, "warning": 2, "error": 3}


@dataclass
class GateResult:
    kind: str
    path: str
    passed: bool | None  # None = existence-only evidence
    detail: str


@dataclass
class Requirement:
    req_id: str
    text: str
    tests: list[tuple[str, str]] = field(default_factory=list)  # (test name, outcome)
    gates: list[GateResult] = field(default_factory=list)

    @property
    def outcome(self) -> str:
        if any(o in ("failed", "error") for _, o in self.tests) or any(
            g.passed is False for g in self.gates
        ):
            return FAILED
        if any(o == "passed" for _, o in self.tests) or any(
            g.passed for g in self.gates
        ):
            return GATE_VERIFIED
        if any(g.passed is None for g in self.gates):
            return EVIDENCE_LINKED
        return NO_EVIDENCE


class EvidenceError(Exception):
    """Raised when a gate report is missing, malformed or uses an unknown kind."""


# --------------------------------------------------------------------------- parsers
def _xml_root(path: Path) -> ET.Element:
    try:
        # Bandit: trusted CI artifact, not user input.
        return ET.parse(path).getroot()  # nosec B314
    except (OSError, ET.ParseError) as exc:
        raise EvidenceError(f"cannot read XML: {exc}") from exc


def _json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise EvidenceError(f"cannot read JSON: {exc}") from exc


def _min(param: str, default: float) -> float:
    try:
        return float(param) if param else default
    except ValueError as exc:
        raise EvidenceError(f"threshold must be a number, got {param!r}") from exc


def check_cobertura(path: Path, param: str) -> tuple[bool, str]:
    threshold = _min(param, 90.0)
    rate = _xml_root(path).get("line-rate")
    if rate is None:
        raise EvidenceError("no line-rate attribute on <coverage>")
    pct = float(rate) * 100
    return pct >= threshold, f"line coverage {pct:.1f}% (minimum {threshold:g}%)"


def check_lcov(path: Path, param: str) -> tuple[bool, str]:
    threshold = _min(param, 90.0)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise EvidenceError(f"cannot read LCOV: {exc}") from exc
    found = sum(int(x[3:]) for x in lines if x.startswith("LF:"))
    hit = sum(int(x[3:]) for x in lines if x.startswith("LH:"))
    if found == 0:
        raise EvidenceError("LCOV report contains no instrumented lines")
    pct = hit / found * 100
    return pct >= threshold, f"line coverage {pct:.1f}% (minimum {threshold:g}%)"


def check_jacoco(path: Path, param: str) -> tuple[bool, str]:
    threshold = _min(param, 90.0)
    root = _xml_root(path)
    for counter in root.findall("counter"):  # report-level counters only
        if counter.get("type") == "LINE":
            missed, covered = (
                int(counter.get("missed", "0")),
                int(counter.get("covered", "0")),
            )
            if missed + covered == 0:
                raise EvidenceError("JaCoCo LINE counter is empty")
            pct = covered / (missed + covered) * 100
            return (
                pct >= threshold,
                f"line coverage {pct:.1f}% (minimum {threshold:g}%)",
            )
    raise EvidenceError("no report-level LINE counter in JaCoCo XML")


def check_bandit(path: Path, param: str) -> tuple[bool, str]:
    level = (param or "MEDIUM").upper()
    if level not in BANDIT_LEVELS:
        raise EvidenceError(f"unknown Bandit level {param!r}")
    data = _json(path)
    if not isinstance(data, dict) or "results" not in data:
        raise EvidenceError("not a Bandit JSON report (no 'results')")
    if data.get("errors"):
        raise EvidenceError(f"Bandit reported {len(data['errors'])} scan error(s)")
    blocking = [
        r
        for r in data["results"]
        if BANDIT_LEVELS.get(str(r.get("issue_severity", "")).upper(), 3)
        >= BANDIT_LEVELS[level]
    ]
    return not blocking, f"{len(blocking)} finding(s) at or above {level}"


def check_pip_audit(path: Path, param: str) -> tuple[bool, str]:
    data = _json(path)
    deps = data.get("dependencies") if isinstance(data, dict) else None
    if not isinstance(deps, list):
        raise EvidenceError("not a pip-audit JSON report (no 'dependencies')")
    vulnerable = [d.get("name", "?") for d in deps if d.get("vulns")]
    return (
        not vulnerable,
        f"{len(deps)} dependencies, {len(vulnerable)} with known vulnerabilities",
    )


def check_npm_audit(path: Path, param: str) -> tuple[bool, str]:
    level = (param or "high").lower()
    if level not in NPM_LEVELS:
        raise EvidenceError(f"unknown npm audit level {param!r}")
    data = _json(path)
    counts = (
        data.get("metadata", {}).get("vulnerabilities")
        if isinstance(data, dict)
        else None
    )
    if not isinstance(counts, dict):
        raise EvidenceError(
            "not an npm audit JSON report (no metadata.vulnerabilities)"
        )
    blocking = sum(
        int(n) for k, n in counts.items() if NPM_LEVELS.get(k, -1) >= NPM_LEVELS[level]
    )
    return blocking == 0, f"{blocking} vulnerability(ies) at or above {level}"


def check_sarif(path: Path, param: str) -> tuple[bool, str]:
    level = (param or "error").lower()
    if level not in SARIF_LEVELS:
        raise EvidenceError(f"unknown SARIF level {param!r}")
    data = _json(path)
    runs = data.get("runs") if isinstance(data, dict) else None
    if not isinstance(runs, list):
        raise EvidenceError("not a SARIF report (no 'runs')")
    blocking = 0
    for run in runs:
        rule_levels = {
            r.get("id"): r.get("defaultConfiguration", {}).get("level", "warning")
            for r in run.get("tool", {}).get("driver", {}).get("rules", []) or []
        }
        for result in run.get("results", []) or []:
            res_level = result.get("level") or rule_levels.get(
                result.get("ruleId"), "warning"
            )
            if SARIF_LEVELS.get(res_level, 2) >= SARIF_LEVELS[level]:
                blocking += 1
    return blocking == 0, f"{blocking} result(s) at or above {level}"


CHECKERS = {
    "cobertura": check_cobertura,
    "lcov": check_lcov,
    "jacoco": check_jacoco,
    "bandit": check_bandit,
    "pip-audit": check_pip_audit,
    "npm-audit": check_npm_audit,
    "sarif": check_sarif,
}


def evaluate(spec: str) -> tuple[str, GateResult]:
    """Parse 'ID=KIND:PATH[:PARAM]' and evaluate the gate."""
    req_id, sep, rest = spec.partition("=")
    kind, sep2, tail = rest.partition(":")
    if not sep or not sep2 or not req_id or not tail:
        raise SystemExit(f"Bad --evidence {spec!r}; expected ID=KIND:PATH[:PARAM]")
    if kind != "file" and kind not in CHECKERS:
        raise SystemExit(f"Unknown evidence kind {kind!r} in {spec!r}")
    path_str, _, param = tail.partition(":")
    path = Path(path_str)
    if kind == "file":
        if not path.is_file():
            return req_id, GateResult(kind, path_str, False, "file not found")
        return req_id, GateResult(kind, path_str, None, "exists (not parsed)")
    if not path.is_file():
        return req_id, GateResult(kind, path_str, False, "report not found")
    try:
        passed, detail = CHECKERS[kind](path, param)
    except EvidenceError as exc:
        return req_id, GateResult(kind, path_str, False, f"invalid report: {exc}")
    return req_id, GateResult(kind, path_str, passed, detail)


# ----------------------------------------------------------------------- requirements
def read_requirements(path: Path) -> dict[str, Requirement]:
    reqs: dict[str, Requirement] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and ID_PATTERN.fullmatch(cells[0]):
            reqs[cells[0]] = Requirement(cells[0], cells[1])
    if not reqs:
        raise SystemExit(f"No requirement IDs found in {path}")
    return reqs


def outcome_of(case: ET.Element) -> str:
    if case.find("failure") is not None:
        return "failed"
    if case.find("error") is not None:
        return "error"
    if case.find("skipped") is not None:
        return "skipped"
    return "passed"


def link_tests(reqs: dict[str, Requirement], junit_paths: list[Path]) -> list[str]:
    unknown: list[str] = []
    for jp in junit_paths:
        try:
            root = _xml_root(jp)
        except EvidenceError as exc:
            raise SystemExit(f"JUnit report {jp}: {exc}") from exc
        for case in root.iter("testcase"):
            name = f"{case.get('classname', '')}::{case.get('name', '')}".strip(":")
            ids = set(ID_PATTERN.findall(case.get("name", "")))
            for prop in case.iter("property"):
                if prop.get("name") == "requirements":
                    ids.update(ID_PATTERN.findall(prop.get("value", "")))
            for req_id in sorted(ids):
                if req_id in reqs:
                    reqs[req_id].tests.append((name, outcome_of(case)))
                else:
                    unknown.append(f"{req_id} (referenced by test {name})")
    return unknown


# ------------------------------------------------------------------------------ main
def render(rows: list[Requirement], unknown: list[str]) -> tuple[str, dict[str, int]]:
    counts = {o: sum(r.outcome == o for r in rows) for o in OUTCOMES}
    lines = [
        "# Requirements Traceability Matrix",
        "",
        "Generated by `scripts/traceability.py` from test results and parsed gate reports.",
        "GATE-VERIFIED means the linked automated checks passed in this run. It is evidence,",
        "not proof of correctness.",
        "",
        " · ".join(f"**{o}:** {counts[o]}" for o in OUTCOMES)
        + f" · **Total:** {len(rows)}",
        "",
        "| ID | Requirement | Outcome | Tests (passed/failed/skipped) | Gates |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        p = sum(o == "passed" for _, o in r.tests)
        f = sum(o in ("failed", "error") for _, o in r.tests)
        s = sum(o == "skipped" for _, o in r.tests)
        gates = (
            "<br>".join(
                f"{'PASS' if g.passed else 'FAIL' if g.passed is False else 'LINKED'} "
                f"{g.kind}: {g.detail} (`{g.path}`)"
                for g in r.gates
            )
            or "–"
        )
        lines.append(f"| {r.req_id} | {r.text} | {r.outcome} | {p}/{f}/{s} | {gates} |")
    if unknown:
        lines += ["", "## IDs referenced but not defined in requirements", ""]
        lines += [f"- {u}" for u in unknown]
    return "\n".join(lines) + "\n", counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument("--requirements", required=True, type=Path)
    ap.add_argument("--junit", required=True, type=Path, nargs="+")
    ap.add_argument(
        "--evidence", action="append", default=[], metavar="ID=KIND:PATH[:PARAM]"
    )
    ap.add_argument("--out-md", type=Path, required=True)
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--require-gate", action="store_true")
    args = ap.parse_args(argv)

    reqs = read_requirements(args.requirements)
    unknown = link_tests(reqs, args.junit)
    for spec in args.evidence:
        req_id, result = evaluate(spec)
        if req_id in reqs:
            reqs[req_id].gates.append(result)
        else:
            unknown.append(f"{req_id} (referenced by evidence {result.path})")

    rows = sorted(reqs.values(), key=lambda r: r.req_id)
    md, counts = render(rows, unknown)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(md, encoding="utf-8")
    if args.out_json:
        payload = {
            "summary": counts,
            "requirements": [
                {
                    "id": r.req_id,
                    "outcome": r.outcome,
                    "tests": [{"name": n, "outcome": o} for n, o in r.tests],
                    "gates": [g.__dict__ for g in r.gates],
                }
                for r in rows
            ],
            "unknown_references": unknown,
        }
        args.out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(md)

    problems = counts[FAILED] + counts[NO_EVIDENCE] + len(unknown)
    if args.require_gate:
        problems += counts[EVIDENCE_LINKED]
    if args.strict and problems:
        print("Traceability gate FAILED.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
