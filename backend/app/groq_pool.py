"""Generic educational proposals only. No learner data enters this module."""
from collections import Counter
from datetime import datetime, timezone
import json
import logging
import time

import httpx
from groq import APIConnectionError, APITimeoutError, Groq, GroqError
from jsonschema import Draft202012Validator

from . import extended_math, groq_meter, numeria, premium, settings
from .db import transaction
from .math_engine import Candidate, CONTEXT, PAIRS, RULES, SKILLS, UNIT_NAMES, UNITS, VERSION, hash_candidate, lesson_slots, number_limits, render, side_limits

logger = logging.getLogger("lamatho.pool")
_last = {"status": "idle"}


def request_failure(exc, status):
    if status in {"401", "403"}:
        return "provider_auth_" + status
    if status == "429":
        return "provider_quota_429"
    if status != "400":
        return "provider_" + status
    body = getattr(exc, "body", None)
    error = body.get("error", body) if isinstance(body, dict) else {}
    if not isinstance(error, dict):
        return "provider_400"
    code = error.get("code")
    if code in {"json_validate_failed", "output_parse_failed"}:
        return {"json_validate_failed": "provider_400_json_validation",
                "output_parse_failed": "provider_400_output_parse"}[code]
    message = str(error.get("message", "")).lower()
    if "failed to generate" in message or "generated json does not match" in message:
        return "provider_400_model_output"
    if "schema" in message and ("invalid" in message or "unsupported" in message):
        return "provider_400_schema"
    if "reasoning_effort" in message or "max_completion_tokens" in message:
        return "provider_400_parameters"
    return "provider_400"


def closed(properties):
    return {"type": "object", "additionalProperties": False, "required": list(properties), "properties": properties}


def enum(values):
    return {"type": "string", "enum": list(values)}


def candidate_schema(skill, level, kinds=None, contexts=None):
    operations = kinds if kinds is not None else SKILLS[skill]
    fields = {"skill": enum([skill]), "kind": enum(operations),
              "context": {"type": "integer", "enum": list(range(len(CONTEXT)) if contexts is None else contexts)}}
    if skill == "g01_perimeter":
        low, high = side_limits(level)
        fields["side_cm"] = {"type": "integer", "enum": list(range(low, high + 1))}
    elif skill == "m01_convert":
        fields["pair"] = enum(" → ".join(pair) for pair in PAIRS[level - 1])
        fields["quantity"] = {"type": "integer"}
    elif skill != "g01_properties":
        fields["values"] = {"type": "array", "items": {"type": "integer"}}
    return closed(fields)


def parse_candidate(item):
    if not isinstance(item, dict):
        raise ValueError("candidate object expected")
    skill = item.get("skill")
    base = {"skill", "kind", "context"}
    if skill == "g01_properties":
        if set(item) != base:
            raise ValueError("property takes no numeric parameters")
        item = {**item, "values": []}
    elif skill == "g01_perimeter":
        if set(item) != base | {"side_cm"}:
            raise ValueError("perimeter takes one side in centimetres")
        item = {key: item[key] for key in base} | {"values": [item["side_cm"]]}
    elif skill == "m01_convert" and set(item) == base | {"pair", "quantity"}:
        pair = item["pair"]
        if not isinstance(pair, str) or len(pair.split(" → ")) != 2:
            raise ValueError("incompatible unit pair")
        origin, target = pair.split(" → ")
        if origin not in UNITS or target not in UNITS:
            raise ValueError("incompatible unit pair")
        item = {key: item[key] for key in base} | {
            "values": [item["quantity"], UNIT_NAMES.index(origin), UNIT_NAMES.index(target)]
        }
    return Candidate.model_validate(item)


def structured_call(name, schema, instructions, payload, tokens):
    for attempt in range(2):
        try:
            return request_json(name, schema, instructions, payload, tokens, can_retry=attempt == 0)
        except (APIConnectionError, APITimeoutError) as exc:
            if attempt != 0 or not before_connect(exc):
                raise


def before_connect(exc):
    return isinstance(exc.__cause__, (httpx.ConnectError, httpx.ConnectTimeout))


