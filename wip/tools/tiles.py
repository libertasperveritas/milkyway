import sys,math,os,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(__file__))
import tap
def tp(ra0,de0,xd,yd):
    x,y=math.radians(xd),math.radians(yd);a0,d0=math.radians(ra0),math.radians(de0);rho=math.hypot(x,y)
    if rho==0:return ra0,de0
    c=math.atan(rho)
    d=math.asin(math.cos(c)*math.sin(d0)+y*math.sin(c)*math.cos(d0)/rho)
    a=a0+math.atan2(x*math.sin(c),rho*math.cos(d0)*math.cos(c)-y*math.sin(d0)*math.sin(c))
    return math.degrees(a)%360,math.degrees(d)
def main(name,tmpl,ra0,de0,R,step,outdir,par=6):
    os.makedirs(outdir,exist_ok=True)
    n=int(R/step)+1
    tl=[(i*step,j*step,step) for i in range(-n,n+1) for j in range(-n,n+1) if math.hypot(i*step,j*step)<=R+step*0.7]
    print(name,len(tl),"tiles",flush=True)
    def job(t,key):
        x,y,s=t;f=f"{outdir}/{name}_{key}.csv"
        if os.path.exists(f):return [(key,"skip")]
        a,d=tp(ra0,de0,x,y);q=tmpl.format(ra=a,dec=d,r=s*0.7072)
        for k in range(2):
            try:tap.run(q,f+".tmp");os.rename(f+".tmp",f);return [(key,"ok")]
            except SystemExit as e:
                if "Maximum execution" in str(e):break
                print(key,str(e)[-150:])
            except Exception as e:print(key,e)
        if s<0.1:return [(key,"FAIL")]
        r=[];h=s/2
        for i,(dx,dy) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
            r+=job((x+dx*h/2,y+dy*h/2,h),f"{key}{i}")
        return r
    with cf.ThreadPoolExecutor(par) as ex:
        for res in ex.map(lambda k:job(tl[k],f"{k:03d}_"),range(len(tl))):
            for k,s in res:print(k,s,flush=True)
