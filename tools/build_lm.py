import sys,time,os
exec(open('./lmkA.py').read())
if os.path.exists('lmkB.py'):exec(open('./lmkB.py').read())
if os.path.exists('lmkC.py'):exec(open('./lmkC.py').read())
exec(open('./export.py').read())
_e=[]
for fn in('streets.json','giza_streets.json','fill_streets.json'):
    for e in json.load(open('site/'+fn)):
        k=3 if e[3] else 2;p=np.array(e[4],float).reshape(-1,k)[:,:2]/10
        if len(p)>1 and not e[3] and p[:,0].max()>1350 and p[:,1].max()<-1600 and p[:,1].min()>-2800:_e.append(shapely.LineString(p).buffer(e[1]/20+.4,cap_style='flat'))
ROADS=shapely.union_all(_e)
REG=dict(ali=('Mosque of Muhammad Ali',muhammad_ali),citadel=('Citadel of Saladin',citadel),nasir=('Mosque of al-Nasir Muhammad',nasir),hassan=('Sultan Hassan Mosque',sultan_hassan,dict(mx=6.)),rifai=("Al-Rifa'i Mosque",rifai),tulun=('Ibn Tulun Mosque',ibn_tulun,dict(mx=9.,fmx=16.)),**(REGB if 'REGB' in globals() else {}),**(REGC if 'REGC' in globals() else {}))
if __name__=='__main__':
    os.makedirs('lm_out',exist_ok=True);w=sys.argv[1:] or list(REG)
    for k in w:
        t=time.time();nm,fn,*op=REG[k];op=op[0] if op else {};hi=fn(False);lo=fn(True);m,so,c,z,clr=hi;r=dict(id=k,name=nm,near=pack(m,c,z,mx=op.get('mx',5.),scale=op.get('s',.02),R=op.get('R',7.)),far=pack(lo[0],c,z,ao=True,mx=op.get('fmx',9.),scale=op.get('s',.02),R=9.))
        pickle.dump((r,[(q,h) for q,h in so],clr),open(f'lm_out/{k}.pkl','wb'));print(k,'near',r['near']['nt'],'tris',len(r['near']['d'])//1000,'kB far',r['far']['nt'],len(r['far']['d'])//1000,'kB solids',len(so),f'{time.time()-t:.0f}s',flush=True)
