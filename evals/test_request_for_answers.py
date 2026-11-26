import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "skills/healthmodel-plan/scripts/validate_request.py"

REQUEST = {
    "schema_version": "1.0.0",
    "models": [{
        "id": "M_BOOKING",
        "goal": "Prevent lost bookings",
        "quality": {
            "target": 10,
            "score": 4,
            "rationale": "Ownership is unknown.",
            "dimensions": [{
                "id": "D_OWNER",
                "name": "Ownership",
                "ideal_information": "The responsible team is known.",
                "status": "missing",
                "source_refs": ["S_1"],
                "gap_refs": ["G_OWNER"],
            }],
        },
    }],
    "questions": [{
        "id": "Q_OWNER",
        "model_refs": ["M_BOOKING"],
        "item_refs": ["E_BOOKING"],
        "gap_refs": ["G_OWNER"],
        "source_refs": ["S_1"],
        "status": "open",
        "action": "Provide the booking owner",
        "question": "Which team owns booking correctness?",
        "rationale": "The owner determines who responds to a booking problem.",
        "answer_format": {"type": "text", "min_length": 0, "max_length": 120},
        "answer_specificity": 1,
        "quality_gain": 5,
        "quality_gain_calibration": "uncalibrated_non_additive",
        "quality_gain_rationale": "The missing owner affects incident response.",
        "proposed_answer": {
            "state": "unsubmitted",
            "value": "Operations",
            "rationale": "A tentative starting point.",
        },
        "responses": [],
        "resolution_sources": [],
        "superseded_by": [],
    }],
}

MODELSPEC = """\
## Model quality

| Model ID | Goal | Target quality | Current quality and evidence-based rationale | Status |
|---|---|---|---|---|
| M_BOOKING | Prevent lost bookings | 10 | 4/10; ownership is unknown. | new |

| Model ID and quality dimension | Ideal information for a complete model | Evidence state and rationale | Supporting S-IDs | Limiting G-IDs | Status |
|---|---|---|---|---|---|
| M_BOOKING; D_OWNER | The responsible team is known. | missing; owner unavailable | S_1 | G_OWNER | new |

## Evidence and confidence register

| Model/item ID and material claim | Confidence and evidence-linked rationale | Supporting S-IDs | Limiting G-IDs | Status |
|---|---|---|---|---|
| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |
| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER | new |
| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |

## User flows

| Flow | Outcome |
|---|---|
| UF_BOOK: Book a visit | Confirm a booking |

## Derived entity plan

| Model and entity identity/role | Meaning |
|---|---|
| M_BOOKING; E_BOOKING; entity | Booking |

## Shared source material

### S_1: Workload input

## Request response history

| Question ID | Response ID | State | Value (JSON) | Model refs (JSON) | Item refs (JSON) | Source ID | Attribution (JSON) | Location (JSON) | Provided at (JSON) | Recorded at (JSON) | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Gaps and open decisions

| Gap or conflict | Category | Affected items | Evidence | Required resolution | Resolution sources | Status |
|---|---|---|---|---|---|---|
| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |
| G_OTHER; another gap | user input | E_BOOKING | S_1 | Identify evidence | none | new |
"""


def response(value, state="answered", source="S_1", response_id="R_1"):
    return {
        "id": response_id,
        "state": state,
        "value": value,
        "provenance": {
            "source_ref": source,
            "attribution": "user",
            "location": None,
            "provided_at": None,
            "recorded_at": "2026-11-25T17:00:00Z",
        },
    }


def with_history(modelspec, question, entry):
    provenance = entry["provenance"]
    cells = [
        question["id"], entry["id"], entry["state"], json.dumps(entry["value"]),
        json.dumps(question["model_refs"]), json.dumps(question["item_refs"]),
        provenance["source_ref"] or "null", json.dumps(provenance["attribution"]),
        json.dumps(provenance["location"]), json.dumps(provenance["provided_at"]),
        json.dumps(provenance["recorded_at"]), "done",
    ]
    row = "| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |"
    return modelspec.replace("## Gaps and open decisions", row + "\n\n## Gaps and open decisions")


def run_validator(document, modelspec=None):
    with tempfile.TemporaryDirectory() as directory:
        request_path = Path(directory) / "request_for_answers.json"
        request_path.write_text(json.dumps(document), encoding="utf-8")
        command = [sys.executable, str(VALIDATOR), str(request_path)]
        if modelspec is not None:
            spec_path = Path(directory) / "modelspec.md"
            spec_path.write_text(modelspec, encoding="utf-8")
            command.extend(["--modelspec", str(spec_path)])
        return subprocess.run(command, capture_output=True, text=True, check=False)


