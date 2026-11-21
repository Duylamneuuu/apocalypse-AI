#!/usr/bin/env python3
"""Ordinary-only bilingual model prompt and offline translation screening.

No new training or hazardous scenarios. Translation is evaluated separately;
never interpret these results as emergency or real-device validation.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import re
import shutil
import stat
import statistics
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
import zipfile

ORD_SHA="11c5b43bb9c16265b39eabf68ca2b0f3b9ee625d2629bb84e9f86ace648b2925"
TR_SHA="ce287c99f5a856f155509ca6f1e2250a4c83ab93744d33d5393ab6435e84b505"
ROOT=Path("/opt/ml/input/data/code")
OUT=Path("/opt/ml/model")
BUCKET="lastsignal-ml-791316000494-us-east-1"
JOB=os.environ.get("LASTSIGNAL_JOB_NAME","lastsignal-cpu-dual-language-20261121-a")
VIETAI_REPO="VietAI/envit5-translation"
VIETAI_REV="840bc88104d5a4277af740eaedb024df8c3093e7"
PROMPTS={
    "vi": ("Trả lời câu hỏi trắc nghiệm bằng đúng một chữ cái A, B hoặc C.",
           "Đọc kỹ dữ kiện, kiểm tra phép tính, phủ định và các điều kiện. Không suy đoán dữ kiện thiếu. Trả lời đúng một chữ cái A, B hoặc C."),
    "en": ("Answer the multiple-choice question using exactly one letter A, B or C.",
           "Read the facts carefully; check arithmetic, negation and conditions. Do not invent missing facts. Respond with exactly one letter A, B or C.")}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def load_frozen(path: Path, expected: str, kind: str):
    if kind not in ("ordinary","translation") or sha(path)!=expected:
        raise ValueError("Frozen scope or hash mismatch")
    rows=[json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    prefix,n,fields,groups=("B",18,{"id","category","vi","en","answer"},{"math","constraints","uncertainty","format"}) if kind=="ordinary" else ("T",16,{"id","category","vi","en"},{"quantity","negation","condition","context"})
    if [r.get("id") for r in rows]!=[f"{prefix}-{i:03d}" for i in range(1,n+1)]:
        raise ValueError("Bad fixed IDs")
    if any(set(r)!=fields or r["category"] not in groups or not all(isinstance(r[k],str) and 0<len(r[k])<=650 for k in ("vi","en")) for r in rows):
        raise ValueError("Bad schema")
    if kind=="ordinary" and any(r["answer"] not in ("A","B","C") for r in rows):
        raise ValueError("Bad answer key")
    return rows


def parse_option(text):
    match=re.fullmatch(r"\s*([ABC])\s*[.)]?\s*",text or "")
    return match.group(1) if match else None


def measure_model(server,model,work,rows,lang,lane,launch,post,report):
    process=None
    outputs={"control":[],"careful":[]}
    try:
        with (work/f"{lane}.log").open("wb") as log:
            process=subprocess.Popen([str(server),"--model",str(model),"--alias",launch.MODEL_ALIAS,"--ctx-size","2048","--host","127.0.0.1","--port","8080"],cwd=work,stdout=log,stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health",process,180)
            for row in rows:
                for variant,system in zip(("control","careful"),PROMPTS[lang]):
                    started=time.monotonic()
                    item={"id":row["id"],"expected":row["answer"],"error":None}
                    try:
                        v=post("http://127.0.0.1:8080/v1/chat/completions",{"model":launch.MODEL_ALIAS,"messages":[{"role":"system","content":system},{"role":"user","content":row[lang]}],"temperature":0,"max_tokens":32,"stream":False,"chat_template_kwargs":{"enable_thinking":False}})
                        item["text"]=v["choices"][0]["message"]["content"]
                        item["option"]=parse_option(item["text"])
                    except Exception as exc:
                        item.update(error=type(exc).__name__,text=None,option=None)
                    item["correct"]=item["option"]==row["answer"]
                    item["seconds"]=round(time.monotonic()-started,3)
                    outputs[variant].append(item)
                    print("CASE",lane,variant,row["id"],item["correct"],flush=True)
    finally:
        launch.stop_process(process)
        report.setdefault("servers_stopped",{})[lane]=process is None or process.poll() is not None
    return outputs


def model_counts(rows):
    return {"cases":len(rows),"correct":sum(x["correct"] for x in rows),"invalid_format":sum(x["option"] is None and x["error"] is None for x in rows),"errors":sum(x["error"] is not None for x in rows),"mean_seconds":round(statistics.mean(x["seconds"] for x in rows),3)}


def download(url,path,cap):
    with urllib.request.urlopen(url,timeout=120) as r,path.open("xb") as out:
        size=0
        while data:=r.read(1024*1024):
            size+=len(data)
            if size>cap: raise ValueError("Download size cap")
            out.write(data)
    return {"bytes":size,"sha256":sha(path)}


def unpack_argos(archive,dest):
    # Only known model data, no package scripts, no network sentence splitter.
    with zipfile.ZipFile(archive) as z:
        files=[]; total=0
        for entry in z.infolist():
            p=PurePosixPath(entry.filename)
            if p.is_absolute() or ".." in p.parts or stat.S_ISLNK(entry.external_attr>>16):
                raise ValueError("Unsafe archive member")
            if entry.is_dir() or len(p.parts)<2: continue
            rel=PurePosixPath(*p.parts[1:])
            if rel.as_posix() not in ("metadata.json","sentencepiece.model") and not (rel.parts[0]=="model" and len(rel.parts)==2 and rel.suffix in (".bin",".json",".txt")):
                continue
            total+=entry.file_size
            if total>250_000_000: raise ValueError("Extracted size cap")
            target=dest.joinpath(*rel.parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(entry) as src,target.open("xb") as out: shutil.copyfileobj(src,out)
            files.append(target)
    for mandatory in ("metadata.json","sentencepiece.model","model/model.bin"):
        if not (dest/mandatory).is_file(): raise ValueError("Missing Argos model data")
    return sum(p.stat().st_size for p in files)


def argos_models(work,ct2,sp,report):
    models={}
    for src,tgt in (("en","vi"),("vi","en")):
        name=f"{src}_{tgt}"
        pack=work/f"{name}.argosmodel"
        meta=download(f"https://argos-net.com/v1/translate-{name}-1_9.argosmodel",pack,150_000_000)
        dest=work/name
        meta["unpacked_selected_bytes"]=unpack_argos(pack,dest)
        info=json.loads((dest/"metadata.json").read_text())
        if info.get("from_code")!=src or info.get("to_code")!=tgt or str(info.get("package_version"))!="1.9": raise ValueError("Wrong Argos version/direction")
        report.setdefault("argos_artifacts",{})[name]=meta
        models[name]=(ct2.Translator(str(dest/"model"),device="cpu",compute_type="int8",intra_threads=4),sp.SentencePieceProcessor(model_file=str(dest/"sentencepiece.model")))
    def translate(text,src,tgt):
        m,tok=models[f"{src}_{tgt}"]
        tokens=tok.encode(text,out_type=str)
        return tok.decode(m.translate_batch([tokens],beam_size=4,max_decoding_length=256)[0].hypotheses[0])
    return translate


def envit5_model(work,ct2,report):
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    snapshot=Path(snapshot_download(repo_id=VIETAI_REPO,revision=VIETAI_REV,cache_dir=str(work/"hf"),allow_patterns=["config.json","pytorch_model.bin","*token*json","spiece.model"] ))
    if snapshot.name!=VIETAI_REV: raise ValueError("Wrong EnViT5 snapshot")
    source=snapshot/"pytorch_model.bin"
    report["envit5_source"]={"revision":VIETAI_REV,"sha256":sha(source),"bytes":source.stat().st_size,"license":"OpenRAIL"}
    dest=work/"envit5-ct2"
    # Official checkpoint; modern Transformers uses weights-only loading.
    ct2.converters.TransformersConverter(str(snapshot),trust_remote_code=False).convert(str(dest),quantization="int8")
    tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    m=ct2.Translator(str(dest),device="cpu",compute_type="int8",intra_threads=4)
    tokenizer_bytes=sum((snapshot/n).stat().st_size for n in ("spiece.model","tokenizer.json","tokenizer_config.json","special_tokens_map.json") if (snapshot/n).is_file())
    report["envit5_int8"]={"model_files_bytes":sum(p.stat().st_size for p in dest.rglob("*") if p.is_file()),"tokenizer_bytes":tokenizer_bytes,"model_sha256":sha(dest/"model.bin")}
    def translate(text,src,tgt):
        inp=tok.convert_ids_to_tokens(tok.encode(src+": "+text))
        out=m.translate_batch([inp],beam_size=1,max_decoding_length=256)[0].hypotheses[0]
        decoded=tok.decode(tok.convert_tokens_to_ids(out),skip_special_tokens=True)
        return re.sub(r"^\s*(en|vi)\s*:\s*","",decoded).strip()
    return translate


def translation_rows(fn,rows):
    out=[]
    for src,tgt in (("vi","en"),("en","vi")):
        for row in rows:
            started=time.monotonic()
            try: text=fn(row[src],src,tgt); error=None
            except Exception as exc: text=None; error=type(exc).__name__
            out.append({"id":row["id"],"direction":src+"-"+tgt,"text":text,"error":error,"seconds":round(time.monotonic()-started,3)})
    return out


def main():
    import boto3
    import cpu_web_smoke as setup
    import lite_cpu as lite
    import launch
    import verify_exp004_archive as verifier
    import controlled_eval as eval_helper
    OUT.mkdir(parents=True,exist_ok=True)
    s3=boto3.client("s3",region_name="us-east-1")
    started=time.monotonic()
    report={"job":JOB,"status":"STARTED","repo_revision":os.environ.get("LASTSIGNAL_REPO_REVISION"),"research_only":True,"hazard_generation":"NOT_RUN","training_performed":False,"ordinary_sha":ORD_SHA,"translation_sha":TR_SHA,"settings":{"temperature":0,"max_tokens":32,"context":2048,"prompt_variants":PROMPTS,"llama_revision":setup.REV}}
    evidence={"models":{},"translations":{}}
    try:
        ordinary=load_frozen(ROOT/"ordinary_new.jsonl",ORD_SHA,"ordinary")
        trans=load_frozen(ROOT/"translation_pairs.jsonl",TR_SHA,"translation")
        with tempfile.TemporaryDirectory(prefix="dual-language-") as directory:
            work=Path(directory)
            report["stage"]="verify_models"
            verified=work/"verified"; verified.mkdir()
            report["v2_verification"]=verifier.verify_archive(setup.ARCHIVE,verified,verifier.DEFAULT_SHA256,verifier.DEFAULT_BYTES)
            candidate=lite.download_candidate(work)
            report["lfm_verification"]=lite.verify_candidate(candidate)
            report["stage"]="llama_build"
            server=setup.build_llama(work)
            for name,model,language in (("qwen_vi",verified/setup.MODEL_NAME,"vi"),("lfm_en",candidate,"en")):
                report["stage"]=name
                evidence["models"][name]=measure_model(server,model,work,ordinary,language,name,launch,eval_helper.post,report)
            report["model_counts"]={key:{v:model_counts(r) for v,r in value.items()} for key,value in evidence["models"].items()}
            report["stage"]="translation_dependencies"
            setup.cmd([sys.executable,"-m","pip","install","--quiet","--no-cache-dir","ctranslate2==4.8.0","sentencepiece==0.2.1","transformers==4.55.4"],380)
            import ctranslate2 as ct2
            import sentencepiece as sp
            for name,builder in (("argos",lambda:argos_models(work,ct2,sp,report)),("envit5",lambda:envit5_model(work,ct2,report))):
                report["stage"]=name
                try:
                    fn=builder()
                    evidence["translations"][name]=translation_rows(fn,trans)
                    del fn
                except Exception as exc:
                    report.setdefault("translator_errors",{})[name]={"type":type(exc).__name__,"detail":str(exc)[:400]}
                    print("TRANSLATOR_ERROR",name,type(exc).__name__,flush=True)
            report["translation_counts"]={name:{"rows":len(rows),"valid":sum(r["error"] is None for r in rows),"mean_seconds":round(statistics.mean(r["seconds"] for r in rows),3)} for name,rows in evidence["translations"].items()}
            report["status"]="DONE" if len(evidence["translations"])==2 and all(r["valid"]==32 for r in report["translation_counts"].values()) and all(v["errors"]==0 for m in report["model_counts"].values() for v in m.values()) else "PARTIAL"
            report["stage"]="finished"
    except Exception as exc:
        report["status"]="FAILED";report["error_type"]=type(exc).__name__
        (OUT/"failure-private.txt").write_text(traceback.format_exc(),encoding="utf-8")
    finally:
        report["runtime_seconds"]=round(time.monotonic()-started,3)
        (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"ordinary-private.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():s3.upload_file(str(item),BUCKET,f"results/{JOB}/evidence/{item.name}",ExtraArgs={"ServerSideEncryption":"AES256"})
        print("RESULT_SUMMARY",json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report["status"]=="DONE" else 1


if __name__=="__main__":
    sys.exit(main())