def request_json(name, schema, instructions, payload, tokens, *, can_retry):
    ticket, path = groq_meter.admit(name, groq_meter.measure_request(schema, instructions, payload, tokens))
    headers = None
    use_function = name in {"companion_dialogue", "tutor_plan"}
    try:
        messages = [{"role": "system", "content": instructions},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False, separators=(",", ":"))}]
        args = {"model": settings.GROQ_MODEL, "max_completion_tokens": tokens, "reasoning_effort": "low",
                "include_reasoning": False, "messages": messages}
        if use_function:
            args.update(temperature=0.1, parallel_tool_calls=False,
                        tool_choice={"type": "function", "function": {"name": name}},
                        tools=[{"type": "function", "function": {"name": name, "strict": True, "parameters": schema}}])
        else:
            args["response_format"] = {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}}
        with Groq(api_key=settings.GROQ_KEY, timeout=7.0, max_retries=0) as client:
            completions = client.chat.completions
            raw_api = getattr(completions, "with_raw_response", None)
            if raw_api is None:
                result = completions.create(**args)
            else:
                response = raw_api.create(**args)
                headers = response.headers
                result = response.parse()
    except GroqError as exc:
        response = getattr(exc, "response", None)
        status = getattr(exc, "status_code", None)
        label = ("timeout" if isinstance(exc, APITimeoutError) else "connection" if isinstance(exc, APIConnectionError)
                 else "5xx" if status and status >= 500 else str(status or "error"))
        groq_meter.settle(ticket, path, label, headers=response.headers if response is not None else None,
                          reason=request_failure(exc, label), retrying=can_retry and before_connect(exc))
        raise
    except (ValueError, TypeError, AttributeError):
        groq_meter.settle(ticket, path, "invalid_response", headers=headers, reason="invalid_provider_response")
        raise
    usage = getattr(result, "usage", None)
    reason = "invalid_json"
    try:
        choice = result.choices[0]
        if getattr(choice, "finish_reason", None) == "length":
            reason = "truncated_completion"
            raise ValueError(reason)
        if use_function:
            calls = choice.message.tool_calls or []
            if len(calls) != 1 or calls[0].type != "function" or calls[0].function.name != name:
                reason = "unexpected_tool_response"
                raise ValueError(reason)
            raw = calls[0].function.arguments
        else:
            raw = choice.message.content or ""
        if len(raw) > 25000:
            raise ValueError("overlong structured response")
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("expected structured object")
        if not Draft202012Validator(schema).is_valid(parsed):
            reason = "invalid_response_schema"
            raise ValueError(reason)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        groq_meter.settle(ticket, path, "200", usage, headers, reason)
        groq_meter.validated(groq_meter.Proposal({}, ticket, path), 0, 1, reason)
        raise
    groq_meter.settle(ticket, path, "200", usage, headers)
    return groq_meter.Proposal(parsed, ticket, path)


def reserve(scope, cooldown, budget_path=None):
    now = int(time.time())
    with transaction(write=True, path=budget_path or groq_meter.path_for_budget()) as db:
        if groq_meter.block_reason(db, now):
            return False
        rate = db.execute("SELECT updated FROM groq_throttle WHERE scope=?", (scope,)).fetchone()
        if rate and now - rate[0] < cooldown:
            return False
        db.execute("INSERT INTO groq_throttle VALUES(?,?) ON CONFLICT(scope) DO UPDATE SET updated=excluded.updated", (scope, now))
        return True


def refresh(course, level, kind, locale, plan, cooldown=30, budget_path=None):
    token = groq_meter.scope(budget_path or groq_meter.path_for_budget())
    try:
        return refresh_pool(course, level, kind, locale, plan, cooldown)
    finally:
        groq_meter.reset_scope(token)


def batch_slots(plan, level):
    coverage = Counter((skill, operation) for skill, operations in lesson_slots(plan, level) for operation in operations)
    return dict(zip("abcdefghijklmnopqrstuvwxyz", (pair for pair, count in coverage.items() for _ in range(2 * count))))


def named_parameters(operation, level):
    if operation in SKILLS["g01_properties"]:
        return ("scene",)
    if operation in numeria.FRACTIONS:
        return ("left_numerator", "right_numerator", "denominator") + (("other_denominator",) if level > 1 else ())
    if operation in numeria.DECIMALS:
        unit = "tenths" if level == 1 else "hundredths"
        return (f"left_{unit}", f"right_{unit}")
    return {"read": ("number",), "compose": ("number",), "place": ("number", "place_value"),
            "decompose": ("number", "place_value"), "min": ("first", "second"), "max": ("first", "second"),
            "middle": ("first", "second", "third"),
            "add": ("left", "right"), "subtract": ("left", "right"),
            "perimeter": ("side_cm",),
            "multiply": ("groups", "group_size"), "divide_exact": ("divisor", "quotient"),
            "division_remainder": ("divisor", "quotient", "remainder", "asked")}.get(operation)


