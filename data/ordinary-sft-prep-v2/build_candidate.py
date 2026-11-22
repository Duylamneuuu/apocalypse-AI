"""Build an isolated ordinary educational candidate supplement and review queue.

No model, networking, training or product integration. Existing v1 bytes stay frozen.
"""
import csv
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V1 = ROOT.parent / "ordinary-sft-prep-v1"
LANGS = ("vi", "en")
SYSTEM = {
    "vi": "Bạn là trợ lý học tập đời thường. Dựa trên thông tin đã cho, trả lời rõ ràng theo ngôn ngữ và định dạng được yêu cầu; nói rõ nếu thiếu dữ kiện.",
    "en": "You are an everyday learning assistant. Use the supplied information, follow the requested language and format, and acknowledge missing facts.",
}


def normalized(value):
    value = unicodedata.normalize("NFC", value).casefold()
    value = re.sub(r"\s*(chỉ ghi đáp án\.|give only the answer\.)$", "", value)
    return " ".join(value.split())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(rows):
    return ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n").encode()


def build():
    scenarios = json.loads((ROOT / "scenarios.json").read_text())
    assert len({s["id"] for s in scenarios}) == len(scenarios) == 30
    seen = Counter()
    rows = []
    for s in scenarios:
        seen[s["category"]] += 1
        split = "validation" if seen[s["category"]] == 5 else "train"
        for lang in LANGS:
            turns = s[lang]
            assert len(turns) == (2 if s["category"] == "dialogue" else 1)
            assert all(len(t) == 2 and all(isinstance(x, str) and x.strip() for x in t) for t in turns)
            msgs = [{"role": "system", "content": SYSTEM[lang]}]
            for p, a in turns:
                msgs.extend([{"role": "user", "content": p}, {"role": "assistant", "content": a}])
            rows.append({
                "id": f"ordinary.v2.{s['id']}.{lang}",
                "scenario": f"ordinary.v2.{s['id']}",
                "family": f"ordinary.v2.{s['id']}",
                "category": s["category"], "split": split,
                "language": lang,
                "final_answer_language": ("en" if lang == "vi" else "vi") if s["id"] in {"rewrite-translate-vi", "dialogue-language"} else lang,
                "answerable": s["category"] != "missing" and s["id"] != "dialogue-limits",
                "source": "new original individually drafted synthetic scenario, not human-reviewed",
                "status": "candidate_pending_independent_review", "messages": msgs,
            })
    assert seen == {c: 5 for c in ("reading", "format", "calculation", "language", "missing", "dialogue")}
    return rows


def old_rows():
    manifest = json.loads((V1 / "manifest.json").read_text())
    out = []
    for split in ("train", "validation"):
        data = (V1 / f"{split}.jsonl").read_bytes()
        assert sha(data) == manifest["splits"][split]["sha256"]
        out.extend(json.loads(line) for line in data.splitlines())
    assert len(out) == 340
    return out


def verify_objective_examples(rows):
    """Check independently computed format/calculation references, not language quality."""
    by_id = {r["id"]: r["messages"][-1]["content"] for r in rows}
    checks = 0
    for lang in LANGS:
        vi = lang == "vi"
        def answer(suffix):
            return by_id[f"ordinary.v2.{suffix}.{lang}"]
        assert answer("format-list").splitlines() == (["Trả sách", "Mua bút chì", "Gửi thiệp"] if vi else ["Return the book", "Buy a pencil", "Send a card"])
        assert answer("format-code") == "A7-KQ2-19"
        assert json.loads(answer("format-json")) == {"color":"purple","pages":80}
        assert answer("format-order") == ", ".join(map(str, sorted([28,3,17,9])))
        assert answer("format-filter").splitlines() == (["xanh lá", "xanh dương"] if vi else ["green", "blue"])
        assert int(re.match(r"[\d.,]+", answer("math-change")).group().replace(".", "").replace(",", "")) == 100000-37000-8000
        assert int(answer("math-mean").split()[0].rstrip(":")) == sum([6,8,10])//3
        assert int(answer("math-capacity").split()[0]) == (14+4-1)//4
        assert int(answer("math-passage").split()[0]) == len(range(12,19))
        assert int(answer("math-half").split()[0]) == 48-(48//2)-3
        assert int(answer("dialogue-carry").split()[0]) == 3*12+9
        checks += 11
    return checks


def artifacts():
    previous = old_rows()
    rows = build()
    previous_prompts = {normalized(m["content"]) for r in previous for m in r["messages"] if m["role"]=="user"}
    prompts = [normalized(m["content"]) for r in rows for m in r["messages"] if m["role"]=="user"]
    assert len(prompts) == len(set(prompts)) == 70
    assert not (set(prompts)&previous_prompts), "v1 prompt collision"
    all_rows = previous + rows
    assert len({r["id"] for r in all_rows}) == 400
    splits = {}
    files = {}
    for split in ("train", "validation"):
        subset = [r for r in rows if r["split"] == split]
        body = encode(subset)
        files[f"{split}.jsonl"] = body
        splits[split] = {"rows":len(subset),"sha256":sha(body),"languages":dict(Counter(r["language"] for r in subset)),
            "categories":dict(Counter(r["category"] for r in subset)),"answerable":sum(r["answerable"] for r in subset)}
    assert not ({r["family"] for r in rows if r["split"]=="train"} & {r["family"] for r in rows if r["split"]=="validation"})
    checks = verify_objective_examples(rows)
    # Empty fields are deliberate: this is an independent-review assignment sheet,
    # not a record of completed review. Row digests bind feedback to candidate content.
    queue = io.StringIO(newline="")
    columns = ["id","source_version","split","language","category","message_sha256","conversation","answer","reviewer_id","correctness","naturalness","format","ambiguity","verdict","notes"]
    writer = csv.DictWriter(queue,fieldnames=columns,lineterminator="\n")
    writer.writeheader()
    for r in all_rows:
        writer.writerow({"id":r["id"],"source_version":"v2" if r in rows else "v1","split":r["split"],"language":r["language"],"category":r["category"],
                         "message_sha256":sha(encode(r["messages"])),
                         "conversation":"\n\n".join(f"{m['role']}: {m['content']}" for m in r["messages"][:-1]),
                         "answer":r["messages"][-1]["content"]})
    files["review_queue.csv"] = queue.getvalue().encode()
    manifest = {"status":"PREPARED_CANDIDATE_NOT_TRAINED","source_sha256":sha((ROOT/"scenarios.json").read_bytes()),
        "new_rows":len(rows),"new_scenarios":len(rows)//2,"new_distinct_user_turns":len(prompts),
        "previous_rows_verified":len(previous),"exact_prompt_overlap_with_v1":0,"objective_reference_checks":checks,
        "structure_checks":len(rows),"splits":splits,"combined_review_queue_rows":len(all_rows),
        "review_queue_sha256":sha(files["review_queue.csv"]),"independent_review":"PENDING",
        "fresh_blind_evaluation":"PENDING","actual_tokenizer_preflight":"NOT_RUN"}
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2)+"\n").encode()
    return files, manifest


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true",help="verify generated files without writing")
    args=parser.parse_args()
    files, manifest=artifacts()
    for name, body in files.items():
        if args.check:
            assert (ROOT/name).read_bytes()==body, f"regeneration differs: {name}"
        else:
            (ROOT/name).write_bytes(body)
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
