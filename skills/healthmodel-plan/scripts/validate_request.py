#!/usr/bin/env python3
"""Check cross-field constraints in a health-model request for answers."""

import argparse
import json
import math
import re
from datetime import datetime
from pathlib import Path


SPECIFICITY = {
    "boolean": 5,
    "number": 4,
    "single_select": 4,
    "multi_select": 3,
    "list": 2,
    "text": 1,
}


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def check_bounds(lower, upper, path, errors, integer=False):
    valid = lambda value: type(value) is int if integer else number(value)
    if lower is not None and (not valid(lower) or (integer and lower < 0)):
        errors.append(f"{path}: invalid minimum")
    if upper is not None and (not valid(upper) or (integer and upper < 0)):
        errors.append(f"{path}: invalid maximum")
    if lower is not None and upper is not None and valid(lower) and valid(upper) and lower > upper:
        errors.append(f"{path}: minimum exceeds maximum")


def check_format(fmt, path, errors):
    if not isinstance(fmt, dict) or not isinstance(fmt.get("type"), str) or fmt["type"] not in SPECIFICITY:
        errors.append(f"{path}: unknown answer format")
        return
    kind = fmt["type"]
    if kind == "number":
        check_bounds(fmt.get("minimum"), fmt.get("maximum"), path, errors)
    elif kind in ("single_select", "multi_select"):
        options = fmt.get("options")
        if not isinstance(options, list) or not options:
            errors.append(f"{path}: options must be a nonempty list")
            return
        values = []
        for option in options:
            if not isinstance(option, dict) or not isinstance(option.get("value"), str) or not option["value"] or not isinstance(option.get("label"), str) or not option["label"]:
                errors.append(f"{path}: every option needs a value and label")
            else:
                values.append(option["value"])
        if len(values) != len(set(values)):
            errors.append(f"{path}: duplicate option values")
        if type(fmt.get("allow_other")) is not bool:
            errors.append(f"{path}: allow_other must be boolean")
    elif kind == "text":
        check_bounds(fmt.get("min_length"), fmt.get("max_length"), path, errors, integer=True)
    elif kind == "list":
        check_bounds(fmt.get("min_items"), fmt.get("max_items"), path, errors, integer=True)
        item = fmt.get("item_format")
        if not isinstance(item, dict) or item.get("type") not in ("boolean", "number", "single_select", "text"):
            errors.append(f"{path}: invalid list item format")
        else:
            check_format(item, f"{path}.item_format", errors)


def check_value(fmt, value, path, errors, nullable=False):
    if value is None and nullable:
        return
    if not isinstance(fmt, dict):
        return
    kind = fmt.get("type")
    if kind == "boolean":
        if type(value) is not bool:
            errors.append(f"{path}: expected a boolean")
    elif kind == "number":
        if not number(value):
            errors.append(f"{path}: expected a finite number")
        elif ((number(fmt.get("minimum")) and value < fmt["minimum"])
              or (number(fmt.get("maximum")) and value > fmt["maximum"])):
            errors.append(f"{path}: outside numeric bounds")
    elif kind in ("single_select", "multi_select"):
        values = value if kind == "multi_select" and isinstance(value, list) else [value]
        if kind == "multi_select" and not isinstance(value, list):
            errors.append(f"{path}: expected a list of choices")
            return
        options = fmt.get("options")
        if not isinstance(options, list):
            return
        allowed = {option.get("value") for option in options if isinstance(option, dict) and isinstance(option.get("value"), str)}
        if any(not isinstance(item, str) or not item or (item not in allowed and not fmt.get("allow_other")) for item in values):
            errors.append(f"{path}: value is not an allowed choice")
        elif len(values) != len(set(values)):
            errors.append(f"{path}: duplicate selected values")
    elif kind in ("text", "list"):
        expected = str if kind == "text" else list
        if not isinstance(value, expected):
            errors.append(f"{path}: expected {expected.__name__}")
            return
        prefix = "length" if kind == "text" else "items"
        lower = fmt.get(f"min_{prefix}")
        upper = fmt.get(f"max_{prefix}")
        if ((type(lower) is int and len(value) < lower)
                or (type(upper) is int and len(value) > upper)):
            errors.append(f"{path}: outside {prefix} bounds")
        if kind == "list":
            for index, item in enumerate(value):
                check_value(fmt.get("item_format"), item, f"{path}[{index}]", errors)


