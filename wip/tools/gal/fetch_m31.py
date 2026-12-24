import sys,time,zlib,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
B='https://archive.stsci.edu/hlsps/'
PHAT=B+'phat/v3/hlsp_phat_hst_wfc3-uvis-acs-wfc-wfc3-ir_f275w-f336w-f475w-f814w-f110w-f160w_v3_phot.fits'
PHAST=B+'phast/hlsp_phast_hst_acs-wfc3_m31-south-brick%d_multi_v1.0_cat.fits.gz'
SZ={'D':8,'E':4,'J':4,'I':2,'K':8,'L':1,'B':1,'A':1}
FMT={'D':'>f8','E':'>f4','J':'>i4','I':'>i2','K':'>i8','L':'S1','B':'u1'}
def header(buf,start):
    h={}
    for i in range(start,len(buf),80):
        c=buf[i:i+80].decode('latin1')
        if c.startswith('END '): return h,((i+80-start+2879)//2880)*2880+start
        if c[8]=='=': h[c[:8].strip()]=c[10:].split('/')[0].strip().strip("'").strip()
    return None,None
def layout(buf):
    _,o=header(buf,0); h,data=header(buf,o)
    if h is None: return None
    off=0; cols={}
    for k in range(1,int(h['TFIELDS'])+1):
        f=h['TFORM%d'%k]; t=f[-1] if f[-1] in SZ else f.lstrip('0123456789')[0]
        rep=int(f[:f.index(t)] or 1); cols[h['TTYPE%d'%k].upper()]=(off,t); off+=rep*SZ[t]
    assert off==int(h['NAXIS1'])
    return data,off,int(h['NAXIS2']),cols
NAMES=['RA','DEC','F475W_VEGA','F814W_VEGA','F475W_GST_FLAG','F814W_GST_FLAG']
def pick(raw,w,cols):
    a=np.frombuffer(raw,np.uint8).reshape(-1,w)
    def col(n):
        o,t=cols[n]; return a[:,o:o+SZ[t]].copy().view(FMT[t]).ravel()
    def flag(n):
        o,t=cols[n]; v=a[:,o+SZ[t]-1]; return (v==ord('T'))|(v==1)
    m=flag('F475W_GST_FLAG' if 'F475W_GST_FLAG' in cols else 'F475W_GST')&flag('F814W_GST_FLAG' if 'F814W_GST_FLAG' in cols else 'F814W_GST')
    return np.stack([col(n)[m].astype('f8') for n in NAMES[:4]],1)
def get(url,a=None,b=None):
    for t in range(6):
        try:
            r=urllib.request.Request(url,headers={'Range':'bytes=%d-%d'%(a,b)} if a is not None else {})
            return urllib.request.urlopen(r,timeout=120).read()
        except Exception as e:
            err=e; time.sleep(3*(t+1))
    raise err
def phat():
    data,w,n,cols=layout(get(PHAT,0,69119))
    assert all(x in cols for x in NAMES[:4])
    C,R=12000,500
    def one(i):
        s=int(i*(n-R)/C); return pick(get(PHAT,data+s*w,data+(s+R)*w-1),w,cols)
    out=[];
    with ThreadPoolExecutor(24) as ex:
        for k,r in enumerate(ex.map(one,range(C))):
            out.append(r)
            if k%1000==999: print('phat',k+1,sum(map(len,out)),flush=True)
    np.save('phat.npy',np.concatenate(out)); print('PHAT fertig rows',n,'sampled',C*R,'gst',sum(map(len,out)),flush=True)
def brick(b):
    for attempt in range(4):
        try:
            resp=urllib.request.urlopen(PHAST%b,timeout=120); d=zlib.decompressobj(31); buf=bytearray(); lay=None; out=[]; seen=0; kept=0; phase=0
            while True:
                z=resp.read(1<<22)
                if not z: break
                buf+=d.decompress(z)
                if lay is None:
                    if len(buf)<200000: continue
                    lay=layout(bytes(buf[:200000])); data,w,n,cols=lay; del buf[:data]
                m=min(len(buf)//w,n-seen)
                if m>0:
                    raw=np.frombuffer(bytes(buf[:m*w]),np.uint8).reshape(m,w); del buf[:m*w]
                    sel=raw[phase::12]; phase=(phase-m)%12; seen+=m
                    out.append(pick(sel.tobytes(),w,cols))
                if seen>=n: break
            assert seen==n,(seen,n)
            r=np.concatenate(out); print('brick',b,'rows',n,'gst/12',len(r),flush=True); return r,n
        except Exception as e:
            print('retry',b,repr(e),flush=True); time.sleep(10); err=e
    raise err
def phast():
    with ThreadPoolExecutor(4) as ex: res=list(ex.map(brick,range(24,37)))
    np.save('phast.npy',np.concatenate([r for r,_ in res])); print('PHAST fertig rows',sum(n for _,n in res),'kept',sum(len(r) for r,_ in res))
{'phat':phat,'phast':phast}[sys.argv[1]]()
