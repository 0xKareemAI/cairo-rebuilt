# carve the Sphinx and write only its own files: site/lm_pl_sphinx.json (near), lm_pl_sphinx_p.json (phone), and its far copy and outline in plateau_lm.json
exec(open('plateau_lm.py').read().split("if __name__=='__main__'")[0]);S='site/';t0=time.time()
D=lambda o,f:json.dump(o,open(S+f,'w'),separators=(',',':'));R_={}
for k,lo in(('n',False),('p','p'),('f',True)):
    rg=np.random.default_rng(3);m,so,c,z,_=sphinx2(lo);R_[k]=pack(m,c,z,ao=True,mx=0,R=6.);print(k,R_[k]['nt'],R_[k]['nv'],len(R_[k]['d'])//1000,'kB',round(time.time()-t0),flush=True)
D(R_['n'],'lm_pl_sphinx.json');D(R_['p'],'lm_pl_sphinx_p.json');J=json.load(open(S+'plateau_lm.json'));q=next(q for q in J['far'] if q['id']=='pl_sphinx');q.update(far=R_['f'],r=R_['n']['r'],p=1)
ring=[int(v) for p,h in so for e in[orient(p,1)] for a in list(e.exterior.coords)[:-1] for v in(round(a[0]*10),round(a[1]*10))];J['solid'][0]=[200,ring];D(J,'plateau_lm.json');print(ring)
