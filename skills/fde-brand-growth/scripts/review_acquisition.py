"""Offline, single-cohort sensitivity checks. No attribution or spending decisions."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
import json
import re
import sys

LIMIT = 65536
COMMON = {"mode", "evidence", "market", "currency", "start", "end", "as_of",
          "same_cohort", "deduplicated", "complete", "spend"}
RFQ = {"leads", "qualified", "pending", "benchmark"}
BENCHMARK = {"mature_and_comparable", "qualified", "won", "allowance_per_win",
             "screen_per_lead", "followup_per_qualified"}
COSTS = {"goods", "fulfillment", "payment_fees", "return_costs", "other_variable",
         "other_acquisition"}
RETAIL = COSTS | {"customers", "settled", "net_revenue", "reserve"}


class InputError(ValueError):
    """Only static messages and known field names may be returned to the caller."""


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise InputError("duplicate key")
    return data


def require(condition, reason):
    if not condition:
        raise InputError(reason)


def validate(row, fields, counts, flags):
    require(isinstance(row, dict) and set(row) == fields, "check fields against the example")
    for field in flags:
        require(type(row[field]) is bool, f"expected boolean: {field}")
    for field in counts:
        value = row[field]
        require(value is None or (type(value) is int and 0 <= value <= 10**9),
                f"invalid count: {field}")
    for field in fields - flags - counts:
        value = row[field]
        if value is None:
            continue
        require(type(value) in (int, Decimal), f"invalid amount: {field}")
        value = Decimal(value)
        require(value.is_finite() and -4 <= value.as_tuple().exponent <= 12
                and abs(value) <= 10**12, f"amount out of range: {field}")
        require(value >= 0 or field in {"net_revenue", "allowance_per_win"},
                f"negative cost: {field}")
        row[field] = value


def amount(value):
    return format(value, ".4f")


def scenario_sign(value):
    return "shortfall" if value < 0 else "surplus" if value > 0 else "break_even"


def ratio(cost, count):
    return amount(cost / count) if count else None


def rfq(row, out):
    q, pending, leads = row["qualified"], row["pending"], row["leads"]
    b = row["benchmark"]
    if b is not None:
        validate(b, BENCHMARK, {"qualified", "won"}, {"mature_and_comparable"})
        if b["won"] is not None and b["qualified"] is not None:
            require(b["won"] <= b["qualified"], "benchmark wins exceed qualified")
    if leads is not None:
        require(sum(n for n in (q, pending) if n is not None) <= leads,
                "qualified and pending exceed leads")
    if out["blocks"]:
        return
    spend = row["spend"]
    out.update(spend=amount(spend), leads=leads, qualified=q, pending=pending,
               cost_per_lead=ratio(spend, leads),
               cost_if_all_qualify=ratio(spend, q + pending),
               cost_if_none_qualify=ratio(spend, q),
               unqualified=leads - q - pending)
    if not q:
        out["warnings"].append("NO_CONFIRMED_QUALIFIED")
    if pending:
        out["warnings"].append("PENDING_REVIEW")
    if not b or not b["mature_and_comparable"] or not b["qualified"] or None in b.values():
        out["blocks"].append("NEED_COMPARABLE_BENCHMARK")
        return
    # Keep the historical denominator on both sides until the final display.
    hist = b["qualified"]
    unit = b["allowance_per_win"] * b["won"] - b["followup_per_qualified"] * hist
    fixed = (spend + leads * b["screen_per_lead"]) * hist
    gap = fixed - unit * q
    all_room = unit * pending - gap
    out.update(scenario_room_if_none=amount(-gap / hist), sign_if_none=scenario_sign(-gap),
               scenario_room_if_all=amount(all_room / hist), sign_if_all=scenario_sign(all_room))
    if unit <= 0:
        out["warnings"].append("NONPOSITIVE_UNIT_ALLOWANCE")
    else:
        needed = max(0, int(gap // unit) + int(gap % unit > 0))
        out.update(additional_qualified_needed=needed, enough_pending=needed <= pending)


def retail(row, out):
    if not row["settled"]:
        out["blocks"].append("UNSETTLED_RETURNS_OR_PAYMENTS")
    customers = row["customers"]
    if customers == 0:
        require(row["net_revenue"] in (None, 0), "nonzero revenue without customers")
        out["warnings"].append("NO_NEW_CUSTOMERS")
    if any(key != "reserve" for key in out["blocks"]):
        return
    before = row["net_revenue"] - sum(row[key] for key in COSTS)
    after = before - row["spend"]
    out.update(spend=amount(row["spend"]), customers=customers,
               ad_cost_per_customer=ratio(row["spend"], customers),
               contribution_before_ads=amount(before), contribution_after_ads=amount(after))
    if row["reserve"] is not None:
        out["room_after_reserve"] = amount(after - row["reserve"])


def review(raw: bytes) -> dict:
    require(len(raw) <= LIMIT, "input too large")
    row = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_float=Decimal)
    require(isinstance(row, dict) and row.get("mode") in ("rfq", "retail"), "invalid mode")
    inquiry = row["mode"] == "rfq"
    require(set(row) == COMMON | (RFQ if inquiry else RETAIL), "check fields against the example")
    require(row["evidence"] in ("synthetic", "observed"), "invalid evidence")
    for key, pattern in (("market", "[A-Z]{2}"), ("currency", "[A-Z]{3}")):
        require(isinstance(row[key], str) and re.fullmatch(pattern, row[key]), f"invalid {key}")
    for key in ("start", "end", "as_of"):
        require(isinstance(row[key], str) and row[key] == date.fromisoformat(row[key]).isoformat(),
                "expected ISO dates")
    require(row["start"] <= row["end"] <= row["as_of"], "invalid date order")
    flags = {"same_cohort", "deduplicated", "complete"}
    metrics = {"spend"} | ((RFQ - {"benchmark"}) if inquiry else (RETAIL - {"settled"}))
    counts = {"leads", "qualified", "pending"} if inquiry else {"customers"}
    booleans = flags if inquiry else flags | {"settled"}
    fields = metrics | booleans
    checks = {k: row[k] for k in fields}
    with localcontext() as context:
        context.prec = 50
        validate(checks, fields, counts, booleans)
        row.update(checks)
        out = {k: row[k] for k in ("mode", "evidence", "market", "currency", "start", "end", "as_of")}
        out.update(source_verified=False, business_verdict="NOT_ASSESSED", warnings=[],
                   blocks=sorted(k for k in flags if not row[k]) +
                          sorted(k for k in metrics if row[k] is None))
        (rfq if inquiry else retail)(row, out)
        return out


def main() -> int:
    try:
        result = review(sys.stdin.buffer.read(LIMIT + 1))
    except (ValueError, InvalidOperation, RecursionError) as exc:
        message = str(exc) if isinstance(exc, InputError) else "invalid input"
        print(json.dumps({"error": message}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 3 if result["blocks"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
