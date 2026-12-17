"""Duration geometry over bounded rational inputs. No sampling or floating-point equality."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from fractions import Fraction as Q

from . import __version__

METHODS = ("hold", "span", "linear")
UNIT = {"ms": Q(1, 1000), "s": Q(1), "min": Q(60), "frame": None}
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,12}|/[1-9][0-9]{0,11})?")
LIMIT = 256


class InputError(ValueError):
    """The record has no unique supported interpretation."""


def parse_number(value):
    # Reject implicit rounding and JSON true == 1.
    if type(value) not in (int, str) or not NUMBER.fullmatch(str(value)):
        raise InputError("Use an integer, quoted decimal or fraction with at most 12 digits per part.")
    return Q(value)


def exact(value):
    return str(value)


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf8")).hexdigest()


def loads(text):
    def pairs(xs):
        result = dict(xs)
        if len(result) != len(xs):
            raise InputError("Duplicate JSON field.")
        return result

    def reject(s):
        raise InputError("Quote decimals and fractions. Nonfinite values are invalid.")

    if len(text) > 131072:
        raise InputError("Input exceeds the size limit.")
    return json.loads(text, object_pairs_hook=pairs, parse_float=reject, parse_constant=reject)


def convert(value, source, target):
    if any(type(u) is not str or u not in UNIT for u in (source, target)):
        raise InputError("Choose ms, s, min or frame.")
    if source == target:
        return value
    if "frame" in (source, target):
        raise InputError("Frame indices cannot be converted to physical time without acquisition metadata.")
    return value * UNIT[source] / UNIT[target]


def check_fields(obj, required, optional=()):
    if type(obj) is not dict or set(obj) - set(required) - set(optional) or set(required) - set(obj):
        raise InputError("Unexpected or missing fields. Required fields are " + ", ".join(required) + ".")


@dataclass(frozen=True)
class Trace:
    time: tuple[Q, ...]
    signal: tuple[Q, ...]
    low: Q
    high: Q
    unit: str

    @classmethod
    def read(cls, obj):
        check_fields(obj, ("time", "signal", "band", "unit"))
        t, x, band = (obj[k] for k in ("time", "signal", "band"))
        if any(type(v) is not list for v in (t, x, band)) or not 2 <= len(t) == len(x) <= LIMIT or len(band) != 2:
            raise InputError("Use two band limits and 2–256 paired observations.")
        times, signals, (lo, hi) = (tuple(map(parse_number, v)) for v in (t, x, band))
        convert(Q(0), obj["unit"], obj["unit"])
        if any(a >= b for a, b in zip(times, times[1:])):
            raise InputError("Times must be strictly increasing in acquisition order.")
        if lo > hi:
            raise InputError("The lower band limit exceeds the upper one.")
        return cls(times, signals, lo, hi, obj["unit"])


def interval(a, b, x, y, low, high, method):
    """Return one time witness for each positive-width part of the gap."""
    if low > high:
        return None
    if method == "hold":
        return (a, b) if low <= x <= high else None
    if method == "span":
        return (a, b) if low <= x <= high and low <= y <= high else None
    if method != "linear":
        raise InputError("Unknown duration convention.")
    if x == y:
        return (a, b) if low <= x <= high else None
    left, right = sorted(((low - x) / (y - x), (high - x) / (y - x)))
    left, right = max(Q(0), left), min(Q(1), right)
    if left >= right:
        return None
    return (a + left * (b - a), a + right * (b - a))


def measure(trace, method, margin=Q(0)):
    lo, hi = trace.low - margin, trace.high + margin
    witnessed = []
    total = Q(0)
    for i, (a, b) in enumerate(zip(trace.time, trace.time[1:])):
        p = interval(a, b, trace.signal[i], trace.signal[i + 1], lo, hi, method)
        if p:
            left, right = p
            if not a <= left < right <= b:
                raise ArithmeticError("Invalid interval evidence.")
            total += right - left
            if total.denominator.bit_length() > 4096:
                raise InputError("Exact sum too complex. Split into shorter adjacent records.")
            witnessed.append((i, left, right))
    return total, witnessed


def verify(record):
    """Make all conventions visible. Only an explicit convention authorizes a verdict."""
    check_fields(record, ("trace", "claim", "method"), ("amplitude_error", "instruction"))
    trace = Trace.read(record["trace"])
    method = record["method"]
    if method not in (*METHODS, "ambiguous", "unsupported"):
        raise InputError("Unknown duration convention.")
    if "instruction" in record:
        text = record["instruction"]
        if type(text) is not str or not text.strip() or len(text) > 800 or "<|" in text:
            raise InputError("Use a short plain measurement instruction.")
    check_fields(record["claim"], ("value", "unit"), ("tolerance",))
    c = record["claim"]
    value = convert(parse_number(c["value"]), c["unit"], trace.unit)
    tol = convert(parse_number(c.get("tolerance", 0)), c["unit"], trace.unit)
    err = parse_number(record.get("amplitude_error", 0))
    if min(value, tol, err) < 0:
        raise InputError("Claim, tolerance and amplitude error must be nonnegative.")
    from .reference import crosscheck
    alternatives = {}
    for kind in METHODS:
        total, spans = measure(trace, kind)
        lower = measure(trace, kind, -err)[0] if err else total
        upper = measure(trace, kind, err)[0] if err else total
        if not Q(0) <= lower <= total <= upper <= trace.time[-1] - trace.time[0]:
            raise ArithmeticError("Envelope violates observation time.")
        if not crosscheck(trace, kind, total, spans):
            raise ArithmeticError("Independent integrator mismatch.")
        if value - tol <= lower and upper <= value + tol:
            result = "supported"
        elif lower > value + tol or upper < value - tol:
            result = "contradicted"
        else:
            result = "unresolved"
        alternatives[kind] = dict(duration=exact(total), envelope=[exact(lower), exact(upper)],
                                  evidence=[[i, exact(a), exact(b)] for i, a, b in spans], verdict=result)
    verdict = alternatives[method]["verdict"] if method in METHODS else (
        "clarify" if method == "ambiguous" else "outside_scope")
    report = dict(version=__version__, record_sha256=digest(record), method=method, verdict=verdict,
                  unit=trace.unit, value=exact(value), tolerance=exact(tol), amplitude_error=exact(err),
                  alternatives=alternatives)
    return report


def certify(record):
    result = verify(record)
    return dict(record=record, result=result, sha256=digest(result))


def replay(bundle):
    check_fields(bundle, ("record", "result", "sha256"))
    return digest(bundle) == digest(certify(bundle["record"]))
