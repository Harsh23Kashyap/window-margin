"""Evaluate exact finite timing distributions and clipping certificates."""
from pathlib import Path
from fractions import Fraction as F
from math import isqrt
import argparse,hashlib,json,time,sys,platform
ROOT=Path(__file__).resolve().parents[1]
POLICIES=['fixed-60','sigma-z','moment-offset','moment-guard','oracle']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def ceil_fraction(q):return -(-q.numerator//q.denominator)
def ceil_root(q):
 if q<0:raise ValueError('Negative radicand')
 n=isqrt(q.numerator//q.denominator);return n if n*n*q.denominator==q.numerator else n+1

def validate(c):
 if not isinstance(c,dict) or type(c.get('id')) is not int or c['id']<1:raise ValueError('Invalid context ID')
 for key in ['mean_minute','sd_minutes','earliest_minute']:
  if type(c.get(key)) is not int:raise ValueError('Noninteger timing input')
 if not 0<=c['earliest_minute']<=1440 or not 0<=c['mean_minute']<=1440 or c['sd_minutes']<0:raise ValueError('Out-of-domain time or SD')
 target=F(c['target']);z=F(c['gaussian_z_rational'])
 if not 0<target<1 or z<0:raise ValueError('Invalid target or critical value')
 support=c['support']
 if not isinstance(support,list) or not support:raise ValueError('Empty support')
 times=[];total=F(0);mean=F(0)
 for atom in support:
  t=atom['minute'];w=F(atom['weight'])
  if type(t) is not int or not 0<=t<=1440 or w<=0:raise ValueError('Invalid support atom')
  times.append(t);total+=w;mean+=t*w
 if len(set(times))!=len(times) or total!=1 or mean!=c['mean_minute']:raise ValueError('Invalid mass, duplicate atom or mean')
 variance=sum((F(a['minute'])-mean)**2*F(a['weight']) for a in support)
 if variance!=c['sd_minutes']**2:raise ValueError('SD does not match exact variance')

def metrics(support,t,target):
 if t is None:return {'coverage':None,'conditional_delay_minutes':None,'tie_weight':None,'shortfall':None,'target_met':False,'covered_support_indices':[]}
 covered=[i for i,a in enumerate(support) if t<a['minute']];coverage=sum((F(support[i]['weight']) for i in covered),F(0));delay=sum((F(support[i]['weight'])*(support[i]['minute']-t) for i in covered),F(0));ties=sum((F(a['weight']) for a in support if a['minute']==t),F(0));return {'coverage':str(coverage),'conditional_delay_minutes':str(delay/coverage) if coverage else None,'tie_weight':str(ties),'shortfall':str(max(F(0),target-coverage)),'target_met':coverage>=target,'covered_support_indices':covered}

def solve(c):
 validate(c);mu,sd,cut=c['mean_minute'],c['sd_minutes'],c['earliest_minute'];p=F(c['target']);q=F(sd*sd)*p/(1-p);zlead=F(c['gaussian_z_rational'])*sd;moment_lead=ceil_root(q);ceiling=sum((F(a['weight']) for a in c['support'] if a['minute']>cut),F(0));raws={'fixed-60':mu-60,'sigma-z':mu-ceil_fraction(zlead),'moment-offset':mu-moment_lead,'moment-guard':mu-(moment_lead if sd else 1)};policies={}
 for method,raw in raws.items():
  scheduled=max(cut,raw);cert=False;reason='Fixed comparator does not target nominal coverage.' if method=='fixed-60' else 'Gaussian assumption required; no distribution-free certificate.'
  if method in ['moment-offset','moment-guard']:
   if raw<cut:reason='Earliest-time clipping moves the raw bound later; target is uncertified.'
   elif sd==0 and method=='moment-offset':reason='Zero-variance substitution ties the point mass; no strict-before certificate.'
   else:cert=True;reason='Exact zero-variance point mass with strict one-minute lead.' if sd==0 else 'Positive exact variance; unclipped one-sided Cantelli bound.'
  policies[method]={'raw_minute':raw,'decision_minute':scheduled,'clipped':scheduled!=raw,'certificate':{'issued':cert,'reason':reason},**metrics(c['support'],scheduled,p)}
 feasible=[t for t in range(cut,1441) if sum((F(a['weight']) for a in c['support'] if a['minute']>t),F(0))>=p];oracle=max(feasible) if feasible else None
 policies['oracle']={'raw_minute':None,'decision_minute':oracle,'clipped':False,'certificate':{'issued':False,'reason':'Label-informed exact oracle; unavailable from mean and SD alone.'},**metrics(c['support'],oracle,p)}
 assert (oracle is not None)==(ceiling>=p)
 guard=policies['moment-guard'];assert not guard['certificate']['issued'] or guard['target_met'],'Guard issued a false certificate'
 return {'context':c,'moment_lead_radicand':str(q),'moment_lead_ceiling_minutes':moment_lead,'gaussian_lead_rational':str(zlead),'coverage_ceiling':str(ceiling),'oracle_attainable':oracle is not None,'policies':policies}

def analytic():
 def c(support,mean,sd,cut=240,target='4/5'):
  return {'id':1,'mean_minute':mean,'sd_minutes':sd,'earliest_minute':cut,'target':target,'gaussian_z_rational':'8416212335729143/10000000000000000','support':[{'minute':t,'weight':w} for t,w in support]}
 a=metrics([{'minute':240,'weight':'1'}],240,F(4,5));assert a['coverage']=='0' and a['conditional_delay_minutes'] is None and a['tie_weight']=='1'
 b=solve(c([(270,'1/2'),(330,'1/2')],300,30));assert b['policies']['sigma-z']['decision_minute']==274 and b['policies']['sigma-z']['coverage']=='1/2'
 d=solve(c([(300,'1')],300,0));assert d['policies']['moment-offset']['coverage']=='0' and d['policies']['moment-guard']['coverage']=='1' and d['policies']['moment-guard']['certificate']['issued']
 e=solve(c([(240,'1')],240,0));assert e['coverage_ceiling']=='0' and not e['oracle_attainable'] and e['policies']['oracle']['conditional_delay_minutes'] is None
 assert b['policies']['moment-guard']['decision_minute']==240 and b['policies']['moment-guard']['certificate']['issued'] and b['policies']['moment-guard']['target_met']
 assert d['policies']['oracle']['decision_minute']==299 and metrics(d['context']['support'],300,F(4,5))['target_met'] is False
 assert ceil_root(F(9,4))==2 and ceil_root(F(4))==2 and ceil_root(F(0))==0 and ceil_fraction(F(3,2))==2
 return {'count':7,'passed':True}

def aggregate(rows):
 def stats(items):
  att=[r for r in items if r['oracle_attainable']];issued=[r for r in items if r['policies']['moment-guard']['certificate']['issued']];unc=[r for r in items if not r['policies']['moment-guard']['certificate']['issued']]
  return {'contexts':len(items),'oracle_attainable':len(att),'oracle_unattainable':len(items)-len(att),'sigma_below_target_all':sum(not r['policies']['sigma-z']['target_met'] for r in items),'sigma_below_target_attainable':sum(not r['policies']['sigma-z']['target_met'] for r in att),'guard_certificates':len(issued),'guard_false_certificates':sum(not r['policies']['moment-guard']['target_met'] for r in issued),'guard_uncertified_meets_target':sum(r['policies']['moment-guard']['target_met'] for r in unc),'zero_sd_guard_improves_coverage':sum(r['context']['sd_minutes']==0 and F(r['policies']['moment-guard']['coverage'])>F(r['policies']['moment-offset']['coverage']) for r in items),'sigma_clipped':sum(r['policies']['sigma-z']['clipped'] for r in items),'guard_clipped':sum(r['policies']['moment-guard']['clipped'] for r in items)}
 groups={}
 for field in ['shape','mean_minute','sd_minutes','target']:
  groups[field]={str(v):stats([r for r in rows if r['context'][field]==v]) for v in sorted(set(r['context'][field] for r in rows),key=str)}
 return {'overall':stats(rows),'strata':groups}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results');ap.add_argument('--analytic-only',action='store_true');a=ap.parse_args();print(json.dumps({'analytic':analytic()}))
 if a.analytic_only:return
 out=Path(a.output)
 if out.exists():raise RuntimeError('Refusing to replace original results')
 seal=json.loads((ROOT/'inputs/seal.json').read_text())
 for name,h in seal['files'].items():assert sha(ROOT/name)==h,name
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text())['contexts'];assert len(cohort)==375;start=time.monotonic();rows=[];meta=[]
 for c in cohort:
  assert time.monotonic()-start<300,'Prospective study budget exceeded';row=solve(c);rows.append(row);name=f"cases/case-{c['id']:03}.json";dump(out/name,row);meta.append({'id':c['id'],'file':name,'sha256':sha(out/name),'shape':c['shape'],'target':c['target'],'oracle_attainable':row['oracle_attainable']})
 summary=aggregate(rows);dump(out/'summary.json',summary);dump(out/'study.json',{'cases':meta,'seal':seal});dump(out/'execution.json',{'seconds':time.monotonic()-start,'python':sys.version,'platform':platform.platform(),'command':sys.argv});print(json.dumps(summary['overall']))
if __name__=='__main__':main()
