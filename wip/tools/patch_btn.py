import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = """px.fillStyle = on ? '#ffc46b' : '#e4e8f3'; px.font = '500 32px "IBM Plex Sans", sans-serif'; px.textAlign = 'center'; px.fillText(b.label, b.x + b.w / 2, b.y + b.h / 2 + 11);"""
new = """px.fillStyle = on ? '#ffc46b' : '#e4e8f3'; let fs = 32; px.font = `500 ${fs}px "IBM Plex Sans", sans-serif`;
    while (px.measureText(b.label).width > b.w - 28 && fs > 20) { fs -= 2; px.font = `500 ${fs}px "IBM Plex Sans", sans-serif`; }
    px.textAlign = 'center'; px.fillText(b.label, b.x + b.w / 2, b.y + b.h / 2 + 11);"""
assert s.count(old) == 1, s.count(old); open(p, 'w', encoding='utf-8').write(s.replace(old, new)); print('ok', p)
