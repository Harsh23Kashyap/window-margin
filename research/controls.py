"""Reject malformed distributions and planted scientific corruption."""
from pathlib import Path
import copy,hashlib,json,shutil,subprocess,sys,tempfile,time
from study import validate,analytic
ROOT=Path(__file__).resolve().parents[1]
def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*.json')}
def main():
 start=time.monotonic();case=json.loads((ROOT/'inputs/cohort.json').read_text())['contexts'][0];invalid=[]
 changes=[('negative_id',lambda c:c.update(id=-1)),('boolean_id',lambda c:c.update(id=True)),('target_one',lambda c:c.update(target='1')),('target_zero',lambda c:c.update(target='0')),('negative_z',lambda c:c.update(gaussian_z_rational='-1')),('negative_sd',lambda c:c.update(sd_minutes=-1)),('noninteger_sd',lambda c:c.update(sd_minutes='12')),('wrong_mean',lambda c:c.update(mean_minute=c['mean_minute']+1)),('duplicate_atom',lambda c:c['support'].append(c['support'][0])),('zero_weight',lambda c:c['support'][0].update(weight='0')),('noninteger_event',lambda c:c['support'][0].update(minute=228.5)),('negative_boundary',lambda c:c.update(earliest_minute=-1))]
 for name,change in changes:
  c=copy.deepcopy(case);change(c)
  try:validate(c)
  except (ValueError,KeyError,TypeError,ZeroDivisionError):invalid.append(name)
  else:raise AssertionError('Invalid input accepted: '+name)
 original=hashes(ROOT/'results');mutants=[]
 for name in ['event','weight','raw_time','clip_flag','coverage','null_delay','certificate','aggregate','strict_tie','oracle_time']:
  with tempfile.TemporaryDirectory() as td:
   out=Path(td)/'results';shutil.copytree(ROOT/'results',out);manifest=json.loads((out/'study.json').read_text());idx=360 if name in ['null_delay','strict_tie'] else 0;p=out/manifest['cases'][idx]['file'];d=json.loads(p.read_text())
   if name=='event':d['context']['support'][0]['minute']+=1
   elif name=='weight':d['context']['support'][0]['weight']='1/3'
   elif name=='raw_time':d['policies']['sigma-z']['raw_minute']+=1
   elif name=='clip_flag':d['policies']['sigma-z']['clipped']=not d['policies']['sigma-z']['clipped']
   elif name=='coverage':d['policies']['sigma-z']['coverage']='1'
   elif name=='null_delay':assert d['policies']['fixed-60']['conditional_delay_minutes'] is None;d['policies']['fixed-60']['conditional_delay_minutes']='0'
   elif name=='certificate':d['policies']['moment-guard']['certificate']['issued']=not d['policies']['moment-guard']['certificate']['issued']
   elif name=='strict_tie':assert d['policies']['fixed-60']['tie_weight']=='1';d['policies']['fixed-60']['tie_weight']='0'
   elif name=='oracle_time':assert d['policies']['oracle']['decision_minute'] is None;d['policies']['oracle']['decision_minute']=240
   else:
    q=json.loads((out/'summary.json').read_text());q['overall']['guard_certificates']+=1;(out/'summary.json').write_text(json.dumps(q)+'\n')
   if name!='aggregate':
    p.write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n');manifest['cases'][idx]['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();(out/'study.json').write_text(json.dumps(manifest)+'\n')
   run=subprocess.run([sys.executable,str(ROOT/'research/check.py'),'--output',str(out),'--report',str(Path(td)/'check.json')],capture_output=True,text=True,timeout=300);assert run.returncode!=0,name;mutants.append({'name':name,'rejected':True,'case_hash_refreshed':name!='aggregate'})
 assert hashes(ROOT/'results')==original
 d={'analytic':analytic(),'invalid_inputs_rejected':invalid,'planted_corruptions':mutants,'originals_preserved':True,'seconds':time.monotonic()-start};(ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/controls.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({'analytic':7,'invalid':len(invalid),'mutants_rejected':len(mutants),'originals_preserved':True}))
if __name__=='__main__':main()