def contains_id(text, value):
    return bool(re.search(
        r"(?<![A-Za-z0-9_/-])" + re.escape(value) + r"(?![A-Za-z0-9_/-]|[.:][A-Za-z0-9_])",
        text,
    ))


def reference_id(text):
    return re.split(r";|:\s+|\s+[-/]\s+", text, maxsplit=1)[0].strip(" `*")


def reference_tokens(text, prefix):
    pattern = rf"(?<![A-Za-z0-9_]){prefix}(?:[_-][A-Za-z0-9_.:-]+|[0-9]+)(?![A-Za-z0-9_])"
    return {ref.rstrip(".:") for ref in re.findall(pattern, text)}


def is_closed_gap(status):
    return bool(re.match(r"^(done|resolved|closed)\b", status, re.IGNORECASE))


def absence_label(text):
    label = " ".join(text.strip(" `*.").casefold().split())
    return bool(re.fullmatch(
        r"(?:unknown|none(?:\s+(?:identified|supplied|specified|stated|provided))?"
        r"|not\s+(?:identified|supplied|specified|stated|provided)"
        r"|no\s+(?:(?:identified|supplied|specified|stated|provided)\s+)?concerns?"
        r"(?:\s+(?:identified|supplied|specified|stated|provided))?)",
        label,
    ))


def absence_only(text):
    subjects = {
        "availability", "responsiveness", "correctness", "data freshness",
        "reliability", "performance", "latency", "throughput", "priority", "priorities", "notification priority",
        "expectations", "service expectations", "user impact", "users", "callers",
        "calling systems", "users or calling systems",
    }
    clauses = [part.strip().casefold() for part in re.split(r"[.;]", text) if part.strip()]
    if not clauses:
        return False
    subject = (
        r"(?:(?:user|service|operational|reliability|performance|notification|documented|explicit|attributable)\s+)?"
        r"(?:concerns?|impact(?:\s+statement)?|expectations?|commitments?|priority|priorities"
        r"|availability|responsiveness|correctness|data\s+freshness|reliability|performance|latency|throughput)"
    )
    separator = r"(?:\s*,\s*(?:(?:or|and)\s+)?|\s+(?:or|and)\s+)"
    for clause in clauses:
        if absence_label(clause):
            continue
        if re.fullmatch(
            rf"no\s+{subject}(?:{separator}{subject})*\s+"
            r"(?:(?:is|are|was|were|has\s+been|have\s+been)\s+)?"
            r"(?:supplied|provided|stated|identified|evidenced|attributable|known)",
            clause,
        ):
            continue
        match = re.fullmatch(r"(.+?)\s+(?:is|are|remain|remains)\s+unknown", clause)
        if not match:
            return False
        names = re.sub(r",\s+and\s+", ", ", match.group(1))
        names = re.split(r"\s*,\s*|\s+and\s+", names)
        for name in names:
            name = re.sub(r"^(?:(?:the|their|any|other|affected)\s+)+", "", name)
            if name not in subjects:
                return False
    return True


def model_scoped_missing_input(cells, model_ids):
    if len(cells) < 4:
        return None
    if not absence_only(cells[1]):
        return None
    label = " ".join(cells[0].strip(" `*").split())
    for model_id in model_ids:
        if not isinstance(model_id, str) or not label.startswith(model_id):
            continue
        suffix = label[len(model_id):]
        if not suffix or not (suffix[0].isspace() or suffix[0] == ";" or suffix.startswith(": ")):
            continue
        category = suffix.strip()
        if category.startswith((";", ":")):
            category = category[1:].strip()
        elif category.startswith(("- ", "/ ")):
            category = category[2:].strip()
        category = re.sub(r"\s+-\s+none attributable$", "", category.casefold())
        if absence_label(category) or category in {
            "concern", "concerns", "primary concern", "user concerns",
            "operational concerns", "service users and callers",
        }:
            return model_id
    return None