def batch_schema(slots, level):
    properties = {}
    for key, (skill, operation) in slots.items():
        if skill in extended_math.SKILLS:
            fields = extended_math.fields(operation)
            properties[key] = closed({field: ({'type': 'array', 'items': {'type': 'integer'}}
                                               if field == 'parameters' else {'type': 'integer'}) for field in fields})
            continue
        fields = named_parameters(operation, level)
        properties[key] = (closed({field: {"type": "integer"} for field in fields}) if fields else
                           {"type": "array", "items": {"type": "integer"}})
    return closed(properties)


def batch_prompt(course, level, kind, locale, slots):
    if course in extended_math.COURSES.values():
        return {'course': course, 'level': level, 'kind': kind,
                'slots': {key: f'{skill}/{operation}' for key, (skill, operation) in slots.items()},
                'domains': {f'{skill}/{operation}': {'fields': extended_math.fields(operation),
                                                    **extended_math.domain(skill, operation, level)}
                            for skill, operation in set(slots.values())}}
    formats = {operation: named_parameters(operation, level) or RULES[operation] for _, operation in slots.values()}
    if "convert" in formats:
        formats["convert"] = "[pair index starting at 0, number of complete groups (1 to 9)]"
    prompt = {"course": course, "level": level, "kind": kind, "locale": locale,
              "slots": {key: operation for key, (_, operation) in slots.items()}, "formats": formats}
    if course == "N01":
        prompt["integer_limits"] = number_limits(level)
        prompt["number_rules"] = {operation: RULES[operation] for operation in formats}
    elif course == "N02":
        prompt["operand_range"] = numeria.limits("add", level)[0]
        prompt["number_rules"] = {"range": "Each left and right operand must be an integer in operand_range.",
                                  "add": "At least one operand must be nonzero.", "subtract": "Left must be at least right."}
    elif course == "G01":
        prompt["side_limits"] = side_limits(level)
        prompt["scene_indices"] = list(range(len(CONTEXT)))
    elif course == "M01":
        prompt["unit_pairs"] = PAIRS[level - 1]
    elif course == "N03":
        prompt["multiplication_ranges"] = numeria.limits("multiply", level)
        prompt["divisor_max"] = (10, 12, 20)[level - 1]
        prompt["quotient_max"] = (10, 20, 50)[level - 1]
    elif course == "N04":
        prompt["fraction_constraints"] = numeria.DOMAINS["n04_calculate"]
    elif course == "N05":
        prompt["number_range"] = [0, (99, 9999, 99999)[level - 1]]
    else:
        prompt["domains_by_level_1_2_3"] = {skill: numeria.DOMAINS[skill] for skill, _ in slots.values()}
    return prompt


