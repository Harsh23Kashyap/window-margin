"""Run two fresh temporary studies and compare every scientific byte."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*.json') if p.name!='execution.json'}
def main():
 start=time.monotonic();original=hashes(ROOT/'results');runs=[]
 for _ in range(2):
  with tempfile.TemporaryDirectory() as td:
   out=Path(td)/'results';subprocess.run([sys.executable,str(ROOT/'research/study.py'),'--output',str(out)],capture_output=True,text=True,check=True,timeout=300);assert hashes(out)==original
   report=Path(td)/'check.json';subprocess.run([sys.executable,str(ROOT/'research/check.py'),'--output',str(out),'--report',str(report)],capture_output=True,text=True,check=True,timeout=300);runs.append({'all_scientific_bytes_match':True,'independent':json.loads(report.read_text())})
 assert hashes(ROOT/'results')==original
 d={'clean_runs':2,'scientific_files':len(original),'all_scientific_bytes_match':True,'originals_preserved':True,'runs':runs,'seconds':time.monotonic()-start};(ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/fresh-environment.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d))
if __name__=='__main__':main()
