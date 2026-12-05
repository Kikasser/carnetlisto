#!/usr/bin/env python3
"""Translate a deduplicated corpus using a locally executed MIT-licensed model.
No visitor data or paid translation API is involved. Numerical references are
checked, and failures stop deployment rather than silently using Spanish."""
import argparse, json, re, os
from collections import Counter
from pathlib import Path
import ctranslate2, sentencepiece as spm
from huggingface_hub import snapshot_download
from localize import NUM
MODEL="mydubber-org/m2m100-418M-ct2-int8"
def nums(t):
    return Counter(re.sub(r"[.,]","",m.group(0)) for m in NUM.finditer(t))
def main():
    p=argparse.ArgumentParser();p.add_argument("--segments",type=Path,required=True);p.add_argument("--lang",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    source=json.loads(a.segments.read_text())
    path=snapshot_download(MODEL,allow_patterns=["model.bin","config.json","shared_vocabulary.json","source_vocabulary.json","target_vocabulary.json","sentencepiece.bpe.model","LICENSE","vocabulary.json","*.txt"])
    sp=spm.SentencePieceProcessor(model_file=str(Path(path)/"sentencepiece.bpe.model"))
    tr=ctranslate2.Translator(path,device="cpu",compute_type="int8",intra_threads=min(4,os.cpu_count() or 2),inter_threads=1)
    lang="__"+a.lang+"__"
    def translate(texts,beam=2):
        toks=[["__es__",*sp.encode(t,out_type=str),"</s>"] for t in texts]
        r=tr.translate_batch(toks,target_prefix=[[lang]]*len(toks),beam_size=beam,max_batch_size=1000,batch_type="tokens",max_input_length=512,max_decoding_length=384)
        return [sp.decode([t for t in x.hypotheses[0] if t not in (lang,"</s>","<s>")]).strip() for x in r]
    cache={}
    if a.out.exists():cache=json.loads(a.out.read_text())
    pending=[x for x in source if x not in cache]
    print(a.lang,len(pending),"segments",flush=True)
    for i in range(0,len(pending),32):
        batch=pending[i:i+32]
        result=translate(batch)
        for src,t in zip(batch,result):
            if not t or nums(src)!=nums(t):
                # Translate separately around exact numerical references. This
                # preserves regulation identifiers, values, ranges and quantities.
                pieces=re.split("("+NUM.pattern+")",src)
                nonnum=[x for j,x in enumerate(pieces) if j%2==0 and re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]",x)]
                outs=iter(translate(nonnum,beam=3)) if nonnum else iter(())
                parts=[]
                for j,x in enumerate(pieces):
                    if j%2 or not re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]",x):parts.append(x);continue
                    y=next(outs);parts.append((" " if x.startswith(" ") else "")+y.strip()+(" " if x.endswith(" ") else ""))
                t="".join(parts).strip()
            if not t or nums(src)!=nums(t):raise RuntimeError("Numerical fidelity check failed: "+repr(src)+" -> "+repr(t))
            cache[src]=t
        a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(cache,ensure_ascii=False,indent=1))
        print(a.lang,min(i+32,len(pending)),"/",len(pending),flush=True)
    assert set(source)<=set(cache)
if __name__=="__main__":main()
