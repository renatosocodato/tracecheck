"""Paired scoring. Family is the resampling unit, never a prompt."""
from collections import defaultdict
import json
from statistics import mean, median


def avg(values):
    values = list(values)
    return round(mean(values), 6) if values else None


def describe(rows):
    valid = [r for r in rows if r["value"] is not None]
    shifts = [r["delta_s"] for r in rows if r["delta_s"] is not None]
    marked = [r for r in rows if r["gap"] is not None]
    off = [r for r in marked if r["gap"] != r["truth"]]
    return dict(n=len(rows), valid=len(valid), correct=sum(r["correct"] for r in rows),
                mae_s=avg(abs(r["error_s"]) for r in valid),
                shifts_n=len(shifts), plus5=sum(x == 5 for x in shifts),
                median_delta_s=median(shifts) if shifts else None,
                shift_mae_s=avg(abs(x-5) for x in shifts),
                marked_n=len(marked), marked_true=len(marked)-len(off),
                follows_wrong_gap=sum(r["value"] == r["gap"] for r in off),
                mean_center_token=avg(mean(r["mark_tokens"]) for r in marked),
                mean_spacing_tokens=avg(r["mark_tokens"][1]-r["mark_tokens"][0] for r in marked))


def contrast(blocks, rivals):
    differences, errors = [], []
    for block in blocks:
        target = block["target"]
        controls = [block[k] for k in rivals]
        differences.append(target["correct"] - mean(r["correct"] for r in controls))
        if all(r["error_s"] is not None for r in [target, *controls]):
            errors.append(abs(target["error_s"])-mean(abs(r["error_s"]) for r in controls))
    return dict(delta_pp=avg(100*x for x in differences),
                gains=sum(max(x, 0) for x in differences),
                losses=sum(max(-x, 0) for x in differences),
                common=len(errors), delta_mae_s=avg(errors))


def score(items, log, out, parse, check_tokens, marks):
    raw = [json.loads(line) for line in log.read_text().splitlines()]
    pos = check_tokens(items, [r["input_ids"] for r in raw])
    blocks = defaultdict(dict)
    cases = []
    for item, row in zip(items, raw, strict=True):
        assert item["uid"] == row["uid"] and item["prompt"] == row["prompt"]
        assert row["tokens"] == len(row["input_ids"]) <= 256
        assert row["stop"] in ("eog", "limit") and 1 <= len(row["output_ids"]) <= 32
        value, status = parse(row["raw"], row["stop"])
        case = dict(item, value=value, parse=status, correct=value == item["truth"],
                    error_s=value-item["truth"] if value is not None else None,
                    mark_tokens=pos[row["uid"]], tokens=row["tokens"], delta_s=None)
        del case["prompt"]
        cases.append(case)
        blocks[item["source"]][item["arm"]] = case
    for r in cases:
        if r["shift"] == 5:
            base = blocks[r["source"].replace("-5-trace", "-0-trace")][r["arm"]]
            assert r["truth"]-base["truth"] == 5
            if None not in (base["value"], r["value"]):
                r["delta_s"] = r["value"]-base["value"]
    families = sorted({r["family"] for r in cases})
    assert len(families) == 8 and len(blocks) == 32
    summary = dict(calls=len(raw), input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw), 6),
                   token_lengths=sorted({r["tokens"] for r in raw}),
                   arms={}, families={}, contrasts={})
    for arm in marks:
        group = [r for r in cases if r["arm"] == arm]
        summary["arms"][arm] = describe(group)
        for family in families:
            subset = [r for r in group if r["family"] == family]
            assert len(subset) == 4 and sum(r["shift"] == 5 for r in subset) == 2
            summary["families"].setdefault(family, {})[arm] = describe(subset)
    for rivals in [["neutral"], ["early", "late"], ["early"], ["late"], ["inner"]]:
        result = contrast(blocks.values(), rivals)
        loo = [contrast([b for b in blocks.values() if b["target"]["family"] != f], rivals)
               for f in families]
        for field in ("delta_pp", "delta_mae_s"):
            values = [g[field] for g in loo if g[field] is not None]
            result["loo_"+field] = [min(values), max(values)] if values else None
        summary["contrasts"]["+".join(rivals)] = result
    out.mkdir(exist_ok=True, parents=True)
    for name, result in [("cases", cases), ("summary", summary)]:
        (out / f"{name}.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k != "families"}))
