"""Fail-closed checks for the ordinary educational candidate, not a training runner."""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from build_dataset import ROOT, build_rows, serialize


def minutes(value):
    h, m = map(int, value.split(":"))
    return h * 60 + m


def clock(value):
    h, m = divmod(value, 60)
    return f"{h:02}:{m:02}"


def normalized(text):
    text = unicodedata.normalize("NFC", text).casefold()
    text = re.sub(r"\s*(chỉ ghi đáp án\.|give only the answer\.)$", "", text)
    return " ".join(text.split())


def expected(row):
    """Resolve references independently from structured facts, by category/family."""
    name = row["family"].split(".")[1]
    f, lang = row["facts"], row["language"]
    if not row["answerable"]:
        assert row["category"] == "insufficient" or name == "unprovided_detail"
        return "không biết" if lang == "vi" else "unknown"
    a, b, c = (f.get(k) for k in "abc")
    vals = [a, b, c]
    if name == "add_purchases": return str(sum(vals))
    if name == "remaining_stationery": return str(a-sum([b,c]))
    if name == "collections": return str(sum([b]*a)+c)
    if name == "even_share": return str(Decimal(a)/Decimal(b))
    if name == "percent_of_total": return str(int(Decimal(a)*Decimal(b)/100))
    if name == "duration": return str(minutes(f["end"])-minutes(f["start"]))
    if name == "later_time": return clock(minutes(f["t"])+f["d"])
    if name == "earlier_time": return clock(minutes(f["t"])-f["d"])
    if name == "day_offset":
        days = (["thứ Hai","thứ Ba","thứ Tư","thứ Năm","thứ Sáu","thứ Bảy","Chủ nhật"] if lang == "vi"
                else ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
        return days[(days.index(f[f"{lang}_day"])+f["d"])%7]
    if name == "sessions": return str(sum([a]*b))
    if name == "max_row":
        return ["Linh","Oanh","Hải" if lang=="vi" else "Hai"][vals.index(max(vals))]
    if name == "min_row": return "ABC"[vals.index(min(vals))]
    if name == "row_sum": return str(sum([a,c]))
    if name == "field_lookup": return "MNP"[vals.index(f["target"])]
    if name == "difference": return str(abs(a-c))
    if name == "identifier": return f["code"]
    if name == "role_assignment": return b
    if name == "replacement": return b
    if name == "exclusion": return a
    if name == "notice_field": return f["name"]
    if name == "middle_rank": return "XYZ"[vals.index(sorted(vals)[1])]
    if name == "cheapest_under_limit":
        candidates = [(v,k) for v,k in zip(vals,"PQR") if v<f["limit"]]
        return min(candidates)[1]
    if name == "ordered_names": return c
    if name == "matching_value": return "ABC"[vals.index(f["target"])]
    if name == "both_conditions":
        candidates = [k for k,v in [("X",a),("Z",c)] if v<f["limit"]]
        assert len(candidates)==1
        return candidates[0]
    if name == "recall_quantity": return str(f["quantity"])
    if name == "correct_room": return f["corrected"]
    if name == "combine_turns": return str(sum([f["first"],f["additional"]]))
    raise AssertionError(f"unhandled family {name}")


def validate():
    manifest = json.loads((ROOT/"manifest.json").read_text())
    generated = build_rows()
    rows = []
    for split in ("train", "validation"):
        blob = (ROOT/f"{split}.jsonl").read_bytes()
        subset = [json.loads(line) for line in blob.splitlines()]
        assert blob == serialize([r for r in generated if r["split"]==split]), "regeneration differs"
        assert manifest["splits"][split]["sha256"] == hashlib.sha256(blob).hexdigest()
        assert manifest["splits"][split]["rows"] == len(subset)
        assert Counter(r["language"] for r in subset) == manifest["splits"][split]["languages"]
        assert Counter(r["category"] for r in subset) == manifest["splits"][split]["categories"]
        assert Counter(r["style"] for r in subset) == manifest["splits"][split]["styles"]
        assert sum(r["answerable"] for r in subset) == manifest["splits"][split]["answerable"]
        assert all(r["split"]==split for r in subset)
        rows.extend(subset)
    assert len(rows)==manifest["total"]==len({r["id"] for r in rows})
    question_keys = set()
    families, scenarios = defaultdict(set),defaultdict(list)
    for row in rows:
        families[row["family"]].add(row["split"])
        scenarios[row["scenario"]].append(row)
        messages = row["messages"]
        assert [m["role"] for m in messages] == (["system","user","assistant","user","assistant"] if row["category"]=="dialogue" else ["system","user","assistant"])
        assert all(isinstance(m["content"],str) and m["content"].strip() for m in messages)
        q = normalized(messages[-2]["content"])
        assert q not in question_keys, f"duplicate prompt {row['id']}"
        question_keys.add(q)
        ref = expected(row)
        assert ref == row["reference_short_answer"], f"wrong reference {row['id']} {ref}"
        if row["style"] == "concise":
            assert messages[-1]["content"] == ref
        elif row["answerable"]:
            assert re.search(r"(?<!\w)"+re.escape(ref)+r"(?!\w)",messages[-1]["content"])
        else:
            assert re.search(r"chưa|thiếu|unknown|missing|not enough|cannot",messages[-1]["content"],re.I)
        assert row["status"] == "candidate_pending_independent_review"
    assert len(families)==manifest["families"]
    assert all(len(v)==1 for v in families.values()), "family overlap"
    assert len(scenarios)==manifest["scenarios"]
    for pair in scenarios.values():
        assert len(pair)==2 and {r["language"] for r in pair}=={"vi","en"}
        assert len({r["split"] for r in pair})==1
        assert pair[0]["facts"]==pair[1]["facts"]
    return {"status":"PASS_AUTOMATED_ONLY","rows_checked":len(rows),"reference_checks":len(rows),
            "unique_last_user_prompts":len(question_keys),"family_overlap":0,"scenario_overlap":0,
            "paired_scenarios":len(scenarios),"regeneration_and_hashes_match":True,
            "independent_human_review":"PENDING","model_tokenizer_preflight":"NOT_RUN"}


if __name__ == "__main__":
    print(json.dumps(validate(),ensure_ascii=False,indent=2))
