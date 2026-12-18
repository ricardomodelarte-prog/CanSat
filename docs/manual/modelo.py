import re,sys,json
from html.parser import HTMLParser
END=int(sys.argv[2]) if len(sys.argv)>2 else 1
src=open(sys.argv[1],encoding='utf-8').read()
src=src[src.index('<body>')+6:]
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.items=[]; s.cur=None; s.pre=False; s.stack=[]
    def flush(s):
        if s.cur is None: return
        tag,txt=s.cur
        ex=getattr(s,'extra',0) if tag=='cell' else 0
        if not s.pre: txt=re.sub(r'[ \t\r\n]+',' ',txt).strip(' ')
        s.items.append(('par',tag,txt)); s.cur=None
        for _ in range(ex): s.items.append(('cell',)); s.items.append(('par','cell',''))
        if tag=='cell': s.extra=0
    def start(s,tag): s.flush(); s.cur=[tag,'']
    def handle_starttag(s,tag,a):
        if tag in('p','h1','h2','h3'): s.start(tag)
        elif tag=='li': s.start('li')
        elif tag in('td','th'):
            s.flush(); s.items.append(('cell',)); s.cur=['cell','']
            s.extra=int(dict(a).get('colspan',1))-1
        elif tag=='tr': s.flush(); s.items.append(('row',))
        elif tag=='table': s.flush(); s.items.append(('table',))
        elif tag in('ul','ol'): s.flush()
        elif tag=='pre': s.flush(); s.pre=True; s.cur=['pre','']
        elif tag=='br':
            if s.cur: s.cur[1]+='\x0b'
    def handle_endtag(s,tag):
        if tag=='table': s.flush(); s.items.append(('endtable',))
        elif tag in('p','h1','h2','h3','li','td','th'): s.flush()
        elif tag=='pre':
            tag,txt=s.cur; s.cur=None; s.pre=False
            for line in txt.strip('\n').split('\n'): s.items.append(('par','pre',line))
        elif tag in ('ul','ol'): s.flush()
    def handle_data(s,d):
        if s.cur is None:
            if d.strip(): s.cur=['p','']
            else: return
        s.cur[1]+=d
p=P(); p.feed(src); p.flush()
i=1; out=[]; tstarts=[]
for it in p.items:
    k=it[0]
    if k=='table': tstarts.append(i); out.append(('T',i)); i+=1
    elif k=='row': i+=1
    elif k=='cell': i+=1
    elif k=='endtable': i+=END; out.append(('E',i))
    else:
        tag,txt=it[1],it[2]
        if tag=='cell' and False: pass
        n=len(txt.encode('utf-16-le'))//2+1
        out.append((tag,i,txt[:50])); i+=n
json.dump(out,open('modelo.json','w',encoding='utf-8'),ensure_ascii=False)
print('tablas',len(tstarts),'primera',tstarts[0],'ultima',tstarts[-1],'fin',i)
