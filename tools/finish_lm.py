import pickle,glob,json,os
far=[]
for f in glob.glob('site/lm_*.json'):
    if 'solid' not in f:os.remove(f)
for f in sorted(glob.glob('lm_out/*.pkl')):
    r,so,clr=pickle.load(open(f,'rb'));far.append(dict(id=r['id'],name=r['name'],r=r['near']['r'],far=r['far']));json.dump(r['near'],open(f"site/lm_{r['id']}.json",'w'),separators=(',',':'))
json.dump(far,open('site/lm_far.json','w'),separators=(',',':'));print({os.path.basename(f):os.path.getsize(f)//1000 for f in sorted(glob.glob('site/lm_*'))})
