"""Build original ordinary educational examples; nothing is trained or deployed."""
from collections import Counter
import csv
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGS = ("vi", "en")
CATEGORIES = ("arithmetic", "table", "calendar", "reading", "format", "language", "missing", "comparison", "classification", "dialogue")
SYSTEM = {"vi":"Bạn là trợ lý học tập đời thường. Dựa trên dữ kiện đã cho, trả lời đúng ngôn ngữ và định dạng yêu cầu. Nêu rõ khi thiếu thông tin.",
          "en":"You are an everyday learning assistant. Use the supplied facts, follow the requested language and format, and acknowledge missing information."}


def digest(data): return hashlib.sha256(data).hexdigest()


def encode(rows):
    return ("\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in rows)+"\n").encode()


def canonical(value):
    value=unicodedata.normalize("NFC",value).casefold()
    value=re.sub(r"\s*(chỉ ghi đáp án\.|give only the answer\.)$","",value)
    return " ".join(value.split())


def minutes(t):
    h,m=map(int,t.split(":")); assert 0<=h<24 and 0<=m<60
    return h*60+m


def clock(n):
    assert 0<=n<1440
    return f"{n//60:02}:{n%60:02}"


def expected(check):
    """Evaluate a separately supplied structured reference; no model calls."""
    kind,*v=check
    match kind:
        case "sum": return str(sum(v))
        case "multiply_less": return str(v[0]*v[1]-v[2])
        case "multiply_add": return str(v[0]*v[1]+v[2])
        case "multiply": return str(v[0]*v[1])
        case "subtract": return str(v[0]-v[1])
        case "divide": assert v[0]%v[1]==0; return str(v[0]//v[1])
        case "ceil_divide": return str(-(-v[0]//v[1]))
        case "average": assert sum(v)%len(v)==0; return str(sum(v)//len(v))
        case "argmax" | "argmin" | "rank2":
            ordered=sorted(v,key=lambda x:x[1],reverse=kind!="argmin")
            rank=1 if kind=="rank2" else 0
            assert len({x[1] for x in ordered})==len(ordered)
            return ordered[rank][0]
        case "lookup":
            candidates=[k for k,n in v[1:] if n==v[0]]; assert len(candidates)==1
            return candidates[0]
        case "median": return str(sorted(v)[len(v)//2])
        case "count_equal": return str(v[1:].count(v[0]))
        case "count_ge": return str(sum(n>=v[0] for n in v[1:]))
        case "count_lt": return str(sum(n<v[0] for n in v[1:]))
        case "count_max": return str(v.count(max(v)))
        case "minimum": return str(min(v))
        case "maximum": return str(max(v))
        case "time_add": return clock(minutes(v[0])+v[1])
        case "time_diff": return str(minutes(v[1])-minutes(v[0]))
        case "time_spans": return str(sum(minutes(b)-minutes(a) for a,b in zip(v[::2],v[1::2],strict=True)))
        case "earliest": return clock(min(map(minutes,v)))
        case "literal": return v[0]
        case "sort_join": return v[0].join(sorted(v[1:]))
        case "unique_join": return v[0].join(dict.fromkeys(v[1:]))
        case "join": return v[0].join(v[1:])
        case "json": return json.dumps(v[0],ensure_ascii=False,separators=(",",":"))
        case "filter_gt_join": return ", ".join(str(n) for n in v[1:] if n>v[0])
        case "even_join": return ", ".join(str(n) for n in v if not n%2)
        case "lower": return v[0].lower()
        case _: raise ValueError(f"unknown reference type: {kind}")


def load_previous():
    out=[]
    for version in (1,2):
        parent=ROOT.parent/f"ordinary-sft-prep-v{version}"
        manifest=json.loads((parent/"manifest.json").read_text())
        for split in ("train","validation"):
            payload=(parent/f"{split}.jsonl").read_bytes()
            assert digest(payload)==manifest["splits"][split]["sha256"]
            out.extend(json.loads(line) for line in payload.splitlines())
    assert len(out)==400
    return out


def build_rows():
    cases=[json.loads(x) for x in (ROOT/"scenarios.jsonl").read_text().splitlines()]
    assert len(cases)==len({x[0] for x in cases})==100
    count=Counter(); rows=[]; checks=0
    for case in cases:
        identifier,category,vi,en,*extras=case
        assert category in CATEGORIES and len(extras)<=1
        count[category]+=1
        split="validation" if count[category]>8 else "train"
        for lang,content in zip(LANGS,(vi,en),strict=True):
            turns=content if category=="dialogue" else [content]
            assert len(turns)==(2 if category=="dialogue" else 1)
            messages=[{"role":"system","content":SYSTEM[lang]}]
            for turn in turns:
                assert len(turn)==2 and all(isinstance(x,str) and x.strip() for x in turn)
                messages.extend({"role":role,"content":value} for role,value in zip(("user","assistant"),turn,strict=True))
            if extras:
                reference=expected(extras[0])
                assert messages[-1]["content"]==reference, f"reference mismatch {identifier} {lang}"
                checks+=1
            row={"id":f"ordinary.v3.{identifier}.{lang}","family":f"ordinary.v3.{identifier}","scenario":f"ordinary.v3.{identifier}",
                "category":category,"split":split,"language":lang,
                "final_answer_language":("en" if lang=="vi" else "vi") if identifier in {"l05","l09","d06"} else lang,
                "answerable":category!="missing" and identifier!="d09",
                "source":"original individually drafted synthetic everyday learning example",
                "status":"candidate_pending_independent_review","reference_check":"objective" if extras else "pending_semantic_review",
                "messages":messages}
            rows.append(row)
    assert count=={c:10 for c in CATEGORIES}
    return rows,checks


def prompt_entries(rows):
    return [(r["id"],r["language"],canonical(m["content"])) for r in rows for m in r["messages"] if m["role"]=="user"]


def lexical_flags(old,new):
    """Heuristic only: same-language word-trigram overlap; not semantic deduplication."""
    def grams(text):
        words=re.findall(r"\w+",text,flags=re.UNICODE)
        return set(zip(words,words[1:],words[2:]))
    past=[(i,l,grams(t)) for i,l,t in old]
    freshly=[(i,l,grams(t)) for i,l,t in new]
    matches=[]
    for j,(i,l,g) in enumerate(freshly):
        if not g: continue
        for other,lang,h in past+freshly[:j]:
            if l!=lang or not h or i==other: continue
            score=len(g&h)/len(g|h)
            if score>=0.75: matches.append({"id":i,"other_id":other,"jaccard":round(score,4)})
    return matches


def artifacts():
    old=load_previous(); rows,checks=build_rows()
    assert len({r["id"] for r in old+rows})==600
    previous=prompt_entries(old); current=prompt_entries(rows)
    distinct={t for _,_,t in current}
    assert len(current)==len(distinct)==220
    assert not distinct & {t for _,_,t in previous}, "exact duplicate with v1/v2"
    family_sets={s:{r["family"] for r in rows if r["split"]==s} for s in ("train","validation")}
    assert not family_sets["train"]&family_sets["validation"]
    files={}; splits={}
    for split in ("train","validation"):
        subset=[r for r in rows if r["split"]==split]; payload=encode(subset)
        files[f"{split}.jsonl"]=payload
        splits[split]={"rows":len(subset),"sha256":digest(payload),"languages":dict(Counter(r["language"] for r in subset)),
                       "categories":dict(Counter(r["category"] for r in subset)),"answerable":sum(r["answerable"] for r in subset)}
    q=io.StringIO(newline="")
    fields=["id","source_version","split","language","category","message_sha256","conversation","answer","reviewer_id","correctness","naturalness","format","ambiguity","verdict","notes"]
    writer=csv.DictWriter(q,fieldnames=fields,lineterminator="\n"); writer.writeheader()
    for r in rows:
        writer.writerow({"id":r["id"],"source_version":"v3","split":r["split"],"language":r["language"],"category":r["category"],
            "message_sha256":digest(encode(r["messages"])),"conversation":"\n\n".join(f"{m['role']}: {m['content']}" for m in r["messages"][:-1]),
            "answer":r["messages"][-1]["content"]})
    files["review_queue.csv"]=q.getvalue().encode()
    flags=lexical_flags(previous,current)
    files["lexical_flags.json"]=(json.dumps({"method":"same-language word trigram Jaccard >= 0.75; heuristic only","count":len(flags),"pairs":flags},indent=2,ensure_ascii=False)+"\n").encode()
    manifest={"status":"PREPARED_CANDIDATE_NOT_TRAINED","source_sha256":digest((ROOT/"scenarios.jsonl").read_bytes()),"new_rows":len(rows),
        "new_scenarios":100,"new_distinct_user_turns":len(distinct),"previous_rows_verified":len(old),"inventory_total":len(old)+len(rows),
        "exact_prompt_overlap_with_v1_v2":0,"structure_checks":len(rows),"objective_reference_checks":checks,
        "lexical_flags":len(flags),"splits":splits,"review_queue_rows":len(rows),"review_queue_sha256":digest(files["review_queue.csv"]),
        "independent_review":"PENDING","fresh_blind_evaluation":"PENDING","actual_tokenizer_preflight":"NOT_RUN"}
    files["manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    return files,manifest


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument("--check",action="store_true")
    args=parser.parse_args(); files,manifest=artifacts()
    for path,data in files.items():
        if args.check: assert (ROOT/path).read_bytes()==data, f"mismatch {path}"
        else: (ROOT/path).write_bytes(data)
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
