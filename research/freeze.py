"""Freeze finite timing distributions without evaluating any schedule."""
from pathlib import Path
from fractions import Fraction as F
from statistics import NormalDist
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def dump(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
def main():
 target=ROOT/'inputs/cohort.json';seal=ROOT/'inputs/seal.json'
 if target.exists() or seal.exists():raise RuntimeError('Refusing to replace a prospective seal')
 shapes=[('symmetric',[('-1','1/2'),('1','1/2')]),('early-tail',[('-3','1/10'),('1/3','9/10')]),('late-tail',[('-1/3','9/10'),('3','1/10')]),('center-heavy',[('-2','1/8'),('0','3/4'),('2','1/8')]),('rare-tails',[('-3','1/18'),('0','8/9'),('3','1/18')]),('early-three',[('-2','1/6'),('0','1/2'),('1','1/3')]),('late-three',[('-1','1/3'),('0','1/2'),('2','1/6')]),('four-point',[('-2','1/10'),('-1/2','2/5'),('1/2','2/5'),('2','1/10')]),('degenerate',[('0','1')])]
 targets=['7/10','4/5','9/10'];zs={p:str(F(str(NormalDist().inv_cdf(float(F(p)))))) for p in targets};rows=[]
 for name,atoms in shapes:
  assert sum(F(w) for x,w in atoms)==1 and sum(F(x)*F(w) for x,w in atoms)==0
  assert sum(F(x)**2*F(w) for x,w in atoms)==(0 if name=='degenerate' else 1)
  for scale in ([0] if name=='degenerate' else [12,24,48]):
   for offset in [0,15,30,60,120]:
    mu=240+offset;support=[]
    for x,w in atoms:
     t=mu+scale*F(x);assert t.denominator==1 and 0<=t<=1440;support.append({'minute':int(t),'weight':str(F(w))})
    for p in targets:rows.append({'id':len(rows)+1,'shape':name,'scale_minutes':scale,'mean_minute':mu,'sd_minutes':scale,'earliest_minute':240,'target':p,'gaussian_z_rational':zs[p],'support':support})
 assert len(rows)==375
 dump(target,{'schema':'window-margin-cohort-v1','gaussian_critical_coefficients':zs,'contexts':rows});hashes={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['PROTOCOL.md','inputs/cohort.json']};dump(seal,{'files':hashes,'paper_version':'arXiv2507.10798v2','paper_sha256':'5c07c373b6563ef18b869e6c8d6fbf2fb3b4f826f6cf2e6a9a09d5cddf6997c1','contexts':375,'scheduling_endpoints_scored':False,'upstream_code':'Not identified; independent bounded implementation planned'});print('Frozen 375 authored timing contexts; no schedules evaluated.')
if __name__=='__main__':main()
