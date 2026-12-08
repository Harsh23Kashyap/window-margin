"""Independently verify exact survival curves, raw bounds and certificates."""
from pathlib import Path
from fractions import Fraction as Q
import argparse,hashlib,json,time
ROOT=Path(__file__).resolve().parents[1]
METHODS=['fixed-60','sigma-z','moment-offset','moment-guard','oracle']
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results');ap.add_argument('--report',default='analysis/independent-validation.json');args=ap.parse_args();folder=Path(args.output);start=time.monotonic();seal=json.loads((ROOT/'inputs/seal.json').read_text())
 for name,hash_ in seal['files'].items():assert h(ROOT/name)==hash_
 frozen=json.loads((ROOT/'inputs/cohort.json').read_text());cases=frozen['contexts'];manifest=json.loads((folder/'study.json').read_text());assert manifest['seal']==seal and len(manifest['cases'])==len(cases)==375
 stats=[];total_times=0;policy_count=0;support_checks=0
 for source,meta in zip(cases,manifest['cases']):
  assert time.monotonic()-start<300,'Independent checker budget exceeded'
  assert meta['file']==f"cases/case-{source['id']:03}.json";file=folder/meta['file'];assert meta['sha256']==h(file);d=json.loads(file.read_text());assert d['context']==source
  ts=[a['minute'] for a in source['support']];ws=[Q(a['weight']) for a in source['support']];mean=sum(t*w for t,w in zip(ts,ws));variance=sum((Q(t)-mean)**2*w for t,w in zip(ts,ws));assert sum(ws)==1 and len(ts)==len(set(ts));assert mean==source['mean_minute'] and variance==source['sd_minutes']**2;assert all(type(t)is int and 0<=t<=1440 for t in ts);support_checks+=len(ts)
  mu,sd,cut=int(mean),source['sd_minutes'],source['earliest_minute'];p=Q(source['target']);z=Q(source['gaussian_z_rational']);assert source['gaussian_z_rational']==frozen['gaussian_critical_coefficients'][source['target']]
  curve=[sum((w for t,w in zip(ts,ws) if t>minute),Q(0)) for minute in range(1441)];total_times+=len(curve);ceiling=curve[cut];assert d['coverage_ceiling']==str(ceiling)
  candidates=[minute for minute in range(cut,1441) if curve[minute]>=p];oracle=candidates[-1] if candidates else None;assert d['oracle_attainable']==(oracle is not None)==(ceiling>=p)
  radicand=variance*p/(1-p);raw_moment=max(t for t in range(1441) if t<=mu and Q((mu-t)**2)>=radicand);lead=mu-raw_moment;assert Q(lead**2)>=radicand and (lead==0 or Q((lead-1)**2)<radicand);assert d['moment_lead_radicand']==str(radicand) and d['moment_lead_ceiling_minutes']==lead and d['gaussian_lead_rational']==str(z*sd)
  zr=Q(mu)-z*sd;raw_sigma=zr.numerator//zr.denominator;assert Q(raw_sigma)<=zr<Q(raw_sigma+1)
  raws={'fixed-60':mu-60,'sigma-z':raw_sigma,'moment-offset':raw_moment,'moment-guard':raw_moment if sd else mu-1,'oracle':None};expected={}
  for method in METHODS:
   raw=raws[method];decision=oracle if method=='oracle' else (cut if raw<cut else raw);clipped=method!='oracle' and raw<cut;issued=False
   if method=='fixed-60':reason='Fixed comparator does not target nominal coverage.'
   elif method=='sigma-z':reason='Gaussian assumption required; no distribution-free certificate.'
   elif method=='oracle':reason='Label-informed exact oracle; unavailable from mean and SD alone.'
   elif clipped:reason='Earliest-time clipping moves the raw bound later; target is uncertified.'
   elif sd==0 and method=='moment-offset':reason='Zero-variance substitution ties the point mass; no strict-before certificate.'
   else:issued=True;reason='Exact zero-variance point mass with strict one-minute lead.' if sd==0 else 'Positive exact variance; unclipped one-sided Cantelli bound.'
   if decision is None:metrics={'coverage':None,'conditional_delay_minutes':None,'tie_weight':None,'shortfall':None,'target_met':False,'covered_support_indices':[]}
   else:
    ids=[i for i,t in enumerate(ts) if t>decision];coverage=curve[decision];numerator=sum((ws[i]*(ts[i]-decision) for i in ids),Q(0));ties=sum((w for t,w in zip(ts,ws) if t==decision),Q(0));metrics={'coverage':str(coverage),'conditional_delay_minutes':str(numerator/coverage) if coverage else None,'tie_weight':str(ties),'shortfall':str(p-coverage if coverage<p else Q(0)),'target_met':coverage>=p,'covered_support_indices':ids}
   expected[method]={'raw_minute':raw,'decision_minute':decision,'clipped':clipped,'certificate':{'issued':issued,'reason':reason},**metrics};assert d['policies'][method]==expected[method],(source['id'],method);assert not issued or metrics['target_met'];policy_count+=1
  assert set(d['policies'])==set(METHODS)
  assert meta=={'id':source['id'],'file':f"cases/case-{source['id']:03}.json",'sha256':h(file),'shape':source['shape'],'target':source['target'],'oracle_attainable':oracle is not None}
  guard=expected['moment-guard'];sigma=expected['sigma-z'];stats.append({'context':source,'contexts':1,'oracle_attainable':int(oracle is not None),'oracle_unattainable':int(oracle is None),'sigma_below_target_all':int(not sigma['target_met']),'sigma_below_target_attainable':int(oracle is not None and not sigma['target_met']),'guard_certificates':int(guard['certificate']['issued']),'guard_false_certificates':int(guard['certificate']['issued'] and not guard['target_met']),'guard_uncertified_meets_target':int(not guard['certificate']['issued'] and guard['target_met']),'zero_sd_guard_improves_coverage':int(sd==0 and Q(guard['coverage'])>Q(expected['moment-offset']['coverage'])),'sigma_clipped':int(sigma['clipped']),'guard_clipped':int(guard['clipped'])})
 fields=[k for k in stats[0] if k!='context']
 def total(rows):return {field:sum(row[field] for row in rows) for field in fields}
 summary={'overall':total(stats),'strata':{}}
 for field in ['shape','mean_minute','sd_minutes','target']:
  values=sorted(set(row['context'][field] for row in stats),key=str);summary['strata'][field]={str(v):total([row for row in stats if row['context'][field]==v]) for v in values}
 assert json.loads((folder/'summary.json').read_text())==summary
 result={'passed':True,'contexts':375,'exact_support_atoms':support_checks,'integer_time_survival_states':total_times,'complete_policy_records':policy_count,'all_rounding_inequalities':True,'all_oracle_times':True,'all_certificate_logic':True,'all_null_delays':True,'all_strata':True,'seconds':time.monotonic()-start};out=Path(args.report);out.parent.mkdir(exist_ok=True,parents=True);out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':verify()