def same_timestamp(left, right):
    if left is None or right is None:
        return left is right
    try:
        first = datetime.fromisoformat(left.replace("Z", "+00:00"))
        second = datetime.fromisoformat(right.replace("Z", "+00:00"))
        return first.utcoffset() is not None and second.utcoffset() is not None and first == second
    except (AttributeError, ValueError):
        return False


def check_time(value, path, errors, nullable=False):
    if value is None and nullable:
        return
    try:
        if not isinstance(value, str) or "T" not in value:
            raise ValueError("missing timestamp")
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError("missing timezone")
    except ValueError:
        errors.append(f"{path}: expected a timezone-bearing timestamp")


def has_supersession_cycle(questions):
    graph = {
        question["id"]: [ref for ref in question.get("superseded_by", []) if isinstance(ref, str)]
        for question in questions
        if isinstance(question.get("id"), str) and isinstance(question.get("superseded_by"), list)
    }
    incoming = dict.fromkeys(graph, 0)
    for replacements in graph.values():
        for replacement in replacements:
            if replacement in incoming:
                incoming[replacement] += 1
    ready = [question_id for question_id, count in incoming.items() if count == 0]
    visited = 0
    while ready:
        question_id = ready.pop()
        visited += 1
        for replacement in graph[question_id]:
            if replacement in incoming:
                incoming[replacement] -= 1
                if incoming[replacement] == 0:
                    ready.append(replacement)
    return visited != len(graph)


