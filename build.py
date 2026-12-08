"""Package saved timing cases without scientific rescoring."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=ROOT/'website';data=out/'data';data.mkdir(parents=True,exist_ok=True);study=json.loads((ROOT/'results/study.json').read_text());seal=json.loads((ROOT/'inputs/seal.json').read_text());index=[]
 for meta in study['cases']:
  src=ROOT/'results'/meta['file'];assert sha(src)==meta['sha256'];r=json.loads(src.read_text());c=r['context'];name=Path(meta['file']).name;row={'result':r,'provenance':{'protocol_sha256':seal['files']['PROTOCOL.md'],'cohort_sha256':seal['files']['inputs/cohort.json'],'raw_case_sha256':meta['sha256'],'study_manifest_sha256':sha(ROOT/'results/study.json'),'paper_sha256':seal['paper_sha256'],'paper_url':'https://arxiv.org/abs/2507.10798v2','source_scope':'Independent mathematical implementation; upstream code not identified'}};p=data/name;p.write_text(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');index.append({**{k:c[k] for k in ['id','shape','mean_minute','sd_minutes','target']},'outcome':'unattainable' if not r['oracle_attainable'] else 'attainable-miss' if not r['policies']['sigma-z']['target_met'] else 'sigma-meets','guard_certified':r['policies']['moment-guard']['certificate']['issued'],'guard_met':r['policies']['moment-guard']['target_met'],'ceiling':r['coverage_ceiling'],'file':name,'sha256':sha(p),'bytes':p.stat().st_size})
 (data/'index.json').write_text(json.dumps({'schema':'window-margin-web-v1','cases':index},sort_keys=True,separators=(',',':'))+'\n')
 for p in (ROOT/'src').iterdir():shutil.copyfile(p,out/p.name)
 shutil.copyfile(ROOT/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Context not found — Window Margin</title><main><h1>This route has no saved timing case.</h1><p><a href="/window-margin/">Return to Window Margin</a> to inspect one of 375 authored distributions.</p></main></html>');print('Built',len(index),'saved timing cases; no scientific rescoring.')
if __name__=='__main__':main()
