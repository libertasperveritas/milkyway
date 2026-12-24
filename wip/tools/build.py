# Baut aus mw/index.html (Artefakt-Fassung, lädt *.b64.txt) die eigenständige Fassung mit eingebetteten Daten (GitHub Pages / Quest-App)
import json,sys,os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mw=os.path.join(W,'mw'); out=sys.argv[1]
body=open(os.path.join(mw,'index.html'),encoding='utf-8').read()
meta=json.load(open(os.path.join(mw,'meta.json')))
head=open(os.path.join(W,'tools','head.html'),encoding='utf-8').read()
parts=[head.rstrip('\n'),'<script type="application/json" id="embedded-meta">'+json.dumps(meta)+'</script>']
for k in meta: parts.append('<script type="text/plain" id="embedded-'+k+'">'+open(os.path.join(mw,k+'.b64.txt')).read().strip()+'</script>')
parts.append(body.rstrip('\n')); parts.append('</body></html>\n')
open(out,'w',encoding='utf-8').write('\n'.join(parts)); # Zusatzgalaxien liegen neben der Seite und werden erst beim Anflug geladen
import glob,shutil
for f in glob.glob(os.path.join(mw,'gal_*'))+glob.glob(os.path.join(mw,'pl_*')): shutil.copy(f, os.path.dirname(os.path.abspath(out)))
print(out, os.path.getsize(out))