def check_modelspec(document, text, errors):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    rows = []
    summaries = []
    confidence_items = []
    confidence_rows = []
    material_items = set()
    sources = set()
    gaps = {}
    history = {}
    pending_absences = []
    model_ids = [model.get("id") for model in document["models"]]
    in_quality = False
    in_confidence = False
    section = ""
    item_sections = {
        "Health modelling strategy", "User concerns and priorities", "User flows",
        "System flows", "Relationship plan", "Alerts", "Derived entity plan", "Signals",
        "Gaps and open decisions",
    }
    headers = {
        "Model Name", "Concern or priority", "Flow", "Relationship", "Alert",
        "Model and entity identity/role", "Signal", "Gap or conflict",
    }
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            in_quality = section == "Model quality"
            in_confidence = section == "Evidence and confidence register"
        if section == "Shared source material" and line.startswith("### "):
            source = reference_id(line[4:])
            if source:
                if source in sources:
                    errors.append(f"modelspec: duplicate source {source!r}")
                sources.add(source)
        if section == "Request response history" and line.lstrip().startswith("|"):
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if cells and cells[0] != "Question ID" and not re.fullmatch(r"[-: ]+", cells[0]):
                if len(cells) != 12:
                    errors.append("modelspec: response history row must have 12 columns")
                elif cells[1] in history:
                    errors.append(f"modelspec: duplicate response history {cells[1]!r}")
                else:
                    history[cells[1]] = cells
        if section in item_sections and line.lstrip().startswith("|"):
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if cells and cells[0] not in headers and not re.fullmatch(r"[-: ]+", cells[0]):
                if section == "User concerns and priorities":
                    if absence_label(cells[0]):
                        if len(cells) >= 4 and absence_only(cells[1]):
                            pending_absences.append((None, cells))
                        else:
                            errors.append("modelspec: an absence row cannot contain a stated concern")
                        continue
                    model_id = model_scoped_missing_input(cells, model_ids)
                    if model_id is not None:
                        pending_absences.append((model_id, cells))
                        continue
                parts = cells[0].split(";")
                item = parts[1] if section == "Derived entity plan" and len(parts) > 1 else parts[0]
                item = reference_id(item)
                if section == "User concerns and priorities" and item in model_ids:
                    errors.append("modelspec: each concern needs a stable ID")
                    continue
                if item and "<" not in item and not any(char.isspace() for char in item):
                    if section == "Gaps and open decisions":
                        if item in gaps:
                            errors.append(f"modelspec: duplicate gap {item!r}")
                        if len(cells) < 7:
                            errors.append(f"modelspec: gap {item!r} must include all seven columns")
                        gaps[item] = cells
                    if section != "Gaps and open decisions" or (len(cells) > 1 and cells[1].lower().startswith("assumption")):
                        material_items.add(item)
                elif section == "User concerns and priorities":
                    errors.append("modelspec: each concern needs a stable ID")
                if section in ("User flows", "System flows"):
                    material_items.update(re.findall(r"\bOBJ_[A-Za-z0-9_]+\b", " ".join(cells)))
        if in_confidence and line.lstrip().startswith("|"):
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if cells and cells[0] != "Model/item ID and material claim" and not re.fullmatch(r"[-: ]+", cells[0]):
                identities = reference_id(cells[0]).split(",")
                confidence_items.extend(identity.strip(" `*") for identity in identities)
                if "*" in cells[0]:
                    errors.append("modelspec: confidence entries must name exact item IDs")
                if (len(cells) < 5 or any(not cell for cell in cells[:5])
                        or not re.search(r"\b(high|medium|low|unknown)\b", cells[1], re.IGNORECASE)
                        or not re.sub(r"\b(high|medium|low|unknown)\b|[\s;,:/]", "", cells[1], flags=re.IGNORECASE)):
                    errors.append(f"modelspec: confidence entry {cells[0]!r} needs a level, rationale, sources, gaps and status")
                else:
                    confidence_rows.append(cells)
        if in_quality and line.lstrip().startswith("|"):
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if len(cells) >= 6:
                rows.append(cells)
            elif len(cells) == 5:
                summaries.append(cells)
    for model_id, cells in pending_absences:
        subject = model_id or "concerns"
        if reference_tokens(cells[2], "S") - sources or reference_tokens(cells[2], "G") - gaps.keys():
            errors.append(f"modelspec: missing input for {subject!r} has unregistered sources or gaps")
        referenced = [
            row for gap, row in gaps.items()
            if contains_id(cells[2], gap) and len(row) >= 7
            and row[1].casefold().startswith(("user input", "research/lookup"))
            and (row[-1].strip().casefold() in {"new", "open", "pending", "in progress", "blocked"}
                 or row[-1].strip().casefold().startswith("problem:"))
        ]
        if not referenced:
            errors.append(f"modelspec: missing input for {subject!r} needs an open user-input or research gap")
        elif model_id is not None:
            material_items.add(model_id)
    source_refs = set()
    gap_refs = set()
    for model in document["models"]:
        for dimension in model["quality"]["dimensions"]:
            source_refs.update(dimension["source_refs"])
            gap_refs.update(dimension["gap_refs"])
    confidence_refs = {model["id"] for model in document["models"]} | material_items
    for question in document["questions"]:
        source_refs.update(question["source_refs"])
        source_refs.update(question["resolution_sources"])
        gap_refs.update(question["gap_refs"])
        if question["status"] == "open":
            confidence_refs.update(question["item_refs"])
        for item in question["item_refs"]:
            if not contains_id(text, item):
                errors.append(f"modelspec: item {item!r} is missing")
        for response in question["responses"]:
            source = response["provenance"]["source_ref"]
            if source is not None:
                source_refs.add(source)
                if response["state"] in ("unknown", "declined", "planned"):
                    for gap in question["gap_refs"]:
                        row = gaps.get(gap)
                        if row and len(row) >= 7 and is_closed_gap(row[-1]) and contains_id(row[-2], source):
                            errors.append(f"modelspec: {response['state']} response cannot resolve {gap!r}")
        if question["status"] == "resolved":
            for gap in question["gap_refs"]:
                row = gaps.get(gap)
                if not row or len(row) < 7 or not is_closed_gap(row[-1]):
                    errors.append(f"modelspec: resolved question {question['id']} still has open gap {gap!r}")
                elif not any(contains_id(row[-2], source) for source in question["resolution_sources"]):
                    errors.append(f"modelspec: resolution sources for {gap!r} differ")
    for source in sorted(source_refs):
        if source not in sources:
            errors.append(f"modelspec: source {source!r} is not registered")
    for gap in sorted(gap_refs):
        if gap not in gaps:
            errors.append(f"modelspec: gap {gap!r} is not registered")
    response_ids = set()
    for question in document["questions"]:
        for response in question["responses"]:
            response_id = response["id"]
            response_ids.add(response_id)
            row = history.get(response_id)
            provenance = response["provenance"]
            if row is None:
                if provenance["source_ref"] is not None:
                    errors.append(f"modelspec: response history {response_id!r} is missing")
                continue
            try:
                value, models, items, actor, location, provided, recorded = (
                    json.loads(row[index].replace(r"\|", "|"), parse_constant=reject_constant)
                    for index in (3, 4, 5, 7, 8, 9, 10)
                )
                same_value = json.dumps(value, sort_keys=True) == json.dumps(response["value"], sort_keys=True)
                same_subjects = (isinstance(models, list) and isinstance(items, list)
                                 and set(models) == set(question["model_refs"])
                                 and set(items) == set(question["item_refs"]))
            except (TypeError, ValueError, json.JSONDecodeError):
                errors.append(f"modelspec: response history {response_id!r} contains invalid JSON")
                continue
            source = None if row[6] == "null" else row[6]
            if (row[0] != question["id"] or row[2] != response["state"] or not same_value
                    or not same_subjects or source != provenance["source_ref"]
                    or actor != provenance["attribution"] or location != provenance["location"]
                    or not same_timestamp(provided, provenance["provided_at"])
                    or not same_timestamp(recorded, provenance["recorded_at"])):
                errors.append(f"modelspec: response history {response_id!r} differs from the request")
    for response_id in history.keys() - response_ids:
        errors.append(f"modelspec: response history {response_id!r} is missing from the request")
    for gap, row in gaps.items():
        if len(row) >= 7 and is_closed_gap(row[-1]):
            if not any(contains_id(row[-2], source) for source in sources):
                errors.append(f"modelspec: closed gap {gap!r} needs a registered resolution source")
    for row in confidence_rows:
        cited_sources = {source for source in sources if contains_id(row[2], source)}
        source_tokens = reference_tokens(row[2], "S")
        cited_gaps = reference_tokens(row[3], "G")
        if source_tokens - sources or cited_gaps - gaps.keys():
            errors.append(f"modelspec: confidence entry {row[0]!r} has unregistered evidence or gaps")
        if re.search(r"\b(high|medium)\b", row[1], re.IGNORECASE) and not cited_sources:
            errors.append(f"modelspec: confidence entry {row[0]!r} needs supporting evidence")
        if any(gap in gaps and is_closed_gap(gaps[gap][-1]) for gap in cited_gaps):
            errors.append(f"modelspec: confidence entry {row[0]!r} still lists a closed gap")
    for reference in sorted(confidence_refs):
        if reference not in confidence_items:
            errors.append(f"modelspec: confidence for {reference!r} is missing")
    for model in document["models"]:
        summary = [row for row in summaries if contains_id(row[0], model["id"])]
        if len(summary) != 1:
            errors.append(f"modelspec: model {model['id']} must have exactly one quality summary")
        else:
            goal = model["goal"]
            goal_text = summary[0][1].replace(r"\|", "|").strip().strip("`")
            if ((goal is None and goal_text.lower() not in ("unknown", "unavailable", "null"))
                    or (goal is not None and " ".join(goal.split()) != " ".join(goal_text.split()))):
                errors.append(f"modelspec: model {model['id']} goal differs")
            score = model["quality"]["score"]
            score_text = summary[0][3]
            if score is None:
                marker = re.sub(r"^[\s`*_]+", "", score_text)
                if not re.match(
                    r"(?:(?:the\s+)?(?:current\s+)?(?:model\s+)?(?:quality(?:\s+score)?|score)\s+(?:is\s+)?)?"
                    r"(?:currently\s+)?(?:unknown|unavailable|unassessable|unjudgeable|null|cannot\s+be\s+scored)\b",
                    marker, re.IGNORECASE,
                ):
                    errors.append(f"modelspec: model {model['id']} quality score differs")
            else:
                found = re.match(r"\s*(\d+(?:\.\d+)?)", score_text)
                if not found or float(found.group(1)) != score:
                    errors.append(f"modelspec: model {model['id']} quality score differs")
        for dimension in model["quality"]["dimensions"]:
            for gap in dimension["gap_refs"]:
                gap_row = gaps.get(gap)
                if gap_row and is_closed_gap(gap_row[-1]):
                    errors.append(f"modelspec: dimension {dimension['id']} still lists closed gap {gap!r}")
            matches = [row for row in rows if contains_id(row[0], model["id"]) and contains_id(row[0], dimension["id"])]
            path = f"modelspec: dimension {dimension['id']}"
            if len(matches) != 1:
                errors.append(f"{path} must have exactly one quality row")
                continue
            row = matches[0]
            ideal = row[1].replace(r"\|", "|").strip().strip("`")
            if " ".join(ideal.split()) != " ".join(dimension["ideal_information"].split()):
                errors.append(f"{path}: ideal information differs")
            state = re.match(r"[A-Za-z]+", row[2])
            if not state or state.group().lower() != dimension["status"]:
                errors.append(f"{path}: evidence state differs")
            for field, cell, prefix in (("source_refs", row[3], "S"), ("gap_refs", row[4], "G")):
                listed = reference_tokens(cell, prefix)
                expected = set(dimension[field])
                if any(not contains_id(cell, ref) for ref in expected) or listed - expected:
                    errors.append(f"{path}: {field} differ")


