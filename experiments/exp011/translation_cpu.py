#!/usr/bin/env python3
"""Translation-only recovery run; official OPUS-MT and EnViT5, frozen ordinary text."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import traceback

JOB=os.environ.get("LASTSIGNAL_JOB_NAME","lastsignal-cpu-translation-20261121-b")
BUCKET="lastsignal-ml-791316000494-us-east-1"
OUT=Path("/opt/ml/model")
ROOT=Path("/opt/ml/input/data/code")
OPUS={"en-vi":"989c9fb9ec63987901022baf0182dcec3e149be6","vi-en":"c8d2853e77f5fae31124d993e0b35176b1c8914e"}


def opus_models(work,ct2,report):
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    import gc
    models={}
    for direction,rev in OPUS.items():
        repo="Helsinki-NLP/opus-mt-"+direction
        snapshot=Path(snapshot_download(repo_id=repo,revision=rev,cache_dir=str(work/"hf"),allow_patterns=["config.json","generation_config.json","pytorch_model.bin","*.spm","vocab.json","*token*json"] ))
        if snapshot.name!=rev:raise ValueError("Wrong official OPUS revision")
        from dual_cpu import sha
        src=snapshot/"pytorch_model.bin"
        dest=work/direction
        ct2.converters.TransformersConverter(str(snapshot),trust_remote_code=False).convert(str(dest),quantization="int8")
        tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
        model=ct2.Translator(str(dest),device="cpu",compute_type="int8",intra_threads=4)
        models[direction]=(model,tok)
        report.setdefault("opus_int8",{})[direction]={"repo":repo,"revision":rev,"source_sha256":sha(src),"source_bytes":src.stat().st_size,"model_sha256":sha(dest/"model.bin"),"model_files_bytes":sum(p.stat().st_size for p in dest.rglob("*") if p.is_file()),"tokenizer_bytes":sum(p.stat().st_size for p in snapshot.iterdir() if p.is_file() and p.name!="pytorch_model.bin"),"license":"Apache-2.0"}
        gc.collect()
    def translate(text,src,tgt):
        model,tok=models[src+"-"+tgt]
        tokens=tok.convert_ids_to_tokens(tok.encode(text))
        result=model.translate_batch([tokens],beam_size=4,max_decoding_length=256)[0].hypotheses[0]
        return tok.decode(tok.convert_tokens_to_ids(result),skip_special_tokens=True).strip()
    return translate


def main():
    import boto3
    from dual_cpu import TR_SHA,load_frozen,translation_rows,envit5_model
    OUT.mkdir(parents=True,exist_ok=True)
    s3=boto3.client("s3",region_name="us-east-1")
    start=time.monotonic()
    report={"job":JOB,"status":"STARTED","repo_revision":os.environ.get("LASTSIGNAL_REPO_REVISION"),"ordinary_only":True,"translation_sha":TR_SHA,"training_performed":False,"hazard_generation":"NOT_RUN"}
    evidence={}
    try:
        rows=load_frozen(ROOT/"translation_pairs.jsonl",TR_SHA,"translation")
        report["stage"]="dependencies"
        subprocess.run([sys.executable,"-m","pip","install","--quiet","--no-cache-dir","ctranslate2==4.8.3","transformers==4.57.3","sentencepiece==0.2.1","sacremoses==0.1.1"],check=True,timeout=380)
        import ctranslate2 as ct2
        import transformers
        report["versions"]={"ctranslate2":ct2.__version__,"transformers":transformers.__version__}
        with tempfile.TemporaryDirectory(prefix="translation-only-") as directory:
            work=Path(directory)
            for name,builder in (("envit5",lambda:envit5_model(work,ct2,report)),("opus",lambda:opus_models(work,ct2,report))):
                report["stage"]=name
                print("BEGIN",name,flush=True)
                try:
                    fn=builder();evidence[name]=translation_rows(fn,rows);del fn
                    print("FINISHED",name,len(evidence[name]),flush=True)
                except Exception as exc:
                    report.setdefault("translator_errors",{})[name]={"type":type(exc).__name__,"detail":str(exc)[:400]}
                    print("TRANSLATOR_ERROR",name,type(exc).__name__,flush=True)
            report["counts"]={name:{"rows":len(rs),"valid":sum(bool(r["text"]) and r["error"] is None for r in rs),"mean_seconds":round(statistics.mean(r["seconds"] for r in rs),3)} for name,rs in evidence.items()}
            report["status"]="DONE" if len(evidence)==2 and all(r["valid"]==32 for r in report["counts"].values()) else "PARTIAL"
            report["stage"]="finished"
    except Exception as exc:
        report["status"]="FAILED";report["error_type"]=type(exc).__name__
        (OUT/"failure-private.txt").write_text(traceback.format_exc(),encoding="utf-8")
    finally:
        report["runtime_seconds"]=round(time.monotonic()-start,3)
        (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"translation-private.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
        for p in OUT.iterdir():
            if p.is_file():s3.upload_file(str(p),BUCKET,f"results/{JOB}/evidence/{p.name}",ExtraArgs={"ServerSideEncryption":"AES256"})
        print("RESULT_SUMMARY",json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report["status"]=="DONE" else 1


if __name__=="__main__":
    sys.exit(main())