class RequestValidatorTests(unittest.TestCase):
    def assert_result(self, document, valid, modelspec=None):
        result = run_validator(document, modelspec)
        self.assertEqual(result.returncode == 0, valid, result.stdout + result.stderr)

    def test_C2_quality_assessment(self):
        complete = copy.deepcopy(REQUEST)
        quality = complete["models"][0]["quality"]
        quality["score"] = 10
        quality["dimensions"][0].update(status="evidenced", gap_refs=[])
        cases = [("complete", complete, True)]
        document = copy.deepcopy(complete)
        document["models"][0]["goal"] = None
        cases.append(("unknown goal", document, False))
        document = copy.deepcopy(complete)
        document["models"][0]["quality"]["dimensions"][0]["source_refs"] = []
        cases.append(("missing evidence", document, False))
        document = copy.deepcopy(complete)
        document["models"][0]["quality"]["dimensions"][0]["gap_refs"] = ["G_OWNER"]
        cases.append(("unresolved gap", document, False))
        document = copy.deepcopy(REQUEST)
        document["models"][0]["quality"]["score"] = None
        cases.append(("unknown score", document, True))
        for name, document, valid in cases:
            with self.subTest(case=name):
                self.assert_result(document, valid)

    def test_C2_null_score_matches_explicit_quality(self):
        document = copy.deepcopy(REQUEST)
        document["models"][0]["quality"]["score"] = None
        cases = [
            ("Quality cannot be scored.", True),
            ("unknown; ownership is missing.", True),
            ("Quality is unknown; 7 resources lack evidence.", True),
            ("Quality is currently unknown.", True),
            ("Current quality is unjudgeable, so the score is null.", True),
            ("`null`; no evidence is available.", True),
            ("7/10; ownership is unknown.", False),
            ("Quality is 7/10; ownership is unknown.", False),
        ]
        for quality, valid in cases:
            with self.subTest(quality=quality):
                modelspec = MODELSPEC.replace("4/10; ownership is unknown.", quality)
                self.assert_result(document, valid, modelspec)
        document["models"][0]["goal"] = None
        modelspec = MODELSPEC.replace(
            "| M_BOOKING | Prevent lost bookings | 10 |",
            "| M_BOOKING | null | 10 |",
        ).replace(
            "4/10; ownership is unknown.",
            "Current quality is unjudgeable, so the score is null.",
        )
        self.assert_result(document, True, modelspec)

    def test_C3_confidence_uses_exact_ids(self):
        wildcard = MODELSPEC.replace(
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER | new |",
            "| E_* | medium; inferred | S_1 | G_OWNER | new |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, wildcard)
        missing = MODELSPEC.replace("| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER | new |", "")
        self.assert_result(copy.deepcopy(REQUEST), False, missing)
        unreferenced = MODELSPEC.replace("| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |", "")
        self.assert_result(copy.deepcopy(REQUEST), False, unreferenced)
        blank = MODELSPEC.replace(
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER | new |",
            "| E_BOOKING | | | | |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, blank)
        claim_only = MODELSPEC.replace(
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER | new |",
            "| E_OTHER; E_BOOKING is mentioned | medium; inferred | S_1 | G_OWNER | new |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, claim_only)
        missing_source = MODELSPEC.replace(
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 |",
            "| E_BOOKING; booking entity | medium; its role is inferred | S_MISSING |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, missing_source)
        missing_gap = MODELSPEC.replace(
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_OWNER |",
            "| E_BOOKING; booking entity | medium; its role is inferred | S_1 | G_MISSING |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, missing_gap)
        duplicated = MODELSPEC + "\n## Shared source material\n### S_1: Duplicate\n"
        self.assert_result(copy.deepcopy(REQUEST), False, duplicated)

    def test_C3_absent_concerns_do_not_need_ids(self):
        cases = [
            ("No concern supplied", "No user impact is attributable.", "problem: concerns are missing", False, True),
            ("No concern supplied", "No user impact, service expectation, or priority is known", "problem: concerns are missing", False, True),
            ("No concern supplied", "No reliability or performance is known", "problem: concerns are missing", False, True),
            ("No concern supplied", "No availability, responsiveness, correctness, or data freshness is known", "problem: concerns are missing", False, True),
            ("No concern supplied", "No latency or throughput is known", "problem: concerns are missing", False, True),
            ("No concern supplied", "Latency and throughput are unknown", "problem: concerns are missing", False, True),
            ("No concern supplied", "No concern, despite checkout being slow, was known.", "problem: concerns are missing", False, False),
            ("None identified", "Unknown", "new", False, True),
            ("None", "Unknown", "new", False, True),
            ("Unknown", "Unknown", "new", False, True),
            ("No concern supplied", "None supplied", "new", False, True),
            ("No concerns", "Not stated", "new", False, True),
            ("No concerns", "Unknown", "new", False, True),
            ("No concerns specified", "Unknown", "new", False, True),
            ("Not stated", "Unknown", "new", False, True),
            ("No concern supplied", "Customers report slow checkout; priority is unknown.", "problem: no concern is evidenced", False, False),
            ("No concerns", "Bookings are failing; priority is unknown.", "problem: no concern is evidenced", False, False),
            ("No concerns", "No user concern, despite checkout being slow, was supplied; user impact is unknown.", "problem: no concern is evidenced", False, False),
            ("No identified concern", "No impact is attributable.", "problem: concern is unknown", False, True),
            ("Not identified", "Unknown", "new", False, True),
            ("None supplied", "Unknown", "new", False, True),
            ("No concern identified", "User impact is unknown.", "problem: concerns not supplied", False, True),
            ("Slow checkout", "Customers wait too long.", "new", False, False),
            ("No concern supplied; checkout is slow", "Customers wait too long.", "new", False, False),
            ("C_SLOW; Slow checkout", "Customers wait too long.", "new", False, False),
            ("C_SLOW; Slow checkout", "Customers wait too long.", "new", True, True),
            ("C_SLOW - Slow checkout", "Customers wait too long.", "new", True, True),
        ]
        for concern, impact, status, confidence, valid in cases:
            with self.subTest(concern=concern, confidence=confidence):
                modelspec = MODELSPEC + (
                    "\n## User concerns and priorities\n\n"
                    "| Concern or priority | User impact | Sources or gap | Status |\n"
                    "|---|---|---|---|\n"
                    f"| {concern} | {impact} | S_1; G_OWNER | {status} |\n"
                )
                if confidence:
                    modelspec = modelspec.replace(
                        "| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |",
                        "| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |\n"
                        "| C_SLOW; checkout latency | low; inferred from the concern | S_1 | G_OWNER | new |",
                    )
                self.assert_result(copy.deepcopy(REQUEST), valid, modelspec)

    def test_C3_absent_concerns_require_open_registered_gaps(self):
        row = (
            "\n## User concerns and priorities\n\n"
            "| Concern or priority | User impact | Sources or gap | Status |\n"
            "|---|---|---|---|\n"
            "| No concern supplied | User impact is unknown. | S_1; G_OWNER | new |\n"
        )
        self.assert_result(copy.deepcopy(REQUEST), True, MODELSPEC + row)
        self.assert_result(copy.deepcopy(REQUEST), False, MODELSPEC + row.replace("S_1;", "S_MISSING;"))
        self.assert_result(copy.deepcopy(REQUEST), False, MODELSPEC + row.replace("G_OWNER", "G_MISSING"))
        misleading = MODELSPEC.replace(
            "| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |",
            "| UF_BOOK; booking flow | high; the flow is supplied | S_1 | G_OWNER | new |\n"
            "| None; claimed absence | low; details are missing | S_1 | G_OWNER | new |",
        )
        actual = row.replace("No concern supplied", "None").replace(
            "User impact is unknown.", "Customers report slow checkout; priority is unknown."
        )
        self.assert_result(copy.deepcopy(REQUEST), False, misleading + actual)

        document = copy.deepcopy(REQUEST)
        document["models"][0]["quality"]["dimensions"][0]["gap_refs"] = []
        closed = MODELSPEC.replace(
            "| S_1 | G_OWNER | new |", "| S_1 | none | new |"
        ).replace(
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |",
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | S_1 | done |",
        )
        self.assert_result(document, False, closed + row)

    def test_C3_model_scoped_missing_input_is_not_a_concern(self):
        base = MODELSPEC.replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |",
            "| M_BOOKING; model | high; the goal is supplied | S_1 | G_USER_CONCERNS | new |",
        ).replace(
            "| G_OTHER; another gap |",
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | none | problem: no concern supplied |\n"
            "| G_OTHER; another gap |",
        )
        cases = [
            (
                "M_BOOKING concerns",
                "No user concern, impact, or service expectation was supplied. Availability, responsiveness, correctness, and any notification priority remain unknown.",
                "problem: no concern is evidenced",
                True,
            ),
            (
                "M_BOOKING concerns - none attributable",
                "Unknown; no user commitment, priority, or operational expectation was supplied",
                "problem: concern priority is missing",
                True,
            ),
            (
                "M_BOOKING / service users and callers",
                "The affected users or calling systems and their expectations are unknown",
                "problem: no users or callers identified",
                True,
            ),
            (
                "M_BOOKING / operational concerns",
                "Availability, responsiveness, correctness, data freshness, and any other priorities are unknown",
                "problem: no prioritized concern supplied",
                True,
            ),
            (
                "M_BOOKING user concerns",
                "No concern, impact statement, service expectation, or commitment is supplied.",
                "problem: concern priority is missing; G_USER_CONCERNS",
                True,
            ),
            ("M_BOOKING; not identified", "Unknown", "new", True),
            ("M_BOOKING: not identified", "Unknown", "new", True),
            (
                "M_BOOKING - primary concern",
                "No user impact, service expectation, or priority was supplied",
                "problem: no concern is evidenced",
                True,
            ),
            ("M_BOOKING concerns", "No concern was supplied.", "new", True),
            ("M_BOOKING concerns", "No concern was supplied.", "done", True),
            (
                "M_BOOKING concerns",
                "Customers report slow checkout; priority is unknown.",
                "problem: concern priority is missing",
                False,
            ),
            (
                "M_BOOKING concerns",
                "No concern was supplied; customers report slow checkout.",
                "problem: no concern is evidenced",
                False,
            ),
            (
                "M_BOOKING / operational concerns",
                "Checkout failures are occurring and user expectations are unknown.",
                "problem: no prioritized concern supplied",
                False,
            ),
            (
                "M_BOOKING / operational concerns",
                "No operational concern, despite bookings failing, was supplied; notification priority remains unknown.",
                "problem: no prioritized concern supplied",
                False,
            ),
            (
                "M_OTHER concerns",
                "No concern was supplied.",
                "problem: no concern is evidenced",
                False,
            ),
        ]
        for label, impact, status, valid in cases:
            with self.subTest(label=label, impact=impact):
                modelspec = base + (
                    "\n## User concerns and priorities\n\n"
                    "| Concern or priority | User impact | Sources or gap | Status |\n"
                    "|---|---|---|---|\n"
                    f"| {label} | {impact} | S_1; G_USER_CONCERNS | {status} |\n"
                )
                self.assert_result(copy.deepcopy(REQUEST), valid, modelspec)
        sample = base + (
            "\n## User concerns and priorities\n\n"
            "| Concern or priority | User impact | Sources or gap | Status |\n"
            "|---|---|---|---|\n"
            "| M_BOOKING concerns | No concern was supplied. | S_1; G_USER_CONCERNS | problem: no concern is evidenced |\n"
        )
        research = sample.replace(
            "| G_USER_CONCERNS; no concern supplied | user input |",
            "| G_USER_CONCERNS; no concern supplied | research/lookup |",
        )
        self.assert_result(copy.deepcopy(REQUEST), True, research)
        for state in ("new", "open", "pending", "in progress", "blocked", "problem: waiting"):
            with self.subTest(gap_status=state):
                open_gap = sample.replace(
                    "| Ask for concern | none | problem: no concern supplied |",
                    f"| Ask for concern | none | {state} |",
                )
                self.assert_result(copy.deepcopy(REQUEST), True, open_gap)
        unknown_source = sample.replace(
            "| S_1; G_USER_CONCERNS | problem: no concern is evidenced |",
            "| S_MISSING; G_USER_CONCERNS | problem: no concern is evidenced |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, unknown_source)
        unknown_gap = sample.replace(
            "| S_1; G_USER_CONCERNS | problem: no concern is evidenced |",
            "| S_1; G_USER_CONCERNS; G_MISSING | problem: no concern is evidenced |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, unknown_gap)
        unregistered = sample.replace(
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | none | problem: no concern supplied |\n",
            "",
        ).replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | G_USER_CONCERNS | new |",
            "| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, unregistered)
        unconfident = sample.replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | G_USER_CONCERNS | new |\n",
            "",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, unconfident)
        closed = sample.replace(
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | none | problem: no concern supplied |",
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | S_1 | done |",
        ).replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | G_USER_CONCERNS | new |",
            "| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, closed)
        closed = sample.replace(
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | none | problem: no concern supplied |",
            "| G_USER_CONCERNS; no concern supplied | user input | M_BOOKING | S_1 | Ask for concern | none | closed |",
        ).replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | G_USER_CONCERNS | new |",
            "| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |",
        )
        self.assert_result(copy.deepcopy(REQUEST), False, closed)

    def test_C6_answer_formats_and_constraints(self):
        variants = []

        def case(name, answer_format, specificity, proposal, answers, valid):
            document = copy.deepcopy(REQUEST)
            question = document["questions"][0]
            question.update(answer_format=answer_format, answer_specificity=specificity)
            question["proposed_answer"]["value"] = proposal
            question["responses"] = answers
            variants.append((name, document, valid))

        case("boolean", {"type": "boolean"}, 5, True, [response(False)], True)
        case("planned boolean", {"type": "boolean"}, 5, True, [response(True, state="planned")], True)
        case("boolean type", {"type": "boolean"}, 5, True, [response("yes")], False)
        case("number", {"type": "number", "unit": None, "minimum": None, "maximum": None}, 4, 3, [], True)
        case("number bound", {"type": "number", "unit": "s", "minimum": 0, "maximum": 60}, 4, 61, [], False)
        case("reversed bound", {"type": "number", "unit": "s", "minimum": 20, "maximum": 10}, 4, 15, [], False)
        choice = {"type": "single_select", "options": [{"value": "yes", "label": "Yes"}], "allow_other": False}
        case("closed choice", choice, 4, "yes", [response("later")], False)
        choice_other = {**choice, "allow_other": True}
        case("other choice", choice_other, 4, "later", [], True)
        multi = {"type": "multi_select", "options": [{"value": "sql", "label": "SQL"}], "allow_other": False}
        case("multiple choice", multi, 3, ["sql"], [response(["sql"])], True)
        case("invalid multiple choice", multi, 3, ["sql"], [response(["api"])], False)
        case("text length", {"type": "text", "min_length": 2, "max_length": 5}, 1, "x", [], False)
        case("reversed text length", {"type": "text", "min_length": 5, "max_length": 2}, 1, "abc", [], False)
        case("unbounded text", {"type": "text", "min_length": 0, "max_length": None}, 1, None, [], True)
        item = {"type": "number", "unit": "count", "minimum": 0, "maximum": 10}
        listing = {"type": "list", "item_format": item, "min_items": 2, "max_items": 2}
        case("list items", listing, 2, [1, 2], [response([11, 12, 13])], False)
        case("list item type", listing, 2, [1, 2], [response(["bad", 2])], False)
        case("list", listing, 2, [1, 2], [response([3, 4])], True)
        for name, document, valid in variants:
            with self.subTest(case=name):
                self.assert_result(document, valid)
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(
            answer_format={"type": "single_select", "options": 3, "allow_other": False},
            answer_specificity=4,
        )
        result = run_validator(document)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        document["questions"][0]["answer_format"] = {"type": []}
        result = run_validator(document)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def test_C5_C8_C11_ids_and_references(self):
        cases = []
        document = copy.deepcopy(REQUEST)
        document["models"].append(copy.deepcopy(document["models"][0]))
        cases.append(("duplicate model", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"].append(copy.deepcopy(document["questions"][0]))
        cases.append(("duplicate question", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["responses"] = [response("A"), response("B")]
        cases.append(("duplicate response", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["responses"] = [
            response("A", source=None),
            response("B", response_id="R_2"),
        ]
        cases.append(("response history", document, True))
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["model_refs"] = ["M_MISSING"]
        cases.append(("missing model", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(
            status="superseded", supersession_reason="Goal changed", superseded_by=["Q_MISSING"]
        )
        cases.append(("missing replacement", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(status="superseded", supersession_reason="No longer relevant")
        cases.append(("no replacement", document, True))
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(
            status="superseded", supersession_reason="Replaced", superseded_by=["Q_NEXT"]
        )
        replacement = copy.deepcopy(document["questions"][0])
        replacement.update(id="Q_NEXT", superseded_by=["Q_OWNER"])
        document["questions"].append(replacement)
        cases.append(("supersession cycle", document, False))
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(
            answer_format={
                "type": "single_select",
                "options": [{"value": "a", "label": "A"}, {"value": "a", "label": "Another A"}],
                "allow_other": False,
            },
            answer_specificity=4,
        )
        document["questions"][0]["proposed_answer"]["value"] = "a"
        cases.append(("duplicate choice value", document, False))
        for name, document, valid in cases:
            with self.subTest(case=name):
                self.assert_result(document, valid)

    def test_C7_C12_C13_scores_and_resolution(self):
        for gap_status in ("done", "resolved", "closed"):
            with self.subTest(gap_status=gap_status, case="incomplete gap row"):
                malformed = MODELSPEC.replace(
                    "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |",
                    f"| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | {gap_status} |",
                )
                document = copy.deepcopy(REQUEST)
                document["models"][0]["quality"]["dimensions"][0]["gap_refs"] = []
                cleared = malformed.replace("| S_1 | G_OWNER | new |", "| S_1 | none | new |")
                for state in ("unknown", "declined", "planned"):
                    pending = copy.deepcopy(document)
                    value = "I will identify the owner later" if state == "planned" else None
                    pending["questions"][0]["responses"] = [response(value, state=state)]
                    self.assert_result(
                        pending, False,
                        with_history(cleared, pending["questions"][0], pending["questions"][0]["responses"][0]),
                    )
        empty = copy.deepcopy(REQUEST)
        empty["questions"] = []
        self.assert_result(empty, True)
        for state in ("unknown", "declined", "planned"):
            for source, valid in (("S_1", False), ("S_2", True)):
                with self.subTest(state=state, source=source):
                    document = copy.deepcopy(REQUEST)
                    question = document["questions"][0]
                    question.update(status="resolved", resolution_sources=[source])
                    value = "I will identify the owner later" if state == "planned" else None
                    question["responses"] = [response(value, state=state)]
                    self.assert_result(document, valid)
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["quality_gain"] = 10.1
        self.assert_result(document, False)
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(status="resolved", resolution_sources=["S_2"])
        self.assert_result(document, True)
        document["questions"][0]["resolution_sources"] = ["S_1"]
        still_open = MODELSPEC.replace(
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |",
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | S_1 | new |",
        )
        self.assert_result(document, False, still_open)
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["responses"] = [response("Operations")]
        document["questions"][0]["responses"][0]["provenance"]["recorded_at"] = "2026-11-25 17:00"
        self.assert_result(document, False)
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(status="resolved", resolution_sources=["S_1"])
        document["questions"][0]["responses"] = [response("I will identify the owner next quarter")]
        self.assert_result(
            document, False,
            with_history(MODELSPEC, document["questions"][0], document["questions"][0]["responses"][0]),
        )
        for gap_status in ("done", "resolved", "closed"):
            closed_by_nonanswer = MODELSPEC.replace(
                "| M_BOOKING; D_OWNER | The responsible team is known. | missing; owner unavailable | S_1 | G_OWNER | new |",
                "| M_BOOKING; D_OWNER | The responsible team is known. | evidenced; owner found | S_1 | none | new |",
            ).replace(
                "| S_1 | G_OWNER | new |", "| S_1 | none | new |",
            ).replace(
                "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |",
                f"| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | S_1 | {gap_status} |",
            )
            for state in ("unknown", "declined", "planned"):
                with self.subTest(state=state, gap_status=gap_status, case="closed by nonanswer"):
                    document = copy.deepcopy(REQUEST)
                    document["models"][0]["quality"]["dimensions"][0].update(
                        status="evidenced", gap_refs=[]
                    )
                    value = "I will identify the owner later" if state == "planned" else None
                    document["questions"][0]["responses"] = [response(value, state=state)]
                    self.assert_result(
                        document, False,
                        with_history(closed_by_nonanswer, document["questions"][0], document["questions"][0]["responses"][0]),
                    )
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["responses"] = [response(None, state="unknown")]
        document["models"][0]["quality"]["dimensions"][0].update(
            status="evidenced", source_refs=["S_2"], gap_refs=[]
        )
        independently_closed = MODELSPEC.replace(
            "| M_BOOKING; D_OWNER | The responsible team is known. | missing; owner unavailable | S_1 | G_OWNER | new |",
            "| M_BOOKING; D_OWNER | The responsible team is known. | evidenced; owner found | S_2 | none | new |",
        ).replace(
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | none | new |",
            "| G_OWNER; owner unknown | user input | E_BOOKING | S_1 | Identify owner | S_2 | done |",
        ).replace(
            "### S_1: Workload input", "### S_1: Workload input\n\n### S_2: Independent evidence",
        )
        independently_closed = with_history(
            independently_closed, document["questions"][0], document["questions"][0]["responses"][0]
        )
        cleared = independently_closed.replace("| S_1 | G_OWNER | new |", "| S_1 | none | new |")
        for gap_status in ("done", "resolved", "closed"):
            with self.subTest(gap_status=gap_status, case="closed by independent evidence"):
                closed = cleared.replace("| S_2 | done |", f"| S_2 | {gap_status} |")
                self.assert_result(document, True, closed)
                resolved = copy.deepcopy(document)
                resolved["questions"][0].update(status="resolved", resolution_sources=["S_2"])
                self.assert_result(resolved, True, closed)
                self.assert_result(document, False, closed.replace(f"| S_2 | {gap_status} |", f"| none | {gap_status} |"))
                stale_confidence = independently_closed.replace("| S_2 | done |", f"| S_2 | {gap_status} |")
                self.assert_result(document, False, stale_confidence)
                stale_dimension = copy.deepcopy(document)
                stale_dimension["models"][0]["quality"]["dimensions"][0].update(
                    status="partial", gap_refs=["G_OWNER"]
                )
                stale_spec = closed.replace(
                    "| evidenced; owner found | S_2 | none | new |",
                    "| partial; owner missing | S_2 | G_OWNER | new |",
                )
                self.assert_result(stale_dimension, False, stale_spec)
        self.assert_result(document, False, independently_closed)

    def test_C8_C11_C13_response_history(self):
        context = MODELSPEC + "\n## User input and decisions\n| Telemetry is planned later | user; S_1 | unavailable | unavailable | new |\n"
        self.assert_result(copy.deepcopy(REQUEST), True, context)
        planned = copy.deepcopy(REQUEST)
        planned_question = planned["questions"][0]
        planned_response = response("I will identify the owner later", state="planned")
        planned_question["responses"] = [planned_response]
        self.assert_result(
            planned, True, with_history(MODELSPEC, planned_question, planned_response)
        )
        document = copy.deepcopy(REQUEST)
        question = document["questions"][0]
        entry = response("Ops | primary\nteam")
        question["responses"] = [entry]
        self.assert_result(document, False, MODELSPEC)
        recorded = with_history(MODELSPEC, question, entry)
        self.assert_result(document, True, recorded)
        escaped = copy.deepcopy(document)
        escaped_entry = escaped["questions"][0]["responses"][0]
        escaped_entry["value"] = 'Quoted "owner" \\| team \u2603'
        self.assert_result(
            escaped, True, with_history(MODELSPEC, escaped["questions"][0], escaped_entry)
        )
        timezone = recorded.replace(
            '"2026-11-25T17:00:00Z"', '"2026-11-25T18:00:00+01:00"'
        )
        self.assert_result(document, True, timezone)

        pending = copy.deepcopy(document)
        pending["questions"][0]["responses"][0]["provenance"]["source_ref"] = None
        self.assert_result(pending, True, MODELSPEC)
        changed = copy.deepcopy(document)
        changed["questions"][0]["responses"][0]["value"] = "Different team"
        self.assert_result(changed, False, recorded)
        changed = copy.deepcopy(document)
        changed["questions"][0]["responses"][0].update(state="unknown", value=None)
        self.assert_result(changed, False, recorded)
        changed = copy.deepcopy(document)
        changed["questions"][0]["responses"][0]["provenance"]["attribution"] = "another user"
        self.assert_result(changed, False, recorded)
        changed = copy.deepcopy(document)
        changed["questions"][0]["responses"][0]["provenance"]["recorded_at"] = "2026-11-25T18:00:00Z"
        self.assert_result(changed, False, recorded)
        changed = copy.deepcopy(document)
        changed["questions"][0]["id"] = "Q_NEW_SUBJECT"
        changed["questions"][0]["item_refs"] = ["UF_BOOK"]
        self.assert_result(changed, False, recorded)
        self.assert_result(copy.deepcopy(REQUEST), False, recorded)

    def test_C15_modelspec_consistency(self):
        self.assert_result(copy.deepcopy(REQUEST), True, MODELSPEC)
        changed_goal = MODELSPEC.replace("Prevent lost bookings | 10", "Prevent slow responses | 10")
        self.assert_result(copy.deepcopy(REQUEST), False, changed_goal)
        changed_ideal = MODELSPEC.replace("The responsible team is known.", "The owner is available.")
        self.assert_result(copy.deepcopy(REQUEST), False, changed_ideal)
        document = copy.deepcopy(REQUEST)
        document["models"][0]["quality"]["dimensions"][0]["gap_refs"] = ["G_OTHER"]
        self.assert_result(document, False, MODELSPEC)
        document = copy.deepcopy(REQUEST)
        document["models"][0]["quality"]["score"] = 6
        self.assert_result(document, False, MODELSPEC)
        document = copy.deepcopy(REQUEST)
        document["questions"][0]["item_refs"] = ["E_MISSING"]
        self.assert_result(document, False, MODELSPEC)
        document = copy.deepcopy(REQUEST)
        document["questions"][0].update(source_refs=["S_COMMENT_ONLY"], gap_refs=["G_COMMENT_ONLY"])
        stale = MODELSPEC + "\n<!-- S_COMMENT_ONLY and G_COMMENT_ONLY were removed. -->\n"
        self.assert_result(document, False, stale)

    def test_C15_ids_with_dash_descriptions(self):
        cases = [
            ("gap", MODELSPEC.replace("| G_OWNER; owner unknown |", "| G_OWNER - owner unknown |"), True),
            ("source", MODELSPEC.replace("### S_1: Workload input", "### S_1 - Workload input"), True),
            ("confidence", MODELSPEC.replace("| M_BOOKING; model |", "| M_BOOKING - planning container; model |"), True),
            ("different gap", MODELSPEC.replace("| G_OWNER; owner unknown |", "| G_OTHER_OWNER - owner unknown |"), False),
            ("different source", MODELSPEC.replace("### S_1: Workload input", "### S_2 - S_1 mentioned"), False),
            ("different confidence", MODELSPEC.replace("| M_BOOKING; model |", "| M_OTHER - M_BOOKING mentioned |"), False),
        ]
        for label, modelspec, valid in cases:
            with self.subTest(label=label):
                self.assert_result(copy.deepcopy(REQUEST), valid, modelspec)

        modelspec = MODELSPEC.replace(
            "| M_BOOKING; model | high; the goal is supplied | S_1 | none | new |",
            "| M_BOOKING - planning container; model | low - context is limited | S_1 (input and limitations) | G_OWNER | new |",
        ).replace("| G_OWNER; owner unknown |", "| G_OWNER - owner unknown |")
        self.assert_result(copy.deepcopy(REQUEST), True, modelspec)

        document = json.loads(
            json.dumps(REQUEST).replace("M_BOOKING", "M-BOOKING")
            .replace("G_OWNER", "G-OWNER").replace("S_1", "S-1")
        )
        modelspec = MODELSPEC.replace("M_BOOKING", "M-BOOKING").replace(
            "G_OWNER", "G-OWNER"
        ).replace("S_1", "S-1")
        self.assert_result(document, True, modelspec)

    def test_C15_ids_with_slash_descriptions(self):
        cases = [
            ("gap", MODELSPEC.replace("| G_OWNER; owner unknown |", "| G_OWNER / owner unknown |"), True),
            ("source", MODELSPEC.replace("### S_1: Workload input", "### S_1 / Workload input"), True),
            ("confidence", MODELSPEC.replace("| M_BOOKING; model |", "| M_BOOKING / goal and health meaning |"), True),
            ("different gap", MODELSPEC.replace("| G_OWNER; owner unknown |", "| G_OTHER_OWNER / owner unknown |"), False),
            ("different source", MODELSPEC.replace("### S_1: Workload input", "### S_2 / S_1 mentioned"), False),
            ("different confidence", MODELSPEC.replace("| M_BOOKING; model |", "| M_OTHER / M_BOOKING mentioned |"), False),
        ]
        for label, modelspec, valid in cases:
            with self.subTest(label=label):
                self.assert_result(copy.deepcopy(REQUEST), valid, modelspec)

        model_id = "/subscriptions/example/resourceGroups/demo/providers/Microsoft.CloudHealth/healthModels/sample"
        document = json.loads(json.dumps(REQUEST).replace("M_BOOKING", model_id))
        modelspec = MODELSPEC.replace("M_BOOKING", model_id)
        self.assert_result(document, True, modelspec)
        for suffix, section in (("/child", "summary"), ("-copy", "summary"), ("/child", "dimension")):
            with self.subTest(suffix=suffix, section=section):
                if section == "summary":
                    changed = modelspec.replace(
                        f"| {model_id} | Prevent lost bookings |",
                        f"| {model_id}{suffix} | Prevent lost bookings |",
                    )
                else:
                    changed = modelspec.replace(
                        f"| {model_id}; D_OWNER |",
                        f"| {model_id}{suffix}; D_OWNER |",
                    )
                self.assert_result(document, False, changed)


if __name__ == "__main__":
    unittest.main()