def validate(document, modelspec=None):
    errors = []
    if not isinstance(document, dict) or not isinstance(document.get("models"), list) or not isinstance(document.get("questions"), list):
        return ["root: models and questions must be lists"]
    models = document["models"]
    questions = document["questions"]
    if any(not isinstance(item, dict) for item in models + questions):
        return ["models and questions must contain objects"]
    model_ids = [model.get("id") for model in models]
    question_ids = [question.get("id") for question in questions]
    for label, ids in (("model", model_ids), ("question", question_ids)):
        if any(not isinstance(value, str) or not value for value in ids):
            errors.append(f"{label}: IDs must be nonempty strings")
        elif len(ids) != len(set(ids)):
            errors.append(f"{label}: duplicate IDs")

    for model in models:
        quality = model.get("quality")
        if not isinstance(quality, dict) or not isinstance(quality.get("dimensions"), list):
            errors.append(f"model {model.get('id')}: missing quality dimensions")
            continue
        score = quality.get("score")
        if quality.get("target") != 10:
            errors.append(f"model {model.get('id')}: quality target must be 10")
        if score is not None and (not number(score) or not 0 <= score <= 10):
            errors.append(f"model {model.get('id')}: quality score must be 0-10 or null")
        dimensions = quality["dimensions"]
        if any(not isinstance(dimension, dict) for dimension in dimensions):
            errors.append(f"model {model.get('id')}: dimensions must be objects")
            continue
        for dimension in dimensions:
            if dimension.get("status") in ("evidenced", "accepted") and (not dimension.get("source_refs") or dimension.get("gap_refs")):
                errors.append(f"model {model.get('id')}: complete dimension needs a source and no limiting gaps")
        dimension_ids = [dimension.get("id") for dimension in dimensions]
        if any(not isinstance(value, str) or not value for value in dimension_ids) or len(dimension_ids) != len(set(dimension_ids)):
            errors.append(f"model {model.get('id')}: dimension IDs must be unique")
        if score == 10 and (not model.get("goal") or not dimensions or any(dimension.get("status") not in ("evidenced", "accepted") for dimension in dimensions)):
            errors.append(f"model {model.get('id')}: a perfect score needs a known goal and complete dimensions")

    response_ids = set()
    for question in questions:
        path = f"question {question.get('id')}"
        fmt = question.get("answer_format")
        check_format(fmt, f"{path}.answer_format", errors)
        specificity = question.get("answer_specificity")
        kind = fmt.get("type") if isinstance(fmt, dict) else None
        if isinstance(kind, str) and (type(specificity) is not int or specificity != SPECIFICITY.get(kind)):
            errors.append(f"{path}: answer specificity does not match the format")
        gain = question.get("quality_gain")
        if not number(gain) or not 0 <= gain <= 10:
            errors.append(f"{path}: quality gain must be 0-10")
        model_refs = question.get("model_refs")
        if not isinstance(model_refs, list) or not model_refs or any(ref not in model_ids for ref in model_refs):
            errors.append(f"{path}: model reference is missing")
        status = question.get("status")
        if status not in ("open", "resolved", "superseded"):
            errors.append(f"{path}: invalid status")
        replacements = question.get("superseded_by")
        if not isinstance(replacements, list):
            errors.append(f"{path}: superseded_by must be a list")
        elif status == "superseded":
            if not question.get("supersession_reason") or any(ref not in question_ids or ref == question.get("id") for ref in replacements):
                errors.append(f"{path}: invalid supersession reason or replacement")
        elif replacements:
            errors.append(f"{path}: only superseded questions may have replacements")
        sources = question.get("resolution_sources")
        if not isinstance(sources, list):
            errors.append(f"{path}: resolution_sources must be a list")
            sources = []
        if status == "resolved" and not sources:
            errors.append(f"{path}: a resolved gap needs a resolution source")
        proposal = question.get("proposed_answer")
        if not isinstance(proposal, dict):
            errors.append(f"{path}: missing proposed answer")
        else:
            check_value(fmt, proposal.get("value"), f"{path}.proposed_answer", errors, nullable=True)
        responses = question.get("responses")
        if not isinstance(responses, list):
            errors.append(f"{path}: responses must be a list")
            continue
        for response in responses:
            if not isinstance(response, dict):
                errors.append(f"{path}: response must be an object")
                continue
            response_id = response.get("id")
            if not isinstance(response_id, str) or not response_id or response_id in response_ids:
                errors.append(f"{path}: missing or duplicate response ID")
            else:
                response_ids.add(response_id)
            state = response.get("state")
            value = response.get("value")
            provenance = response.get("provenance")
            if not isinstance(provenance, dict):
                errors.append(f"{path}: response provenance is missing")
                continue
            check_time(provenance.get("provided_at"), f"{path}.response {response_id}.provided_at", errors, nullable=True)
            check_time(provenance.get("recorded_at"), f"{path}.response {response_id}.recorded_at", errors)
            if state in ("answered", "planned"):
                check_value(fmt, value, f"{path}.response {response_id}", errors)
                if state == "planned" and provenance.get("source_ref") is not None and provenance["source_ref"] in sources:
                    errors.append(f"{path}: planned work is not a resolution source")
            elif state in ("unknown", "declined"):
                if value is not None:
                    errors.append(f"{path}: {state} response must have a null value")
                if provenance.get("source_ref") is not None and provenance["source_ref"] in sources:
                    errors.append(f"{path}: {state} response is not a resolution source")
            else:
                errors.append(f"{path}: invalid response state")

    if has_supersession_cycle(questions):
        errors.append("questions: supersession references form a cycle")
    if modelspec is not None:
        try:
            check_modelspec(document, modelspec, errors)
        except (KeyError, TypeError) as exc:
            errors.append(f"modelspec: cannot check malformed request: {exc}")
    return errors


def reject_constant(value):
    raise ValueError(f"{value} is not valid JSON")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("--modelspec", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        document = json.loads(args.request.read_text(encoding="utf-8"), parse_constant=reject_constant)
        modelspec = "\n".join(path.read_text(encoding="utf-8") for path in args.modelspec) if args.modelspec else None
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        parser.exit(1, f"Cannot read request or modelspec: {exc}\n")
    errors = validate(document, modelspec)
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    suffix = " Modelspec was not checked." if modelspec is None else ""
    print("Cross-field checks passed; JSON Schema validation was not performed." + suffix)


if __name__ == "__main__":
    main()
