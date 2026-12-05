#!/usr/bin/env python3
"""Translate a deduplicated corpus using a locally executed MIT-licensed model.
No visitor data or paid translation API is involved. Numerical references are
checked, and failures stop deployment rather than silently using Spanish."""
import argparse, json, re, os, time
from collections import Counter
from pathlib import Path
import ctranslate2, sentencepiece as spm
from huggingface_hub import snapshot_download
NUM = re.compile(r"\d+(?:[.,]\d+)*")
# Preserve exact technical measurement units and references in fallback.
UNIT = re.compile(r"(?<![A-Za-z])(?:mm²|cm²|m²|km/h|m/s|kWh|kW|mA|Hz|V/m|Ω|°C)(?![A-Za-z])")
PROTECTED = re.compile("("+NUM.pattern+"|"+UNIT.pattern+")")
MODEL="mydubber-org/m2m100-418M-ct2-int8"
def nums(t):
    return Counter(re.sub(r"[.,]","",m.group(0)) for m in NUM.finditer(t))
# The model may render number words as digits; this is not a changed value.
WORDS = {"cero":0,"uno":1,"una":1,"un":1,"dos":2,"tres":3,"cuatro":4,
         "cinco":5,"seis":6,"siete":7,"ocho":8,"nueve":9,"diez":10,"once":11,
         "doce":12,"trece":13,"catorce":14,"quince":15,"veinte":20,"treinta":30,
         "cuarenta":40,"cincuenta":50,"sesenta":60,"setenta":70,"ochenta":80,
         "noventa":90,"cien":100,"ciento":100,"mil":1000,
         "primer":1,"primera":1,"primero":1,"segundo":2,"segunda":2,
         "tercer":3,"tercero":3,"tercera":3}
def faithful(src,t):
    if not t:return False
    explicit=nums(src); actual=nums(t)
    optional=Counter(str(WORDS[w]) for w in re.findall(r"\w+",src.lower()) if w in WORDS)
    return not (explicit-actual) and not (actual-explicit-optional) and Counter(UNIT.findall(src)) == Counter(UNIT.findall(t))
def main():
    p=argparse.ArgumentParser();p.add_argument("--segments",type=Path,required=True);p.add_argument("--lang",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    source=json.loads(a.segments.read_text())
    for attempt in range(4):
        try:
            path=snapshot_download(MODEL,allow_patterns=["model.bin","config.json","shared_vocabulary.json","source_vocabulary.json","target_vocabulary.json","sentencepiece.bpe.model","LICENSE","vocabulary.json","*.txt"],max_workers=2)
            break
        except Exception:
            if attempt==3:raise
            time.sleep(5*(attempt+1))
    sp=spm.SentencePieceProcessor(model_file=str(Path(path)/"sentencepiece.bpe.model"))
    tr=ctranslate2.Translator(path,device="cpu",compute_type="int8",intra_threads=min(4,os.cpu_count() or 2),inter_threads=1)
    lang="__"+a.lang+"__"
    def translate(texts,beam=2):
        toks=[["__es__",*sp.encode(t,out_type=str),"</s>"] for t in texts]
        r=tr.translate_batch(toks,target_prefix=[[lang]]*len(toks),beam_size=beam,max_batch_size=1000,batch_type="tokens",max_input_length=512,max_decoding_length=384)
        return [sp.decode([t for t in x.hypotheses[0] if t not in (lang,"</s>","<s>")]).strip() for x in r]
    cache={}
    if a.out.exists():cache=json.loads(a.out.read_text())
    errors={}
    pending=[x for x in source if x not in cache]
    print(a.lang,len(pending),"segments",flush=True)
    for i in range(0,len(pending),32):
        batch=pending[i:i+32]
        result=translate(batch)
        for src,t in zip(batch,result):
            if not faithful(src,t):
                # Translate separately around exact numerical references. This
                # preserves regulation identifiers, values, ranges and quantities.
                pieces=PROTECTED.split(src)
                nonnum=[x for j,x in enumerate(pieces) if j%2==0 and re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]",x)]
                outs=iter(translate(nonnum,beam=3)) if nonnum else iter(())
                parts=[]
                for j,x in enumerate(pieces):
                    if j%2 or not re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]",x):parts.append(x);continue
                    y=next(outs);parts.append((" " if j>0 or x.startswith(" ") else "")+y.strip()+(" " if j<len(pieces)-1 or x.endswith(" ") else ""))
                t="".join(parts).strip()
            if not faithful(src,t):
                errors[src]=t
                print("REVIEW REQUIRED:",repr(src),"->",repr(t),flush=True)
            cache[src]=t
        a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(cache,ensure_ascii=False,indent=1))
        print(a.lang,min(i+32,len(pending)),"/",len(pending),flush=True)
    assert set(source)<=set(cache)
    if errors:
        review=a.out.with_suffix(".review.json");review.write_text(json.dumps(errors,ensure_ascii=False,indent=1))
        raise RuntimeError(f"{len(errors)} entries require review; draft corpus saved without publishing")
if __name__=="__main__":main()
