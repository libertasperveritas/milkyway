import sys,urllib.request,urllib.parse,time,re
U="https://gea.esac.esa.int/tap-server/tap/async"
def run(q,out,fmt="csv"):
    d=urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":fmt,"PHASE":"RUN","QUERY":q}).encode()
    r=urllib.request.urlopen(urllib.request.Request(U,data=d))
    job=r.geturl()
    while True:
        p=urllib.request.urlopen(job+"/phase").read().decode()
        if p in("COMPLETED","ERROR","ABORTED"):break
        time.sleep(5)
    if p!="COMPLETED":
        raise SystemExit(urllib.request.urlopen(job+"/error").read().decode()[-300:])
    open(out,"wb").write(urllib.request.urlopen(job+"/results/result").read())
if __name__=="__main__":run(open(sys.argv[1]).read(),sys.argv[2])