def batch_candidate(skill, operation, encoded, level, *, slot=0):
    if skill in extended_math.SKILLS:
        values = encoded['parameters'] if operation == 'shape_property' else [encoded[field] for field in extended_math.fields(operation)]
        context = slot % len(CONTEXT)
    elif operation == "convert":
        pair, groups = encoded
        pairs = PAIRS[level - 1]
        if not 0 <= pair < len(pairs) or not 1 <= groups <= 9:
            raise ValueError("incompatible unit pair")
        origin, target = pairs[pair]
        amount = groups * max(1, UNITS[target] // UNITS[origin])
        values = [amount, UNIT_NAMES.index(origin), UNIT_NAMES.index(target)]
        context = (pair + groups) % len(CONTEXT)
    elif fields := named_parameters(operation, level):
        context = slot % len(CONTEXT)
        values = [encoded[field] for field in fields]
        if operation in SKILLS["g01_properties"]:
            context, *values = values
        elif operation in numeria.FRACTIONS:
            left, right, denominator, *other = values
            values = [left, denominator, right, other[0] if other else denominator]
        elif operation in numeria.DIVISION:
            divisor, quotient, *extras = values
            remainder = extras[0] if extras else 0
            if quotient < 1 or not 0 <= remainder < divisor:
                raise ValueError("invalid division parameters")
            values = [divisor * quotient + remainder, divisor, *extras[1:]]
        elif operation in numeria.DECIMALS and level == 1:
            values = [value * 10 for value in values]
    else:
        context, *values = encoded
    return Candidate(skill=skill, kind=operation, values=values, context=context)


def refresh_pool(course, level, kind, locale, plan, cooldown):
    if not settings.groq_allowed():
        return 0
    scope = f"{course}/{level}/{kind}"
    if not reserve(scope, cooldown):
        return 0
    slots = batch_slots(plan, level)
    schema = batch_schema(slots, level)
    parsed = None
    try:
        instructions = (
            'Fill every slot using its skill/operation domain. Vary parameters across repeated slots. '
            'For properties copy one allowed integer array into parameters. For conversions, use indices from '
            'pairs_allowed and amounts that convert exactly. For time use minutes since midnight. No prose or answers.'
        ) if course in extended_math.COURSES.values() else (
            "Return one compact JSON object. Each letter in slots is one exercise. For objects, give only "
            "the named integer fields. For arrays, put a scene index from 0 to 5 followed by the stated operands. "
            "Exception: for convert return exactly two integers [pair index, complete groups], with no scene. "
            "Vary operands across repeated operations. Fractions use positive numerators smaller than their denominators. "
            "For subtraction keep the left amount at least as large as the right. "
            "For division use the given limits, remainder smaller than divisor, asked=0 for quotient or 1 for remainder. "
            "Decimal fields contain the count of the named unit, with no decimal point. "
            "Keep every slot and omit answers and prose."
        )
        parsed = structured_call('exercise_proposals', schema, instructions,
                                 batch_prompt(course, level, kind, locale, slots), 580)
        if set(parsed) != set(slots):
            raise ValueError("invalid batch")
    except (GroqError, ValueError, KeyError, TypeError, IndexError) as exc:
        _last["status"] = "fallback"
        groq_meter.validated(parsed, 0, 1, "invalid_batch")
        groq_meter.fallback("exercise_proposals", str(exc) if isinstance(exc, groq_meter.BudgetExhausted) else type(exc).__name__)
        logger.info("Groq request failed (%s)", type(exc).__name__)
        return 0

    validated_at = datetime.now(timezone.utc).isoformat()
    rows = []
    rejections = Counter()
    seen = set()
    for slot, (key, (skill, operation)) in enumerate(slots.items()):
        try:
            candidate = batch_candidate(skill, operation, parsed[key], level, slot=slot)
            render(candidate, level, "groq_validated", kind == "bonus")
            if not premium.covered(candidate, level):
                rejections["untaught_variant"] += 1
                continue
        except (ValueError, TypeError, KeyError) as exc:
            reason = str(exc) if type(exc) is ValueError else ""
            allowed = {"out of range", "expected exact integer conversion", "incompatible unit pair",
                       "operation does not match skill", "wrong number of parameters", "invalid assessment choices",
                       "incompatible fractions for level", "expected tenths at level 1", "invalid division parameters",
                       "negative subtraction", "ambiguous comparison", "invalid place", "empty decomposition"}
            rejections[reason if reason in allowed else "invalid_candidate"] += 1
            continue
        signature = hash_candidate(candidate)
        if signature in seen:
            rejections["duplicate"] += 1
            continue
        seen.add(signature)
        rows.append((course, level, kind, signature, candidate.skill, candidate.model_dump_json(),
                     locale, "groq_validated", f"{settings.GROQ_MODEL}/{VERSION}", validated_at))
    with transaction(write=True) as db:
        stored = db.executemany("INSERT INTO pool VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT DO NOTHING", rows).rowcount
    groq_meter.validated(parsed, len(rows), len(slots) - len(rows), json.dumps(rejections) if rejections else None)
    if not rows:
        groq_meter.fallback("exercise_proposals", "no_valid_candidate")
    _last["status"] = "ok" if rows else "fallback"
    logger.info("Groq batch validated: %s saved, %s rejected", stored, len(slots) - len(rows))
    return stored


def count_available(course, level, kind, excluded):
    with transaction() as db:
        rows = db.execute("SELECT skill,hash,payload FROM pool WHERE course=? AND level=? AND kind=?", (course, level, kind))
        return Counter((row["skill"], json.loads(row["payload"])["kind"]) for row in rows if row["hash"] not in excluded)


def status():
    return _last["status"]


def check_model():
    if not settings.groq_allowed():
        return False
    with Groq(api_key=settings.GROQ_KEY, timeout=7.0, max_retries=0) as client:
        return settings.GROQ_MODEL in {item.id for item in client.models.list().data}
